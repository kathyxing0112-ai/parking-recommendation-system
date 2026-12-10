"""Chapter 3 acceptance suite, traced to SPEC.md.

Each test corresponds to one need-to-requirement acceptance criterion. The
Chapter 3 placeholders were replaced on 2026-11-26 where the criterion can be
checked by the product or by inspecting repository records. One placeholder
stays red because its criterion needs a real pilot (SR-01); SPEC.md
"Verification Methods" says how it would be verified. The SR-09, SR-11 and
SR-15 user studies and the SR-06 handoff were run on 2026-12-09; their tests
read the stored records in docs/verification/ch14/.

Fixed dates are in simulated weeks 11-12 (2026-11-02 to 2026-11-15), inside the
confirmed rule table's dates and outside the holdout weeks 13-15. The SR-14
holdout result is read from its stored record; the holdout is never rerun.
"""

import csv
import json
import re
import statistics
import threading
import time
from datetime import datetime, timedelta, timezone
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path

import cornell_driver_interface as driver_interface
import parking_availability_data_sources as feed
import smart_parking_service as service
from apply_personal_data_retention_rules import apply_personal_data_retention_rules
from authorize_protected_data_operations import authorize_protected_data_operations
from contextual_information_sources import get_contextual_information
from cornell_transportation_and_parking_services import get_parking_rules_and_closures
from estimate_arrival_time_availability import estimate_arrival_time_availability
from parking_data_access import ParkingDataStore
from prepare_eligible_parking_information import prepare_eligible_parking_information
from present_parking_recommendations_and_status import (
    ADVISORY_NOTICE,
    NO_OPTION_NOTICE,
    present_parking_recommendations_and_status,
)
from rank_parking_options import rank_parking_options

ROOT = Path(__file__).resolve().parents[1]
LOTS = ["LOT-1", "LOT-2", "LOT-3"]
STALE_AFTER = service.DATA_VALIDATION_AND_FRESHNESS_RULES["stale_after_seconds"]
TEAM = {"Bochao Liang", "Katherine Xing", "Xichen Wang"}

MONDAY_9AM = "2026-11-09T09:00:00-05:00"        # week 12, weekday enforcement hours
CLOSURE_DAY_9AM = "2026-11-04T09:00:00-05:00"   # rule R-12: LOT-3 closed 08:00-18:00
SATURDAY_10AM = "2026-11-07T10:00:00-05:00"


# ------------------------------------------------------------------ helpers

def at(value: str) -> datetime:
    return datetime.fromisoformat(value)


def make_trip(arrival: str, eligibility="permit_O", access=False, hours=2, destination="Duffield Hall"):
    start = at(arrival)
    return {"destination": destination, "arrival_time": start.isoformat(),
            "departure_time": (start + timedelta(hours=hours)).isoformat(), "vehicle_category": "sedan",
            "declared_eligibility": eligibility, "access_needs": access}


def feed_events(observed_at: datetime, lot_ids=LOTS) -> list[dict]:
    """The simulated feed's report at observed_at (a 30-second report time)."""
    return feed.get_current_parking_availability(lot_ids, observed_at)


def run_flow(trip: dict, decision_time: datetime, events: list[dict]) -> dict:
    """A1 -> A2 -> R-04 guard -> A3 -> A4 at a fixed decision time, as smart_parking_service runs them."""
    rules = get_parking_rules_and_closures(trip["declared_eligibility"], trip["access_needs"])
    prepared = prepare_eligible_parking_information(
        {"message": "", "submitted_at": decision_time.isoformat()}, trip, {}, events, {},
        get_contextual_information(trip["destination"]), {},
        trip_request_validation_rules=service.TRIP_REQUEST_VALIDATION_RULES,
        information_acquisition_and_refresh_rules=service.INFORMATION_ACQUISITION_AND_REFRESH_RULES,
        data_validation_and_freshness_rules=service.DATA_VALIDATION_AND_FRESHNESS_RULES,
        parking_policy_constraints=rules,
        authorization_decision={"permitted": False},
    )
    forecast = estimate_arrival_time_availability(
        prepared["validated_parking_data"], prepared["normalized_trip_requirements"],
        prepared["validated_context_information"], prepared["eligible_parking_areas"],
        prepared["data_quality_and_freshness_status"],
        forecast_validity_criteria=service.FORECAST_VALIDITY_CRITERIA,
    )
    forecast = service.guard_forecasts(
        forecast, prepared["normalized_trip_requirements"], prepared["eligible_parking_areas"],
        prepared["validated_parking_data"], prepared["data_quality_and_freshness_status"], decision_time)
    ranked = rank_parking_options(
        prepared["normalized_trip_requirements"], prepared["validated_context_information"],
        prepared["eligible_parking_areas"], prepared["data_quality_and_freshness_status"],
        forecast["arrival_time_availability_estimates"], forecast["forecast_validity_status"],
        ranking_and_fallback_rules=service.RANKING_AND_FALLBACK_RULES,
    )
    presented = present_parking_recommendations_and_status(
        {}, {}, {}, prepared["validated_parking_data"], prepared["normalized_trip_requirements"],
        prepared["validated_context_information"], prepared["eligible_parking_areas"],
        prepared["data_quality_and_freshness_status"], forecast["arrival_time_availability_estimates"],
        forecast["forecast_validity_status"], ranked,
        authorization_decision={"permitted": False}, parking_policy_constraints=rules,
        presentation_and_explanation_rules=service.DATA_VALIDATION_AND_FRESHNESS_RULES,
    )
    return {"prepared": prepared, "forecast": forecast, "ranked": ranked, "presented": presented,
            "eligible": {area["lot_id"] for area in prepared["eligible_parking_areas"]},
            "options": presented["ranked_parking_recommendations"]}


def flow_at_age(trip: dict, observed_at: str, age_seconds: int) -> dict:
    """The flow when the newest observation is age_seconds old at decision time."""
    observed = at(observed_at)
    return run_flow(trip, observed + timedelta(seconds=age_seconds), feed_events(observed))


def live_trip(eligibility="visitor", minutes_ahead=30, hours=2, destination="Duffield Hall") -> dict:
    now = datetime.now().astimezone().replace(second=0, microsecond=0)
    return make_trip((now + timedelta(minutes=minutes_ahead)).isoformat(), eligibility,
                     hours=hours, destination=destination)


def page() -> str:
    return (ROOT / "web" / "index.html").read_text(encoding="utf-8")


def page_refresh_ms() -> int:
    return int(re.search(r"const REFRESH_MS = (\d+);", page()).group(1))


def markdown_table(text: str, heading: str) -> list[dict]:
    """Rows of the first pipe table after a heading line, as dicts keyed by the header cells."""
    lines = text[text.index(heading):].splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("|"))
    block = []
    for line in lines[start:]:
        if not line.startswith("|"):
            break
        block.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    header = block[0]
    return [dict(zip(header, cells)) for cells in block[2:]]  # block[1] is the --- row


class ShiftedFeed:
    """The simulated feed with its reports delayed, or cut off after a time (SR-08 cases)."""

    def __init__(self, delay_seconds=0, interrupted_after=None):
        self.delay = timedelta(seconds=delay_seconds)
        self.interrupted_after = interrupted_after

    get_lot_inventory = staticmethod(feed.get_lot_inventory)
    get_space_inventory = staticmethod(feed.get_space_inventory)

    def get_current_parking_availability(self, lot_ids, as_of):
        if self.interrupted_after is not None and as_of > self.interrupted_after:
            return []
        return feed.get_current_parking_availability(lot_ids, as_of - self.delay)

    def get_updated_parking_availability(self, lot_id, as_of):
        return self.get_current_parking_availability([lot_id], as_of)


def decisions_through_store(store: ParkingDataStore, times: list[datetime]) -> list[tuple]:
    """(decision time, A1.3 freshness, newest observation per lot) for each decision time."""
    results = []
    for decision_time in times:
        events = store.request_parking_availability({"lot_ids": LOTS, "as_of": decision_time.isoformat()})
        prepared = prepare_eligible_parking_information(
            {"message": "", "submitted_at": decision_time.isoformat()},
            make_trip((decision_time + timedelta(minutes=30)).isoformat(), "visitor"), {}, events, {},
            get_contextual_information("Duffield Hall"), {},
            trip_request_validation_rules=service.TRIP_REQUEST_VALIDATION_RULES,
            information_acquisition_and_refresh_rules=service.INFORMATION_ACQUISITION_AND_REFRESH_RULES,
            data_validation_and_freshness_rules=service.DATA_VALIDATION_AND_FRESHNESS_RULES,
            parking_policy_constraints=get_parking_rules_and_closures("visitor", False),
            authorization_decision={"permitted": False},
        )
        observed = {lot["lot_id"]: at(lot["observed_at"]) for lot in prepared["validated_parking_data"]}
        results.append((decision_time, prepared["data_quality_and_freshness_status"], observed))
    return results


def assert_no_older_observation_is_current(results):
    for decision_time, freshness, observed in results:
        for lot_id, status in freshness.items():
            if status == "current":
                assert (decision_time - observed[lot_id]).total_seconds() <= STALE_AFTER


# ------------------------------------------------------------------ SN-01

def test_SN01_SR01_mobility_value_against_static_baseline():
    assert False, ("SR-01: not run. The matched baseline/pilot search-time comparison needs "
                   "real drivers on real parking tasks, outside the simulated pilot (SPEC.md, "
                   "Verification Methods)")


# ------------------------------------------------------------------ SN-02

def test_SN02_SR02_only_approved_data_sources_are_used():
    """SR-02 (Inspection): every used data source has an owner, permitted use,
    permission evidence and review date in docs/data-sources.md, and the files
    the product reads are all covered by a listed source."""
    rows = markdown_table((ROOT / "docs" / "data-sources.md").read_text(encoding="utf-8"),
                          "## Used data sources")
    assert rows
    for row in rows:
        for field in ("Owner", "Permitted use", "Permission evidence"):
            assert row[field] and "to fill" not in row[field].lower(), (row["Source"], field)
        assert row["Owner"] in TEAM, row["Source"]
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["Reviewed on"]), (row["Source"], row["Reviewed on"])
        datetime.strptime(row["Reviewed on"], "%Y-%m-%d")

    listed = " ".join(row["Location in the repository"] for row in rows)
    used_files = [
        "parking_availability_data_sources/__init__.py",
        "data/simulated/occupancy_15min.csv",
        "cornell_transportation_and_parking_services/parking_rules.json",
        "contextual_information_sources/walking_times.csv",
        "contextual_information_sources/academic_calendar_fall2026.csv",
        "contextual_information_sources/campus_events_fall2026.csv",
        "contextual_information_sources/__init__.py",
    ]
    for path in used_files:
        assert (ROOT / path).exists(), path
        assert path in listed, f"{path} is read by the product but not in the source inventory"


def test_SN02_SR03_role_permissions_block_prohibited_operations():
    """SR-03 (Test): every operation by every role, checked against the SPEC.md
    three-role matrix; zero prohibited operations succeed. The product exposes
    no maintenance endpoint, so no protected operation is reachable over HTTP."""
    own = "own_session"
    trip_record_ops = {"save_trip_record": own, "read_trip_record": own, "update_trip_record": own}
    matrix = {  # SPEC.md SR-03
        "driver": {"submit_trip": "any", "view_results": "any", **trip_record_ops},
        "maintainer": {"submit_trip": "any", "view_results": "any", **trip_record_ops,
                       "change_parking_rules": "any", "change_simulator_settings": "any",
                       "change_model_version": "any"},
        "retention_service": {"delete_expired_trip_record": "any"},
    }
    operations = sorted({op for ops in matrix.values() for op in ops})
    sessions = [("s-1", "s-1"), ("s-1", "s-2"), (None, "s-1")]

    prohibited_successes = permitted_denials = 0
    for role in [*matrix, "unknown_role"]:
        for operation in operations:
            for caller, record in sessions:
                request = {"role": role, "operation": operation, "record_session_id": record}
                if caller is not None:
                    request["caller_session_id"] = caller
                permitted = authorize_protected_data_operations(
                    request, approved_role_permission_matrix=matrix)["permitted"]
                scope = matrix.get(role, {}).get(operation)
                expected = scope == "any" or (scope == own and caller is not None and caller == record)
                prohibited_successes += permitted and not expected
                permitted_denials += expected and not permitted
    assert prohibited_successes == 0
    assert permitted_denials == 0

    import web_app
    server = ThreadingHTTPServer(("127.0.0.1", 0), web_app.DriverRequestHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        for path in ("/api/rules", "/api/simulator", "/api/model", "/api/trip-records"):
            connection = HTTPConnection(*server.server_address, timeout=5)
            connection.request("POST", path, body="{}", headers={"Content-Type": "application/json"})
            assert connection.getresponse().status == 404, path
            connection.close()
    finally:
        server.shutdown()
        server.server_close()


def test_SN02_SR04_pilot_trip_records_expire_within_24_hours():
    """SR-04 (Inspection and Test): the pilot stores no trip record. After a
    request, the data store holds no table for trips and no trip value, and no
    component asks to store one. A6's 24-hour rule is checked just before and
    just after expiry for a later version that keeps records."""
    trip = live_trip(destination="Kimball Hall")
    result = driver_interface.confirm_trip_requirements(trip)
    assert result["ranked_options"]

    db = service._store()._db
    tables = {name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert tables == {"lots", "lot_zone_capacity", "spaces", "sensor_events", "rejected_events"}
    for table in tables:
        for row in db.execute(f"SELECT * FROM {table}"):
            assert not {trip["destination"], trip["arrival_time"], trip["departure_time"]} & set(map(str, row))

    flow = run_flow(make_trip("2026-11-09T10:00:00-05:00"), at(MONDAY_9AM), feed_events(at(MONDAY_9AM)))
    assert flow["prepared"]["personal_records_and_retention_metadata"] == []
    assert flow["presented"]["protected_data_operation_request"] is None

    now = datetime.now(timezone.utc)
    records = [{"record_id": "before-expiry", "submitted_at": (now - timedelta(hours=23, minutes=59)).isoformat()},
               {"record_id": "after-expiry", "submitted_at": (now - timedelta(hours=24, minutes=1)).isoformat()}]
    disposition = apply_personal_data_retention_rules(
        records, authorization_decision={"permitted": True},
        approved_data_retention_schedule={"retention_hours": 24})["personal_record_disposition_result"]
    assert disposition["authorized_for_deletion"] == ["after-expiry"]


# ------------------------------------------------------------------ SN-03

def test_SN03_SR05_requirements_baseline_is_traceable():
    """SR-05 (Inspection): SPEC.md names a source need and a verification method
    for every requirement SR-01 to SR-15, and the team has confirmed the table.
    The pull-request review part of SR-05 is checked on the pull requests."""
    spec = (ROOT / "SPEC.md").read_text(encoding="utf-8")
    section = spec[spec.index("# Verification Methods"):spec.index("# Data Contract")]
    assert re.search(r"Confirmed by the team on \d{4}-\d{2}-\d{2}", section), \
        "the team has not yet confirmed the verification methods"

    methods = {"Inspection", "Analysis", "Demonstration", "Test", "Modeling and Simulation"}
    rows = {row["Requirement"]: row for row in markdown_table(section, "# Verification Methods")}
    assert sorted(rows) == [f"SR-{n:02d}" for n in range(1, 16)]
    for requirement, row in rows.items():
        needs = re.findall(r"SN-0[1-8]", row["Source need"])
        assert needs, requirement
        for need in needs:
            need_section = spec[spec.index(f"## {need}"):]
            traces = need_section[:need_section.index("**Acceptance criteria**")]
            assert requirement in traces, f"{need} does not trace to {requirement}"
        named = {m.strip() for m in re.split(r"[;,]", re.sub(r"\(.*?\)", "", row["Verification method"]))}
        assert named and named <= methods, (requirement, row["Verification method"])


# ------------------------------------------------------------------ SN-04

def test_SN04_SR06_handoff_tasks_complete_without_author_help():
    """SR-06 (Demonstration): someone who did not author the handoff
    instructions completes all five core tasks from the documentation without
    author help (target 5/5). Reads the signed 2026-12-09 handoff record."""
    record = json.loads((ROOT / "docs" / "verification" / "ch14" / "sr06-handoff" / "record.json")
                        .read_text(encoding="utf-8"))
    assert record["runner_is_author"] is False
    assert record["runner"] not in {"Katherine Xing"}
    tasks = {task["task"]: task["result"] for task in record["tasks"]}
    assert sorted(tasks) == [1, 2, 3, 4, 5]
    assert all(result == "independent" for result in tasks.values()), tasks


def test_SN04_SR07_each_pilot_activity_has_an_owner():
    """SR-07 (Inspection): the dated responsibility matrix in SPEC.md names
    exactly one current team member for each of the seven pilot activities."""
    spec = (ROOT / "SPEC.md").read_text(encoding="utf-8")
    sr07 = spec[spec.index("- **SR-07:**"):]
    sr07 = sr07[:sr07.index("\n")]
    owners = dict(re.findall(r"([A-Za-z][A-Za-z /,]+?) — \*\*([A-Z][a-z]+ [A-Z][a-z]+)\*\*", sr07))
    activities = {"needs and Innoslate", "data and rules", "application development and maintenance",
                  "model evaluation", "testing/CI", "deployment demonstration", "final handoff"}
    assert set(owners) == activities
    assert set(owners.values()) <= TEAM, set(owners.values()) - TEAM
    assert re.search(r"\d{4}-\d{2}-\d{2}", sr07), "the matrix records no date"


# ------------------------------------------------------------------ SN-05

def test_SN05_SR08_parking_status_is_fresh():
    """SR-08 (Test): 30-second feed, display refresh of at most 60 s, at least
    95% of decisions on an observation at most 120 s old, and delayed or
    interrupted feeds never shown as current."""
    assert feed.FEED_INTERVAL_SECONDS == 30
    for second in (0, 7, 29, 30, 59):
        as_of = at(MONDAY_9AM) + timedelta(seconds=second)
        for event in feed_events(as_of, ["LOT-1"]):
            assert 0 <= (as_of - at(event["timestamp"])).total_seconds() < 30
    assert page_refresh_ms() <= 60_000

    # Decision set: every 37 minutes and 13 seconds over the week of 2026-11-09.
    start = at("2026-11-09T00:00:11-05:00")
    times = [start + timedelta(seconds=2233 * n) for n in range(250)]
    results = decisions_through_store(ParkingDataStore(), times)
    supported = sum(all(status == "current" for status in freshness.values()) and len(freshness) == 3
                    for _, freshness, _ in results)
    assert supported / len(results) >= 0.95
    assert_no_older_observation_is_current(results)

    # Delayed reports: 60 s late is still current; 150 s late is never current.
    delayed = decisions_through_store(ParkingDataStore(data_source=ShiftedFeed(60)), times[:20])
    assert all(set(freshness.values()) == {"current"} for _, freshness, _ in delayed)
    late = decisions_through_store(ParkingDataStore(data_source=ShiftedFeed(150)), times[:20])
    assert all(set(freshness.values()) == {"stale"} for _, freshness, _ in late)

    # Interruption: the feed stops; within 120 s the data is current, after it stale.
    cut = at("2026-11-10T12:00:00-05:00")
    store = ParkingDataStore(data_source=ShiftedFeed(interrupted_after=cut))
    interrupted = decisions_through_store(store, [cut, cut + timedelta(seconds=90), cut + timedelta(seconds=121),
                                                  cut + timedelta(minutes=10)])
    assert [set(f.values()) for _, f, _ in interrupted] == [{"current"}, {"current"}, {"stale"}, {"stale"}]
    assert_no_older_observation_is_current(delayed + late + interrupted)


def test_SN05_SR09_stale_observations_are_labeled():
    """SR-09 (Test): at 119 and 120 s an option is current, at 121 s and after a
    feed interruption it carries the stale label and its last-observed time; a
    source with no usable timestamp is never current. The user-recognition part
    (9 of 10 users) is verified under SN-07."""
    trip = make_trip("2026-11-09T10:00:00-05:00")
    for age, stale in ((119, False), (120, False), (121, True), (600, True)):
        options = flow_at_age(trip, MONDAY_9AM, age)["options"]
        assert options
        for option in options:
            assert option["stale"] is stale, (age, option["lot_id"])
            assert option["last_observed_at"] == at(MONDAY_9AM).isoformat()

    # No usable timestamp: LOT-1's events carry an unreadable time.
    events = [{**event, "timestamp": "not a time"} if event["lot_id"] == "LOT-1" else event
              for event in feed_events(at(MONDAY_9AM))]
    flow = run_flow(trip, at(MONDAY_9AM) + timedelta(seconds=10), events)
    assert flow["prepared"]["data_quality_and_freshness_status"]["LOT-1"] == "stale"
    assert "LOT-1" not in {option["lot_id"] for option in flow["options"]}

    # The page shows the label for a stale option, next to the observation time.
    assert '${option.stale ? "Data is out of date. " : ""}Data updated' in page()


# ------------------------------------------------------------------ SN-06

RULE_CASES = [
    # (case, arrival, declared eligibility, access needs, areas the confirmed rule table allows)
    ("permit holder, weekday enforcement hours", MONDAY_9AM, "permit_O", False, {"LOT-1", "LOT-2", "LOT-3"}),
    ("visitor: permit-only LOT-3 has no allowing rule", MONDAY_9AM, "visitor", False, {"LOT-1", "LOT-2"}),
    ("visitor with access needs", MONDAY_9AM, "visitor", True, {"LOT-1", "LOT-2"}),
    ("permit holder with access needs", MONDAY_9AM, "permit_O", True, {"LOT-1", "LOT-2", "LOT-3"}),
    ("closure: LOT-3 closed on 2026-11-04", CLOSURE_DAY_9AM, "permit_O", False, {"LOT-1", "LOT-2"}),
    ("time: LOT-3 permit hours end at 17:00", "2026-11-09T16:00:00-05:00", "permit_O", False, {"LOT-1", "LOT-2"}),
    ("time: evening, no LOT-3 rule", "2026-11-09T18:00:00-05:00", "permit_O", False, {"LOT-1", "LOT-2"}),
    ("time: weekend, no LOT-3 rule", SATURDAY_10AM, "permit_O", False, {"LOT-1", "LOT-2"}),
]


def run_rule_case(arrival, eligibility, access, destination="Duffield Hall"):
    decision_time = at(arrival) - timedelta(hours=1)
    return run_flow(make_trip(arrival, eligibility, access, destination=destination),
                    decision_time, feed_events(decision_time))


def test_SN06_SR10_recommendations_follow_confirmed_rules():
    """SR-10 (Test): in the agreed permit, visitor, accessibility, closure and
    time cases, the eligible areas match the confirmed rule table exactly, and
    100% of returned options are allowed; an area no rule resolves is not
    asserted eligible."""
    assert get_parking_rules_and_closures("permit_O", False)["version"] == "confirmed-2026-11-03"
    evaluated = matching = 0
    for case, arrival, eligibility, access, allowed in RULE_CASES:
        flow = run_rule_case(arrival, eligibility, access)
        assert flow["eligible"] == allowed, case
        for option in flow["options"]:
            evaluated += 1
            matching += option["lot_id"] in allowed
            assert f"eligible for {eligibility}" in option["explanation"]
    assert evaluated and matching == evaluated


# ------------------------------------------------------------------ SN-07

def test_SN07_SR08_drivers_see_fresh_parking_status():
    """SR-08 (Test): what the driver sees is timestamped and current: each
    returned option carries an observation at most 120 s old, the live status
    view's newest round is the present one, and the page refreshes it at most
    every 60 s."""
    result = driver_interface.confirm_trip_requirements(live_trip())
    assert result["ranked_options"]
    now = datetime.now().astimezone()
    for option in result["ranked_options"]:
        assert (now - at(option["last_observed_at"])).total_seconds() <= STALE_AFTER
        assert option["stale"] is False

    live = driver_interface.get_live_parking_status()
    assert live["data_mode"] == "simulated"
    newest = at(live["rounds"][-1]["as_of"])
    assert abs((datetime.now().astimezone() - newest).total_seconds()) <= 60
    assert page_refresh_ms() <= 60_000
    assert "setInterval(refreshLive, REFRESH_MS)" in page()


USER_STUDIES = ROOT / "docs" / "verification" / "ch14" / "user-studies"


def user_study(study: str) -> tuple[dict, dict]:
    """Responses of one user study, scored against the answer key:
    {participant: {item: (answer, correct, seconds)}} and the key itself."""
    key = json.loads((USER_STUDIES / "answer-key.json").read_text(encoding="utf-8"))[study]
    scored: dict = {}
    with (USER_STUDIES / "responses.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["study"] == study:
                seconds = float(row["seconds"]) if row["seconds"] else None
                scored.setdefault(row["participant"], {})[row["item"]] = (
                    row["answer"], row["answer"] == key[row["item"]], seconds)
    for answers in scored.values():
        assert set(answers) == set(key), answers
    return scored, key


def test_SN07_SR09_drivers_recognize_stale_status():
    """SR-09 (Analysis, user recognition): at least 9 of 10 test users judge
    all four screens correctly, two stale and two fresh."""
    scored, key = user_study("SR-09")
    assert len(scored) == 10
    assert sorted(set(key.values())) == ["不能，数据已经过期", "能，数据是最新的"]
    recognized = [p for p, answers in scored.items() if all(ok for _, ok, _ in answers.values())]
    assert len(recognized) >= 9, recognized


def test_SN07_SR11_drivers_interpret_parking_information():
    """SR-11 (Analysis): at least 10 users attempt the five agreed tasks
    (availability, forecast uncertainty, eligibility, freshness); at least 85%
    of all attempts match the answer key, and each task's median time is at
    most 60 s. Every participant who took part is counted."""
    scored, key = user_study("SR-11")
    assert len(scored) >= 10
    attempts = [ok for answers in scored.values() for _, ok, _ in answers.values()]
    assert len(attempts) == 5 * len(scored)
    assert sum(attempts) >= 0.85 * len(attempts), sum(attempts)
    for task in key:
        times = [answers[task][2] for answers in scored.values()]
        assert None not in times, task
        assert statistics.median(times) <= 60, (task, statistics.median(times))


def test_SN07_SR15_drivers_understand_recommendation_reasons():
    """SR-15 (Analysis, user comprehension): in the two agreed scenarios
    (forecast-based ranking and the no-forecast fallback), at least 85% of 20
    user explanations give the reason the ranking logic actually used."""
    scored, _ = user_study("SR-15")
    explanations = [ok for answers in scored.values() for _, ok, _ in answers.values()]
    assert len(explanations) == 20
    assert sum(explanations) >= 0.85 * len(explanations), sum(explanations)


# ------------------------------------------------------------------ SN-08

def test_SN08_SR10_returned_options_are_policy_eligible():
    """SR-10 (Test): ineligible areas are removed before ranking. For Lincoln
    Hall, LOT-3 is the nearest lot, yet a visitor is never offered it."""
    walking = {item["lot_id"]: item["walking_time_minutes"] for item in get_contextual_information("Lincoln Hall")}
    assert min(walking, key=walking.get) == "LOT-3"
    for case, arrival, eligibility, access, allowed in RULE_CASES:
        flow = run_rule_case(arrival, eligibility, access, destination="Lincoln Hall")
        assert {option["lot_id"] for option in flow["ranked"]} <= allowed, case
        assert {option["lot_id"] for option in flow["options"]} <= allowed, case
    visitor = run_rule_case(MONDAY_9AM, "visitor", False, destination="Lincoln Hall")
    assert "LOT-3" not in {option["lot_id"] for option in visitor["ranked"]}


def test_SN08_SR12_six_trip_fields_are_confirmed_and_validated():
    """SR-12 (Test): the confirmed request is exactly the six fields the driver
    confirmed; a missing field or an invalid value blocks the recommendation."""
    known = [live_trip("permit_O", destination="Upson Hall"),
             {**live_trip("visitor", minutes_ahead=600, destination="Gates Hall"), "vehicle_category": "suv",
              "access_needs": True},
             live_trip("visitor", minutes_ahead=71 * 60, hours=1, destination="Rhodes Hall")]
    for trip in known:
        result = service.find_suitable_parking(trip)
        assert result["trip_summary"] == trip
        assert result["ranked_options"]

    good = live_trip()
    arrival = at(good["arrival_time"])
    invalid = {
        "destination": "Nowhere Hall",
        "arrival_time": (arrival - timedelta(hours=2)).isoformat(),          # before submission
        "departure_time": (arrival - timedelta(minutes=5)).isoformat(),      # before arrival
        "vehicle_category": "truck",
        "declared_eligibility": "staff",
        "access_needs": "yes",
    }
    beyond_window = {"arrival_time": (arrival + timedelta(hours=73)).isoformat(),
                     "departure_time": (arrival + timedelta(hours=75)).isoformat()}
    no_offset = {"arrival_time": arrival.replace(tzinfo=None).isoformat()}
    cases = [{k: v for k, v in good.items() if k != field} for field in good]
    cases += [{**good, field: value} for field, value in invalid.items()]
    cases += [{**good, **beyond_window}, {**good, **no_offset}]
    assert len(cases) == 14
    for trip in cases:
        result = service.find_suitable_parking(trip)
        assert result["status"] == "invalid_trip_request", trip
        assert result["ranked_options"] == []


def test_SN08_SR13_primary_and_backup_are_ranked_within_five_seconds():
    """SR-13 (Test): 30 valid local requests with two eligible areas each get a
    primary and a backup within 5 s; scores follow S = 0.40W + 0.40A + 0.20Q
    with the frozen tie-breaks; without a supported forecast for every area the
    labeled walking-time fallback is used; one area gives one option, none gives
    the no-option notice; nothing implies a reservation or guarantee."""
    for n in range(30):
        trip = live_trip("visitor", minutes_ahead=30 + 140 * n)
        started = time.perf_counter()
        result = driver_interface.confirm_trip_requirements(trip)
        elapsed = time.perf_counter() - started
        assert elapsed < 5, (n, elapsed)
        options = result["ranked_options"]
        assert [(o["rank"], o["role"]) for o in options] == [(1, "primary"), (2, "backup")], n
        assert result["advisory_notice"] == ADVISORY_NOTICE

    # Scored ranking: recompute S from the estimates the ranking received.
    flow = flow_at_age(make_trip("2026-11-09T10:00:00-05:00"), MONDAY_9AM, 30)
    assert flow["ranked"][0]["ranking_basis"] == "score"
    estimates = {e["lot_id"]: e for e in flow["forecast"]["arrival_time_availability_estimates"]}
    walking = {c["lot_id"]: c["walking_time_minutes"] for c in flow["prepared"]["validated_context_information"]}
    w_min, w_max = min(walking[lot] for lot in estimates), max(walking[lot] for lot in estimates)

    def score(lot):
        e = estimates[lot]
        walk = 1 if w_max == w_min else (w_max - walking[lot]) / (w_max - w_min)
        certainty = 1 - (e["interval_upper"] - e["interval_lower"]) / e["capacity"]
        return round(0.40 * walk + 0.40 * e["available_spaces"] / e["capacity"] + 0.20 * certainty, 6)

    expected = sorted(estimates, key=lambda lot: (-score(lot), walking[lot], lot))[:2]
    assert [o["lot_id"] for o in flow["ranked"]] == expected
    for option in flow["ranked"]:
        assert option["score"] == score(option["lot_id"])

    # Fallback: at 121 s no forecast is supported, so walking time orders the areas.
    fallback = flow_at_age(make_trip("2026-11-09T10:00:00-05:00"), MONDAY_9AM, 121)
    eligible = fallback["eligible"]
    assert [o["lot_id"] for o in fallback["ranked"]] == sorted(eligible, key=lambda lot: (walking[lot], lot))[:2]
    for option in fallback["options"]:
        assert option["ranking_basis"] == "fallback_walking_time"
        assert "ranked by walking time" in option["explanation"]

    # One eligible area, then none.
    one = run_flow(make_trip("2026-11-09T10:00:00-05:00", "visitor"), at(MONDAY_9AM),
                   feed_events(at(MONDAY_9AM), ["LOT-2", "LOT-3"]))
    assert [o["lot_id"] for o in one["options"]] == ["LOT-2"]
    assert one["options"][0]["role"] == "primary"
    none = run_flow(make_trip("2026-11-09T10:00:00-05:00", "visitor"), at(MONDAY_9AM),
                    feed_events(at(MONDAY_9AM), ["LOT-3"]))
    assert none["options"] == []
    assert none["presented"]["advisory_notice"] == NO_OPTION_NOTICE

    affirmative = ("is reserved", "reserved for you", "is guaranteed", "guaranteed space", "guaranteed to")
    for option in flow["options"] + fallback["options"] + one["options"]:
        assert not any(claim in option["explanation"].lower() for claim in affirmative)


def test_SN08_SR14_arrival_forecasts_are_valid_and_evaluated():
    """SR-14 (Test and Analysis): a forecast only from a current observation with
    positive capacity, for the captured arrival time, 0-72 h ahead, with an 80%
    interval; withheld when the observation ages past 120 s before display; and
    the single holdout evaluation in its stored record met all three checks."""
    observed = at(MONDAY_9AM)
    for lead in (0, 15, 37, 120, 179, 180, 600, 48 * 60, 72 * 60):
        arrival = observed + timedelta(minutes=lead)
        flow = run_flow(make_trip(arrival.isoformat()), observed, feed_events(observed))
        estimates = flow["forecast"]["arrival_time_availability_estimates"]
        assert {e["lot_id"] for e in estimates} == flow["eligible"], lead
        for e in estimates:
            assert e["interval_level"] == 0.8
            assert 0 <= e["interval_lower"] <= e["available_spaces"] <= e["interval_upper"] <= e["capacity"]
            assert e["capacity"] > 0
            assert at(e["arrival_time"]) == arrival       # not shifted to a grid point
            assert e["lead_minutes"] == lead
            assert e["long_range"] is (lead >= 180)

    # Withheld: stale observation, zero capacity, arrival beyond 72 h, aged before display.
    assert flow_at_age(make_trip("2026-11-09T10:00:00-05:00"), MONDAY_9AM, 121)["forecast"][
        "arrival_time_availability_estimates"] == []
    zero = estimate_arrival_time_availability(
        [{"lot_id": "LOT-1", "occupied": 0, "capacity": 0, "observed_at": MONDAY_9AM}],
        {"arrival_time": "2026-11-09T10:00:00-05:00"}, [], [{"lot_id": "LOT-1"}], {"LOT-1": "current"},
        forecast_validity_criteria=service.FORECAST_VALIDITY_CRITERIA)
    assert zero["forecast_validity_status"]["LOT-1"] == "unsupported"
    beyond = estimate_arrival_time_availability(
        [{"lot_id": "LOT-1", "occupied": 10, "capacity": 200, "observed_at": MONDAY_9AM}],
        {"arrival_time": (observed + timedelta(hours=72, minutes=1)).isoformat()}, [],
        [{"lot_id": "LOT-1"}], {"LOT-1": "current"},
        forecast_validity_criteria=service.FORECAST_VALIDITY_CRITERIA)
    assert beyond["forecast_validity_status"]["LOT-1"] == "unsupported"
    fresh = run_flow(make_trip("2026-11-09T10:00:00-05:00"), observed + timedelta(seconds=30), feed_events(observed))
    prepared = fresh["prepared"]
    raw = estimate_arrival_time_availability(
        prepared["validated_parking_data"], prepared["normalized_trip_requirements"],
        prepared["validated_context_information"], prepared["eligible_parking_areas"],
        prepared["data_quality_and_freshness_status"], forecast_validity_criteria=service.FORECAST_VALIDITY_CRITERIA)
    aged = service.guard_forecasts(raw, prepared["normalized_trip_requirements"], prepared["eligible_parking_areas"],
                                   prepared["validated_parking_data"], prepared["data_quality_and_freshness_status"],
                                   observed + timedelta(seconds=121))
    assert aged["arrival_time_availability_estimates"] == []
    assert set(aged["withheld"].values()) == {"observation_aged_before_display"}

    # The holdout record (run once, script commit d0dbe52); the checks are recomputed from its numbers.
    holdout = ROOT / "docs" / "measurements" / "ch11" / "holdout"
    results = json.loads((holdout / "results.json").read_text(encoding="utf-8"))
    assert results["weeks"] == "holdout"
    assert results["script_commit"].startswith("d0dbe52")
    assert results["model_manifest"]["t_c_minutes"] == 180
    checks = results["sr14_checks"]
    mae = checks["MAE not above the baseline (weighted, all day)"]
    assert mae["alt_f2"] <= mae["baseline"]
    assert 0.75 <= checks["80% interval coverage within 0.75-0.85 (weighted, all day)"]["coverage"] <= 0.85
    trips_check = checks["primary option has a free space on arrival, at least 85 of 100 trips"]
    assert trips_check["trips"] == 100 and trips_check["successes"] >= 85
    assert all(check["met"] for check in checks.values())

    with (holdout / "trips.csv").open(newline="", encoding="utf-8") as file:
        trips = list(csv.DictReader(file))
    bands = {"0-1h": (0, 60), "1-6h": (60, 360), "6-24h": (360, 1440), "24-48h": (1440, 2880),
             "48-72h": (2880, 4320)}
    assert len(trips) == 100
    for band, (low, high) in bands.items():
        in_band = [t for t in trips if t["band"] == band]
        assert len(in_band) == 20, band
        assert all(low <= int(t["lead_minutes"]) <= high for t in in_band), band
    assert sum(t["success"] == "True" for t in trips) == trips_check["successes"]


def test_SN08_SR15_returned_options_have_faithful_explanations():
    """SR-15 (Test): every returned option explains its eligibility basis,
    walking time and data age, and names only the factors the ranking used: the
    forecast and its 80% range when scored, and that forecasts are unavailable
    when the walking-time fallback is used. The user-comprehension part
    (85% of 20 responses) is verified under SN-07."""
    weights = set(service.RANKING_AND_FALLBACK_RULES["weights"])
    assert weights == {"walking_time", "availability", "uncertainty"}
    trip = make_trip("2026-11-09T10:00:00-05:00")

    scored = flow_at_age(trip, MONDAY_9AM, 30)
    estimates = {e["lot_id"]: e for e in scored["forecast"]["arrival_time_availability_estimates"]}
    for option in scored["options"]:
        text = option["explanation"]
        e = estimates[option["lot_id"]]
        assert f"eligible for {trip['declared_eligibility']}" in text
        assert f"{option['walking_time_minutes']} min walk" in text
        assert option["last_observed_at"]
        assert f"about {e['available_spaces']} free" in text
        assert f"80% range {e['interval_lower']}-{e['interval_upper']}" in text
        assert "Ranked by walking time, forecast free spaces and forecast certainty." in text
        assert option["forecast"]["available_spaces"] == e["available_spaces"]

    fallback = flow_at_age(trip, MONDAY_9AM, 121)
    for option in fallback["options"]:
        text = option["explanation"]
        assert f"eligible for {trip['declared_eligibility']}" in text
        assert f"{option['walking_time_minutes']} min walk" in text
        assert "Forecast at arrival" not in text
        assert option["forecast"] is None
        assert "A forecast is unavailable" in text and "ranked by walking time" in text
