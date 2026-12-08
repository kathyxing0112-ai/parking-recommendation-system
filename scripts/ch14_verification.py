"""Chapter 14 verification run: record the counts each success criterion asks for.

The criteria are in docs/verification/ch14-success-criteria.md and were
committed before this script was run. This script does not add product
behavior. It drives the same code paths as the acceptance tests
(tests/test_spec_acceptance.py helpers) and the functional-requirement
fixtures, and writes the counts to docs/verification/ch14/.

The browser timings (NFR.1, NFR.2) are taken in the browser and saved by hand
to docs/verification/ch14/nfr1_display.csv and nfr2_refresh.csv; this script
reads them if they exist. Where and when each browser file was collected is in
docs/verification/ch14/evidence.json. SR-14 uses the registered single holdout
record (docs/measurements/ch11/holdout/results.json); the holdout is NOT rerun.
1.4.2 compares against the predetermined values in
docs/verification/ch14/expected/1_4_2_expected.json
(scripts/ch14_expected_1_4_2.py, committed before the comparison).

Every VR entry carries its own source commit and collection time.

Usage:
    python scripts/ch14_verification.py            # replay: writes results-replay.json
    python scripts/ch14_verification.py --record   # the verification record: writes results.json
"""

import argparse
import csv
import json
import platform
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import smart_parking_service as service  # noqa: E402
from estimate_arrival_time_availability import estimate_arrival_time_availability  # noqa: E402
from parking_data_access import ParkingDataStore  # noqa: E402
from present_parking_recommendations_and_status import present_parking_recommendations_and_status  # noqa: E402
from tests.test_spec_acceptance import (  # noqa: E402
    MONDAY_9AM, STALE_AFTER, ShiftedFeed, at, decisions_through_store, feed_events, flow_at_age,
    make_trip, run_flow,
)

OUT = ROOT / "docs" / "verification" / "ch14"
EXPECTED_1_4_2 = OUT / "expected" / "1_4_2_expected.json"
AGE_NOTE = ("The age is how long before the recheck the feed last reported. The simulated feed reports every "
            "30 s, so this value falls between 0 and 30 s depending on the moment the recheck runs; it differs "
            "between runs without any change in the product. The limit is 120 s (stale_after_seconds); every value "
            "in this range is within it.")
CLAIM_WORDS = ("reserved", "guaranteed", "guarantee", "reserve")


def lower_bound(successes: int, trials: int, confidence: float = 0.95) -> float:
    """One-sided exact (Clopper-Pearson) lower bound for a binomial proportion. Descriptive only."""
    if successes == 0:
        return 0.0
    return float(beta.ppf(1 - confidence, successes, trials - successes + 1))


def stale_shown_as_current(results) -> int:
    count = 0
    for decision_time, freshness, observed in results:
        for lot_id, status in freshness.items():
            if status == "current" and (decision_time - observed[lot_id]).total_seconds() > STALE_AFTER:
                count += 1
    return count


# ------------------------------------------------------------------ SR-08

def sr08() -> dict:
    start = at("2026-11-09T00:00:11-05:00")
    times = [start + timedelta(seconds=2233 * n) for n in range(250)]
    nominal = decisions_through_store(ParkingDataStore(), times)
    fresh = sum(all(s == "current" for s in f.values()) and len(f) == 3 for _, f, _ in nominal)
    ages = [(t - o).total_seconds() for t, _, obs in nominal for o in obs.values()]

    delayed_60 = decisions_through_store(ParkingDataStore(data_source=ShiftedFeed(60)), times[:20])
    delayed_150 = decisions_through_store(ParkingDataStore(data_source=ShiftedFeed(150)), times[:20])
    cut = at("2026-11-10T12:00:00-05:00")
    interrupted = decisions_through_store(
        ParkingDataStore(data_source=ShiftedFeed(interrupted_after=cut)),
        [cut, cut + timedelta(seconds=90), cut + timedelta(seconds=121), cut + timedelta(minutes=10)])
    return {
        "nominal_decisions": len(nominal),
        "fresh_decisions": fresh,
        "fresh_share": fresh / len(nominal),
        "one_sided_95_lower_bound": lower_bound(fresh, len(nominal)),
        "max_observation_age_seconds_nominal": max(ages),
        "delayed_60s": {"decisions": len(delayed_60),
                        "all_current": all(set(f.values()) == {"current"} for _, f, _ in delayed_60)},
        "delayed_150s": {"decisions": len(delayed_150),
                         "all_stale": all(set(f.values()) == {"stale"} for _, f, _ in delayed_150)},
        "interrupted": [sorted(set(f.values())) for _, f, _ in interrupted],
        "stale_observations_shown_as_current": stale_shown_as_current(nominal + delayed_60 + delayed_150
                                                                      + interrupted),
        "threshold": "fresh >= 238/250; zero stale shown as current; display intervals from NFR.2",
    }


# ------------------------------------------------------------------ DO-07

def describe_options(options, expected_stale) -> dict:
    return {
        "options": len(options),
        "with_explanation": sum(bool(o.get("explanation")) for o in options),
        "with_last_observed_at": sum(bool(o.get("last_observed_at")) for o in options),
        "stale_flag_correct": sum(o["stale"] is expected_stale for o in options),
        "claims_in_explanations": sum(any(w in (o.get("explanation") or "").lower() for w in CLAIM_WORDS)
                                      for o in options),
    }


def do07() -> dict:
    trip = make_trip("2026-11-09T10:00:00-05:00")
    cases = {}
    for age in (119, 120, 121):
        flow = flow_at_age(trip, MONDAY_9AM, age)
        cases[f"age_{age}s"] = describe_options(flow["options"], expected_stale=age > STALE_AFTER)
        cases[f"age_{age}s"]["advisory_notice"] = flow["presented"]["advisory_notice"]

    # Interruption: the last report is at the cut; the decision is 121 s later.
    cut = at(MONDAY_9AM)
    flow = run_flow(trip, cut + timedelta(seconds=121), feed_events(cut))
    cases["interrupted_feed_121s"] = describe_options(flow["options"], expected_stale=True)

    # No usable timestamp for LOT-1.
    events = [{**e, "timestamp": "not a time"} if e["lot_id"] == "LOT-1" else e for e in feed_events(cut)]
    flow = run_flow(trip, cut + timedelta(seconds=10), events)
    cases["invalid_timestamp_LOT-1"] = {
        "LOT-1_freshness": flow["prepared"]["data_quality_and_freshness_status"].get("LOT-1"),
        "LOT-1_returned_as_option": "LOT-1" in {o["lot_id"] for o in flow["options"]},
        **describe_options(flow["options"], expected_stale=False),
    }
    page = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    cases["page_shows_stale_label_next_to_update_time"] = (
        '${option.stale ? "Data is out of date. " : ""}Data updated' in page)
    return cases


# ------------------------------------------------------------------ 1.4.4

WALKING = {"walking_times": {"LOT-1": 5, "LOT-2": 10, "LOT-3": 12}}


def present(ranked, lots):
    data = [{"lot_id": lot, "occupied": 40, "capacity": 100, "observed_at": "2026-10-02T10:29:30-04:00"}
            for lot in lots]
    trip = make_trip("2026-10-02T11:00:00-04:00")
    return present_parking_recommendations_and_status(
        {}, {}, {}, data, trip, WALKING, [{"lot_id": lot} for lot in lots], {lot: "current" for lot in lots},
        [], {lot: "unsupported" for lot in lots}, ranked,
        authorization_decision={"permitted": False}, parking_policy_constraints={"rules": []},
        presentation_and_explanation_rules={"stale_after_seconds": 120})


def fr_1_4_4() -> dict:
    def ranked(lots):
        return [{"lot_id": lot, "walking_time_minutes": WALKING["walking_times"][lot], "score": None,
                 "ranking_basis": "fallback_walking_time"} for lot in lots]

    cases = {}
    for name, lots in (("two_options", ["LOT-1", "LOT-2"]), ("one_option", ["LOT-1"]), ("no_option", [])):
        result = present(ranked(lots), lots)
        recs = result["ranked_parking_recommendations"]
        cases[name] = {
            "expected_order": lots,
            "returned_order": [r["lot_id"] for r in recs],
            "matches": [r["lot_id"] for r in recs] == lots,
            "every_option_has_status_and_explanation": all(
                "stale" in r and r.get("explanation") and r.get("last_observed_at") for r in recs),
            "advisory_notice": bool(result["advisory_notice"]),
        }

    # Status-only recheck through the service, with forecast and ranking counted.
    calls = {"forecast": 0, "rank": 0}
    real_forecast, real_rank = service.estimate_arrival_time_availability, service.rank_parking_options

    def counted_forecast(*a, **k):
        calls["forecast"] += 1
        return real_forecast(*a, **k)

    def counted_rank(*a, **k):
        calls["rank"] += 1
        return real_rank(*a, **k)

    service.estimate_arrival_time_availability, service.rank_parking_options = counted_forecast, counted_rank
    try:
        recommendations = service.find_suitable_parking(
            {"destination": "Duffield Hall",
             "arrival_time": (datetime.now().astimezone() + timedelta(minutes=30)).replace(microsecond=0).isoformat(),
             "departure_time": (datetime.now().astimezone() + timedelta(minutes=150)).replace(microsecond=0).isoformat(),
             "vehicle_category": "sedan", "declared_eligibility": "permit_O", "access_needs": False})
        before = dict(calls)
        selected = recommendations["ranked_options"][0]["lot_id"]
        status = service.recheck_parking_status(selected)
        after = dict(calls)
    finally:
        service.estimate_arrival_time_availability, service.rank_parking_options = real_forecast, real_rank
    now = datetime.now().astimezone()
    newest = max(datetime.fromisoformat(o["timestamp"]) for o in status["observations"])
    cases["status_only_recheck"] = {
        "selected_lot": selected,
        "rechecked_lot": status["lot_id"],
        "same_lot": status["lot_id"] == selected,
        "every_observation_from_selected_lot": all(o["lot_id"] == selected for o in status["observations"]),
        "observations": len(status["observations"]),
        "newest_observation_age_seconds": round((now - newest).total_seconds(), 1),
        "newest_observation_within_120s": (now - newest).total_seconds() <= STALE_AFTER,
        "newest_observation_age_note": AGE_NOTE,
        "forecast_calls_during_recheck": after["forecast"] - before["forecast"],
        "ranking_calls_during_recheck": after["rank"] - before["rank"],
        "freshness_label_in_recheck_output": "stale" in status or "freshness" in status,
        "path": "CLI / service (app.py UC.1.18-UC.1.21); the web page has no recheck control",
    }
    return cases


# ------------------------------------------------------------------ 1.4.2 and DO-05

def forecast_case(name, lots_data, freshness, eligible):
    try:
        return _forecast_case(name, lots_data, freshness, eligible)
    except Exception as error:  # record, do not hide
        return {"case": name, "error": f"{type(error).__name__}: {error}"}


def _forecast_case(name, lots_data, freshness, eligible):
    trip = make_trip("2026-10-02T11:00:00-04:00")
    trip = {**trip, "arrival_time": "2026-10-02T11:00:00-04:00"}
    result = estimate_arrival_time_availability(
        lots_data, trip, WALKING, [{"lot_id": lot} for lot in eligible], freshness,
        forecast_validity_criteria=service.FORECAST_VALIDITY_CRITERIA)
    estimates = {e["lot_id"]: e for e in result["arrival_time_availability_estimates"]}
    status = result["forecast_validity_status"]
    capacity = {d["lot_id"]: d["capacity"] for d in lots_data}
    structural = {lot: (0 <= e["interval_lower"] <= e["available_spaces"] <= e["interval_upper"] <= capacity[lot])
                  for lot, e in estimates.items()}
    return {"case": name, "validity_status": status, "estimated_lots": sorted(estimates),
            "estimates": {lot: {k: e[k] for k in ("available_spaces", "interval_lower", "interval_upper",
                                                  "interval_level", "method")} for lot, e in estimates.items()},
            "unsupported_with_number": sorted(lot for lot in estimates if status.get(lot) != "supported"),
            "interval_structure_ok": structural,
            "interval_level": sorted({e.get("interval_level") for e in estimates.values()} - {None})}


def forecasts() -> list[dict]:
    base = {"occupied": 60, "capacity": 100, "observed_at": "2026-10-02T10:29:30-04:00"}
    return [
        forecast_case("supported LOT-1 + stale LOT-3",
                      [{"lot_id": "LOT-1", **base},
                       {"lot_id": "LOT-3", "occupied": 150, "capacity": 200,
                        "observed_at": "2026-10-02T10:27:00-04:00"}],
                      {"LOT-1": "current", "LOT-3": "stale"}, ["LOT-1", "LOT-3"]),
        forecast_case("invalid timestamp", [{"lot_id": "LOT-1", **base, "observed_at": "not a time"}],
                      {"LOT-1": "current"}, ["LOT-1"]),
        forecast_case("non-positive capacity", [{"lot_id": "LOT-1", **base, "capacity": 0, "occupied": 0}],
                      {"LOT-1": "current"}, ["LOT-1"]),
        forecast_case("not eligible", [{"lot_id": "LOT-1", **base}], {"LOT-1": "current"}, []),
    ]


def fr_1_4_2(cases: list[dict]) -> dict:
    """Compare the supported fixture lot with the predetermined expected value."""
    expected = json.loads(EXPECTED_1_4_2.read_text())
    case = next(c for c in cases if c["case"] == "supported LOT-1 + stale LOT-3")
    lot = expected["fixture"]["lot_id"]
    observed = {k: case.get("estimates", {}).get(lot, {}).get(k) for k in expected["expected"]}
    return {
        "expected_file": str(EXPECTED_1_4_2.relative_to(ROOT)),
        "expected": expected["expected"],
        "observed": observed,
        "estimate_matches_expected": observed == expected["expected"],
        "validity_status_matches_expected": case.get("validity_status") == expected["expected_validity_status"],
        "unsupported_with_number": sum(len(c.get("unsupported_with_number", [])) for c in cases),
    }


# ------------------------------------------------------------------ SR-14 (registered holdout, not rerun)

def sr14() -> dict:
    holdout = json.loads((ROOT / "docs/measurements/ch11/holdout/results.json").read_text())
    checks = holdout["sr14_checks"]
    scopes = holdout["breakdowns"]["scope"]
    trips = checks["primary option has a free space on arrival, at least 85 of 100 trips"]
    return {
        "source": "docs/measurements/ch11/holdout/results.json (single run, dc69b21; not rerun)",
        "script_commit": holdout["script_commit"],
        "primary_checks": checks,
        "suitability_one_sided_95_lower_bound": lower_bound(trips["successes"], trips["trips"]),
        "secondary_scopes": {name: {k: v for k, v in s.items() if "coverage" in k or k in ("n", "mae_f2",
                                                                                          "mae_baseline")}
                             for name, s in scopes.items()},
    }


# ------------------------------------------------------------------ browser timings

def read_csv(name):
    path = OUT / name
    if not path.exists():
        return None
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def browser_source(name: str) -> dict:
    """Commit and collection time of a browser evidence file, from evidence.json."""
    evidence = json.loads((OUT / "evidence.json").read_text()) if (OUT / "evidence.json").exists() else {}
    return evidence.get(name, {"evidence_file": name, "source_commit": None, "collected_at": None})


def nfr1(name: str = "nfr1_display.csv") -> dict:
    """A request counts only if the expected primary and backup are shown, results visible, within 5 s."""
    rows = read_csv(name)
    if not rows:
        return {"status": "Not Run", **browser_source(name)}
    times = sorted(float(r["display_ms"]) for r in rows)
    n = len(rows)
    pair_recorded = all(r.get("expected_primary") and r.get("shown_primary") for r in rows)
    correct = [pair_recorded and r["shown_primary"] == r["expected_primary"]
               and r["shown_backup"] == r["expected_backup"] for r in rows]
    ok = sum(c and float(r["display_ms"]) <= 5000 and r["results_visible"].lower() == "true"
             for c, r in zip(correct, rows))
    return {**browser_source(name), "requests": n,
            "median_ms": (times[n // 2 - 1] + times[n // 2]) / 2 if n % 2 == 0 else times[n // 2],
            "p95_nearest_rank_ms": times[max(0, -(-95 * n // 100) - 1)], "max_ms": times[-1],
            "correct_pair_recorded": pair_recorded, "correct_pair_shown": sum(correct),
            "results_visible": sum(r["results_visible"].lower() == "true" for r in rows),
            "correct_visible_within_5s": ok, "one_sided_95_lower_bound": lower_bound(ok, n)}


def nfr2(name: str = "nfr2_refresh.csv") -> dict:
    """Display refresh intervals from the time the new status was shown, not the API response time."""
    rows = read_csv(name)
    if not rows:
        return {"status": "Not Run", **browser_source(name)}
    gaps = lambda t: [(b - a) / 1000 for a, b in zip(t, t[1:])]  # noqa: E731
    response = gaps([int(r["received_epoch_ms"]) for r in rows])
    result = {**browser_source(name), "refreshes": len(rows),
              "response_intervals_s": response,
              "distinct_source_times": len({r["source_as_of"] for r in rows})}
    if "displayed_epoch_ms" not in rows[0]:
        return {**result, "display_time_recorded": False,
                "note": "only API response times were logged; display refresh not established"}
    shown = gaps([int(r["displayed_epoch_ms"]) for r in rows])
    return {**result, "display_time_recorded": True, "display_intervals": len(shown), "display_intervals_s": shown,
            "max_display_interval_s": max(shown) if shown else None, "within_60s": sum(i <= 60 for i in shown)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true",
                        help="write the verification record results.json instead of results-replay.json")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    here = {"source_commit": commit, "collected_at": now, "evidence_file": "computed by this script"}
    cases = forecasts()
    holdout = {"source_commit": "dc69b21", "collected_at": "2026-11-22T18:36:57-05:00",
               "evidence_file": "docs/measurements/ch11/holdout/results.json"}
    results = {
        "written_at": now,
        "written_by_commit": commit,
        "kind": "record" if args.record else "replay",
        "environment": {"python": platform.python_version(), "os": platform.platform()},
        "SR-08": {**here, **sr08()},
        "DO-07": {**here, **do07()},
        "1.4.4": {**here, **fr_1_4_4()},
        "1.4.2 / DO-05 forecast cases": {**here, "cases": cases},
        "1.4.2 expected-value comparison": {**here, **fr_1_4_2(cases)},
        "SR-14": {**holdout, **sr14()},
        "NFR.1": nfr1(),
        "NFR.2": nfr2(),
        "NFR.1 first attempt": nfr1("nfr1_display_attempt1.csv"),
        "NFR.2 first attempt": nfr2("nfr2_refresh_attempt1.csv"),
    }
    out = OUT / ("results.json" if args.record else "results-replay.json")
    out.write_text(json.dumps(results, indent=2, default=str) + "\n")
    print(json.dumps(results, indent=2, default=str))


if __name__ == "__main__":
    main()
