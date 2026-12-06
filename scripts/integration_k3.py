"""Chapter 13 K3: run the integration steps in order and record the evidence.

Follows the integration sequence (B3, V3 proposal): one step at a time, each
adding one boundary. For every step the script records the build revision,
what was run, the expected and actual result, the failure behavior checked
and the time taken. Steps:

  0  baseline: generated contract stubs and interface conformance
  1  INT-2  C.1.1 adapter <-> local Qwen3 4B: adapter and containment tests,
            live model cases, and the model made unreachable
  2  INT-3, INT-4  data access, X.C.2 feed, X.C.3 / X.C.4 tables, A1
  3  INT-5, INT-6  A1 -> A2 -> forecast guard -> A3, A4
  4  INT-7  A3 -> A4 -> driver interface; CLI run of UC.1 (python app.py)
  5  INT-1  REST API and front end: 30 timed runs through /api/interpret and
            /api/confirm for each scenario (scripts/measure_uc1.py --http)
  6  remaining thread (Seq #11-#16 through the CLI, covered by step 4's run)
     and INT-8, A5/A6: contract-level checks only. No product code calls
     A5 or A6, because no trip record is stored.
  7  clean machine: done by a teammate in Codespaces (task X2), not here.

Model output is not written to disk (SR-04): for the live cases only the
adapter status, missing fields and verdict are kept. All messages are
simulated.

Usage, from the repository root, with Ollama running and qwen3:4b pulled:

    python scripts/integration_k3.py
    python scripts/integration_k3.py --runs 30 --out docs/integration/evidence/<date>
"""

import argparse
import contextlib
import io
import json
import platform
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

PY = sys.executable

STEP_TESTS = {
    0: ["tests/test_interface_contract.py"],
    1: ["tests/test_model_adapter.py", "tests/test_integration_containment.py"],
    2: ["tests/test_data_access.py", "tests/test_simulated_context.py", "tests/test_rule_table.py",
        "tests/test_a1_modules_independent.py", "tests/test_eligibility_filter.py",
        "tests/test_eligibility_filter_independent.py",
        "tests/test_functional_requirements.py::test_FR_1_4_1_prepares_eligible_parking_information"],
    3: ["tests/test_a2_forecast.py", "tests/test_arrival_window.py", "tests/test_r04_forecast_guard.py",
        "tests/test_functional_requirements.py::test_FR_1_4_2_estimates_arrival_time_availability"],
    4: ["tests/test_functional_requirements.py::test_FR_1_4_3_ranks_parking_options",
        "tests/test_functional_requirements.py::test_FR_1_4_3_tie_breaks_follow_sr13",
        "tests/test_functional_requirements.py::test_FR_1_4_4_presents_parking_recommendations_and_status"],
    5: ["tests/test_stage_timing.py", "tests/test_measure_uc1.py"],
    6: ["tests/test_functional_requirements.py::test_FR_1_4_5_authorizes_protected_data_operations",
        "tests/test_functional_requirements.py::test_FR_1_4_6_applies_personal_data_retention_rules",
        "tests/test_spec_acceptance.py::test_SN02_SR03_role_permissions_block_prohibited_operations",
        "tests/test_spec_acceptance.py::test_SN02_SR04_pilot_trip_records_expire_within_24_hours"],
}

STEP_NAMES = {
    0: "Stub baseline",
    1: "INT-2 adapter <-> Qwen3",
    2: "INT-3, INT-4 data, rules, A1",
    3: "INT-5, INT-6 forecast and guard",
    4: "INT-7 rank and present; CLI",
    5: "INT-1 REST and front end",
    6: "Seq #11-#16; INT-8 A5/A6 (contract level)",
}


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def environment() -> dict:
    env = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": git("rev-parse", "--short", "HEAD"),
        "uncommitted_changes": bool(git("status", "--porcelain", "--untracked-files=no")),
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
    }
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=3) as r:
            env["ollama"] = json.load(r)["version"]
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3) as r:
            for m in json.load(r)["models"]:
                if m["name"] == "qwen3:4b":
                    env["model"] = {"name": m["name"], "digest": m["digest"][:12],
                                    "quantization": m.get("details", {}).get("quantization_level")}
    except OSError:
        env["ollama"] = "not reachable"
    return env


def run_tests(selection: list[str]) -> dict:
    start = time.perf_counter()
    out = subprocess.run([PY, "-m", "pytest", *selection, "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT, capture_output=True, text=True)
    last = (out.stdout.strip().splitlines() or [""])[-1]
    counts = {k: int(n) for n, k in re.findall(r"(\d+) (passed|failed|error|errors|skipped)", last)}
    return {"selection": selection, "summary": last, "passed": counts.get("passed", 0),
            "failed": counts.get("failed", 0) + counts.get("error", 0) + counts.get("errors", 0),
            "seconds": round(time.perf_counter() - start, 1), "ok": out.returncode == 0}


def live_model_cases() -> dict:
    """The live_model_check cases through the real adapter; verdicts only, no raw output."""
    import live_model_check as lmc
    cases = []
    for case in lmc.CASES:
        start = time.perf_counter()
        with contextlib.redirect_stdout(io.StringIO()):  # drops the printed raw reply
            result = lmc.run(case["name"], case["message"])
        cases.append({
            "case": case["name"],
            "status": result["status"],
            "missing_fields": result.get("missing_fields", []),
            "expected": "complete" if "complete" in case["expect"] else {"missing": case["expect"]["missing"]},
            "as_expected": lmc.judge(result, case),
            "seconds": round(time.perf_counter() - start, 2),
        })
    return {"cases": cases, "as_expected": sum(c["as_expected"] for c in cases), "total": len(cases)}


def model_unreachable() -> dict:
    """Point the adapter at a closed loopback port: the driver must get the six-field form."""
    import language_model
    import smart_parking_service
    saved = language_model.OLLAMA_CHAT_URL
    language_model.OLLAMA_CHAT_URL = "http://127.0.0.1:9/api/chat"  # discard port: nothing listens
    try:
        start = time.perf_counter()
        result = smart_parking_service.interpret_trip_request(
            "Duffield Hall at 3:30 pm until 6 pm, sedan, O permit, no accessible space")
        seconds = time.perf_counter() - start
    finally:
        language_model.OLLAMA_CHAT_URL = saved
    return {"status": result["status"], "missing_fields": result["missing_fields"],
            "expected": "form_required with all six fields", "seconds": round(seconds, 2),
            "ok": result["status"] == "form_required" and len(result["missing_fields"]) == 6}


def cli_run() -> dict:
    start = time.perf_counter()
    out = subprocess.run([PY, "app.py"], cwd=ROOT, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    steps = ["UC.1.2", "UC.1.14", "UC.1.17", "UC.1.21"]
    seen = {s: s in out.stdout for s in steps}
    return {"command": "python app.py", "exit_code": out.returncode, "sequence_steps_reached": seen,
            "seconds": round(time.perf_counter() - start, 1),
            "ok": out.returncode == 0 and all(seen.values())}


def http_runs(scenario: int, runs: int, out: Path) -> dict:
    folder = out / f"s{scenario}-http"
    start = time.perf_counter()
    proc = subprocess.run([PY, "scripts/measure_uc1.py", "--scenario", str(scenario), "--runs", str(runs),
                           "--http", "--out", str(folder)], cwd=ROOT, capture_output=True, text=True)
    return {"command": f"python scripts/measure_uc1.py --scenario {scenario} --runs {runs} --http",
            "folder": str(folder.relative_to(ROOT)), "exit_code": proc.returncode,
            "seconds": round(time.perf_counter() - start, 1), "ok": proc.returncode == 0}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = (args.out or ROOT / "docs" / "integration" / "evidence"
           / datetime.now().strftime("%Y-%m-%d")).resolve()
    out.mkdir(parents=True, exist_ok=True)

    record = {"environment": environment(), "steps": []}
    for step in range(7):
        print(f"Step {step}: {STEP_NAMES[step]}", flush=True)
        entry = {"step": step, "name": STEP_NAMES[step], "tests": run_tests(STEP_TESTS[step])}
        if step == 1:
            entry["live_model"] = live_model_cases()
            entry["model_unreachable"] = model_unreachable()
        if step == 4:
            entry["cli"] = cli_run()
        if step == 5:
            entry["http"] = [http_runs(1, args.runs, out), http_runs(2, args.runs, out)]
        record["steps"].append(entry)
        print(f"  tests: {entry['tests']['summary']}", flush=True)

    (out / "k3-results.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}/k3-results.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
