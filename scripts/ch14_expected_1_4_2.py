"""Chapter 14, VR 1.4.2: predetermined expected estimate for the supported fixture lot.

The success criterion for 1.4.2 (docs/verification/ch14-success-criteria.md)
asks for comparison "against predetermined fixture values, not observed
results". This script computes the expected value for the supported lot of
the two-lot fixture in scripts/ch14_verification.py WITHOUT the product's
forecast module (estimate_arrival_time_availability). It rebuilds the model
inputs with the training pipeline's own code (scripts/spike_forecast.py:
week_before, profile, FEATURES) from data/simulated/occupancy_15min.csv, then
applies the ALT-F2 rules written in ADR-0004 and the model manifest:

  * LightGBM quantile models predict the departure from the target-time
    profile; add the profile, multiply by capacity, clip to [0, capacity];
  * widen q10 / q90 by the calibration amount of the lead-time band;
  * the 0-minute point is the current count;
  * an arrival between two grid leads is interpolated linearly;
  * the output is whole spaces: the estimate is rounded to the nearest space,
    the interval outward (lower bound down, upper bound up), so rounding never
    narrows the 80% interval.

Run once, before the comparison, and commit the output:
    python scripts/ch14_expected_1_4_2.py
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import lightgbm as lgb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import spike_forecast as sf  # noqa: E402

MODEL = ROOT / "estimate_arrival_time_availability" / "model"
OUT = ROOT / "docs" / "verification" / "ch14" / "expected" / "1_4_2_expected.json"

# The fixture "supported LOT-1 + stale LOT-3" in scripts/ch14_verification.py
LOT, OCCUPIED, CAPACITY = "LOT-1", 60, 100
OBSERVED_AT = "2026-10-02T10:29:30-04:00"
ARRIVAL = "2026-10-02T11:00:00-04:00"


def main() -> None:
    manifest = json.loads((MODEL / "manifest.json").read_text())
    assert manifest["features"] == sf.FEATURES, "training and model feature lists differ"
    df = pd.read_csv(sf.DATA)
    df["t"] = pd.to_datetime(df["as_of_timestamp"], utc=True)
    rate = df[df["lot_id"] == LOT].set_index("t").sort_index()["occupancy_rate"]
    rows = df[df["lot_id"] == LOT].set_index("t").sort_index()

    observed = pd.Timestamp(OBSERVED_AT)
    arrival = pd.Timestamp(ARRIVAL)
    origin = observed.tz_convert("UTC").floor("15min")
    lead = (arrival - observed).total_seconds() / 60
    rate_now = OCCUPIED / CAPACITY
    look = lambda at: rate.reindex(pd.DatetimeIndex([at])).to_numpy()[0]  # noqa: E731
    lags = {m: look(origin - pd.Timedelta(minutes=m)) for m in (15, 30, 45, 60)}
    rolling = sum(lags.values()) / 4
    o_idx = pd.DatetimeIndex([origin])
    origin_profile = sf.profile(rate, o_idx)[0]
    origin_local = origin.tz_convert(sf.LOCAL)

    grid = [g for g in manifest["model_grid_minutes"] if 0 < g < manifest["t_c_minutes"]]
    left = max([0] + [g for g in grid if g <= lead])
    right = min(g for g in grid if g >= lead)
    boosters = {q: lgb.Booster(model_file=str(MODEL / f"short_q{int(q * 100)}.txt")) for q in sf.QUANTILES}

    points = {0: (float(OCCUPIED),) * 3}
    inputs = {}
    for g in sorted({left, right} - {0}):
        target = origin + pd.Timedelta(minutes=g)
        t_idx = pd.DatetimeIndex([target])
        ctx = rows.loc[target]
        target_local = target.tz_convert(sf.LOCAL)
        features = {
            "lot_code": manifest["lot_codes"][LOT], "lead": g,
            "origin_minute": origin_local.hour * 60 + origin_local.minute,
            "rate_now": rate_now, "lag_15": lags[15], "lag_30": lags[30], "lag_60": lags[60],
            "rolling_mean_1h": rolling,
            "same_time_last_week": rate.reindex(sf.week_before(o_idx)).to_numpy()[0],
            "target_last_week": rate.reindex(sf.week_before(t_idx)).to_numpy()[0],
            "target_minute": target_local.hour * 60 + target_local.minute,
            "event_flag": int(ctx["event_flag"]),
            **{c: ctx[c] for c in sf.TARGET_CONTEXT},
            "origin_profile": origin_profile, "target_profile": sf.profile(rate, t_idx)[0],
            "dev_now": rate_now - origin_profile, "dev_1h": rolling - origin_profile,
        }
        row = [[float(features[name]) for name in sf.FEATURES]]
        clip = lambda v: min(max(v, 0.0), CAPACITY)  # noqa: E731
        low, mid, high = sorted(clip((boosters[q].predict(row)[0] + features["target_profile"]) * CAPACITY)
                                for q in sf.QUANTILES)
        extra = manifest["interval_widening_spaces"]["0-1h" if g <= 60 else "1-6h"]
        points[g] = (clip(low - extra), mid, clip(high + extra))
        inputs[str(g)] = {k: (float(v) if not isinstance(v, str) else v) for k, v in features.items()}

    share = 0.0 if right == left else (lead - left) / (right - left)
    low, mid, high = (a + (b - a) * share for a, b in zip(points[left], points[right]))
    expected = {
        "available_spaces": CAPACITY - mid,
        "interval_lower": CAPACITY - high,
        "interval_upper": CAPACITY - low,
    }
    record = {
        "vr": "1.4.2 Estimate Arrival Time Availability (264294)",
        "computed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "method": "independent of estimate_arrival_time_availability; inputs rebuilt with scripts/spike_forecast.py "
                  "helpers from data/simulated/occupancy_15min.csv; ALT-F2 rules from ADR-0004 and manifest.json",
        "fixture": {"lot_id": LOT, "occupied": OCCUPIED, "capacity": CAPACITY, "observed_at": OBSERVED_AT,
                    "arrival_time": ARRIVAL, "lead_minutes": lead, "grid_leads_used": [left, right]},
        "expected_unrounded": {k: round(v, 4) for k, v in expected.items()},
        "expected": {
            "available_spaces": math.floor(expected["available_spaces"] + 0.5),
            "interval_lower": math.floor(expected["interval_lower"]),
            "interval_upper": math.ceil(expected["interval_upper"]),
            "interval_level": 0.8,
        },
        "expected_validity_status": {"LOT-1": "supported", "LOT-3": "unsupported"},
        "comparison_rule": "the product's available_spaces, interval_lower, interval_upper and interval_level "
                           "equal the expected values exactly",
        "occupied_points_by_lead": {str(k): [round(x, 4) for x in v] for k, v in points.items()},
        "model_inputs_by_lead": inputs,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record["expected"], indent=2))


if __name__ == "__main__":
    main()
