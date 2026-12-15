# Cornell Smart Parking Availability and Recommendation System

## Operational Concept

The Operational Concept describes a typical parking-recommendation scenario. A Cornell driver enters the destination, expected arrival and departure times, vehicle category, declared parking eligibility, and whether accessible parking is needed. The system obtains current parking availability, contextual information, and applicable parking policy constraints from external sources.

The system uses these inputs to evaluate eligible parking options, estimate their availability, and rank the most suitable alternatives. It then provides the recommended locations, expected availability, and supporting information to the driver. The driver reviews the results and chooses an option based on the trip needs.

The system provides decision support only. It does not reserve parking spaces or control physical parking operations.

**Team 26, SYSEN 5151, Fall 2026:** Bochao Liang, Xichen Wang and Katherine Xing.

**Product:** a web page that recommends a primary and a backup parking lot for a
planned trip to campus, with the expected free spaces at arrival and the reasons.
It is a local pilot on simulated data for three lots.

New to this project? Start with the [handover package](docs/handover.md): install, operation, data dependencies and known limits on one page.

## Repository Map

Each package is named after the model element it implements. The full
need → requirement → function → module → test trace is in
[`docs/traceability.md`](docs/traceability.md).

| Directory or file | Model element |
|---|---|
| `web_app.py`, `web/`, `app.py`, `cornell_driver_interface/` | Interface to X.C.1 Cornell Driver (web page and terminal) |
| `smart_parking_service/` | C.0, runs the UC.1 steps in order |
| `prepare_eligible_parking_information/` | A1 / C.1 Parking Information Subsystem, with one module each for A1.1–A1.4 |
| `language_model/` | C.1.1 adapter to the local language model (C.1.1.1) |
| `parking_data_access/` | C.1.2 data access component |
| `estimate_arrival_time_availability/` | A2 / C.2 Availability Forecasting Subsystem |
| `rank_parking_options/` | A3 / C.3 Recommendation Ranking Subsystem |
| `present_parking_recommendations_and_status/` | A4 / C.4 Driver Presentation Subsystem |
| `authorize_protected_data_operations/` | A5 / C.5 Access Authorization Subsystem (no caller: no trip records are stored) |
| `apply_personal_data_retention_rules/` | A6 / C.6 Data Retention Subsystem (no caller, same reason) |
| `parking_availability_data_sources/` | X.C.2, simulated |
| `contextual_information_sources/` | X.C.3, files and simulated weather |
| `cornell_transportation_and_parking_services/` | X.C.4, team rule table |
| `cloud_and_network_infrastructure/` | X.C.5, placeholder (not part of the local pilot) |
| `contracts/` | Interface contract for the A1–A6 flows |
| `SPEC.md`, `tests/` | Needs, requirements and their tests |
| `stage_timing/`, `scripts/`, `data/`, `measurements/` | Timing, forecasting and verification support; no model element |
| `docs/`, `prompts/` | Decisions, risks, verification records, [user story map](docs/user-story-map.md) and [AI provenance](docs/prompt-log.md) |

## Setting Up From a Clean Checkout

Needs Python 3.13 and git. If `python3.13` is not found, install Python 3.13
from [python.org](https://www.python.org/downloads/) or with
`brew install python@3.13`; other Python versions are not tested.

**macOS only:** LightGBM needs the OpenMP library. Run `brew install libomp`
(requires [Homebrew](https://brew.sh)) before `pip install`. Without it, the
forecast model cannot load (`Library not loaded: @rpath/libomp.dylib`).

From a terminal:

```bash
git clone https://github.com/kathyxing0112-ai/parking-recommendation-system.git
cd parking-recommendation-system
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate with `.venv\Scripts\activate`. `requirements.txt` pins
the versions the team ran with. All data are simulated and already in the
repository, so nothing else is downloaded.

**Data.** No database setup is needed. At startup the app creates an
in-memory SQLite database from `parking_data_access/schema.sql` and fills it
from the seeded parking simulator (`parking_availability_data_sources/`, seed
5151). The forecast reads `data/simulated/occupancy_15min.csv` and the
trained models in `estimate_arrival_time_availability/model/`. Walking times,
the academic calendar, campus events and the parking rules are CSV and JSON
files in the repository (`docs/data-sources.md`). No real Cornell data is
used.

**Language model (optional).** Trip messages are read by Qwen3 4B served by
[Ollama](https://ollama.com) on the same machine:

| Item | Value |
|---|---|
| Provider | Ollama, local server (team ran version 0.40.13) |
| Model | `qwen3:4b` (Ollama model ID `359d7dd4bcda`), 4.0 B parameters |
| Quantization | Q4_K_M (from `ollama show qwen3:4b`) |
| Endpoint | `http://127.0.0.1:11434/api/chat` (loopback only) |

To use it, install Ollama, then run `ollama pull qwen3:4b` and leave Ollama
running. Without a running model the app falls back to the six-field form,
as `SPEC.md` specifies, so every step below also works without it.
`docs/deployment.md` describes the model settings.

### GitHub Codespaces

The repository includes `.devcontainer/devcontainer.json`. On GitHub, choose
**Code → Codespaces → Create codespace on main**. The codespace starts with
Python 3.13 and installs `requirements.txt` on its own, so skip the venv
steps above and go straight to "Running the Application". Codespaces forwards
port 8000, so open the forwarded address that the Ports tab shows. Ollama is
not installed there, so the app uses the six-field form.

## Running the Application

```bash
python web_app.py
```

Then open `http://127.0.0.1:8000`. The home page shows simulated live status
for the three pilot lots and refreshes every 30 seconds; occupancy changes
every 5 minutes, and each lot has its own page. The Plan Your Trip popup walks
the Cornell Driver through UC.1 Find Suitable Parking: A1 validates the data
and keeps the lots the confirmed rules allow, A2 forecasts free spaces at the
arrival time, A3 ranks the lots, and A4 shows a primary and a backup option
with the reasons. The rules are the team's pilot rules, not Cornell policy.

`python app.py` runs the same use case in the terminal and prints each step
with its UC.1 message identifier (`docs/walking-skeleton.md`).

## Handoff Tasks (SR-06)

SR-06 asks a teammate who did not write these steps to complete five tasks
without help. Record each attempt, its outcome and any gap.

The app from task 1 keeps running in its terminal. Run the commands in tasks 2
and 4 in a **second terminal**: open a new terminal window or tab, go to the
repository folder and activate the virtual environment again
(`source .venv/bin/activate`, or `.venv\Scripts\activate` on Windows).

1. **Start the product from a clean checkout.** Follow "Setting Up From a
   Clean Checkout", then "Running the Application". Done when the home page
   shows the three lots and Plan Your Trip returns two options.
2. **Generate and replay simulated occupancy data.** The simulator is seeded
   (seed 5151), so the same time always gives the same occupancy. Regenerate
   the 15-minute series and check that it matches the committed file:

   ```bash
   python scripts/build_modeling_table.py --out /tmp/occupancy_15min.csv
   cmp /tmp/occupancy_15min.csv data/simulated/occupancy_15min.csv && echo identical
   ```

   This takes about a minute. The running app replays the same simulator live.
3. **Update a pilot-area eligibility rule and confirm its effect.** In
   `cornell_transportation_and_parking_services/parking_rules.json`, set
   `"allowed"` of rule `R-08` (Peterson Lot visitor zone) to `false`. Plan a
   visitor trip to Lincoln Hall: Peterson Lot is no longer an option and is
   listed under "Not shown". The table is read on every request, so no restart
   is needed. Undo the change with
   `git checkout -- cornell_transportation_and_parking_services/parking_rules.json`.
4. **Run the documented test command.** In the second terminal, run
   `python -m pytest tests/ -v`. Done when the run ends with only the expected
   failures; [Running the Acceptance Tests](#running-the-acceptance-tests)
   lists them and says why they fail.
5. **Switch to the historical baseline and exercise the unavailable-data
   fallback.** Stop the app and restart it with an environment variable:
   - `PARKING_FORECAST=baseline python web_app.py`: every forecast comes from
     the historical baseline and is labeled "For reference only".
   - `PARKING_FORECAST=none python web_app.py`: no forecast is available, so the
     options are ranked by walking time and each card shows "No forecast" with
     the current count for reference.

   Restart without the variable to return to the selected model (ALT-F2). On
   Windows PowerShell, set it first with `$env:PARKING_FORECAST="baseline"`.

## Running the Acceptance Tests

If the app is running, run the tests in a second terminal (see "Handoff
Tasks" above for how to open one).

```bash
python -m pytest tests/ -v
```

`tests/test_spec_acceptance.py` contains 19 acceptance tests, one for each
need-to-requirement trace in `SPEC.md`. 18 call the system or inspect
repository records and pass; four of them read the 2026-12-09 records of the
SR-09, SR-11 and SR-15 user studies (`docs/verification/ch14/user-studies/`)
and the SR-06 handoff (`docs/verification/ch14/sr06-handoff/`). One stays red
on purpose: SR-01 needs a real pilot (SPEC.md, "Verification Methods").

`tests/test_functional_requirements.py` contains one test per system
functional requirement (1.4.1–1.4.6); all pass. See
`docs/traceability.md` for the function-to-module-to-test map.

`tests/test_data_access.py` and `tests/test_model_adapter.py` cover the
Chapter 8 data access component and model adapter, including every
schema-violation fallback. They need no running model.
`tests/test_rule_table.py` checks that the parking-rule table has the
SPEC Data Contract section 4 shape. Whether a rule is right is a team review
question, not a test.
`tests/test_eligibility_filter.py` runs the DO-04 scenarios against the C.1.4
Eligibility Filter Module (Lab 9.4; see `docs/deviation-log.md`).

To see what the real model returns, run the manual live check. It needs
Ollama running with `qwen3:4b` pulled, and CI does not run it:

```bash
python scripts/live_model_check.py
```

For each simulated driver message it prints the model's raw reply, the
adapter result, and whether that result is the expected one. Use
`--message "..."` to try a message of your own.

CI has two workflows. `tests.yml` covers implemented behavior and must stay
green. `requirement-status.yml` runs the full suite, so it stays red until the
remaining requirements are met.

`tests/test_interface_contract.py` checks that each A1–A6 module matches the
internal interface contract in `contracts/api-v1.yaml`. After changing the
contract, regenerate the stubs with:

```bash
python contracts/generate_stubs.py
```
