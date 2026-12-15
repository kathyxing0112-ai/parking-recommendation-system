# Handover Package

Lab Manual §14.5. This page is for someone outside Team 26 who has to install,
run, understand and maintain the Cornell Smart Parking Availability and
Recommendation System. It links to the detailed pages rather than repeating
them.

The product is a **local pilot on simulated data**. It gives advice only: it
does not reserve spaces, control any gate or sign, or use real Cornell data.

## 1. Install

Follow [README → Setting Up From a Clean Checkout](../README.md#setting-up-from-a-clean-checkout).

Before you start:

- **Python 3.13.** If `python3.13` is not found, install it from
  [python.org](https://www.python.org/downloads/) or with
  `brew install python@3.13`. Other Python versions are not tested.
- **macOS only: OpenMP.** Run `brew install libomp` (requires
  [Homebrew](https://brew.sh)). LightGBM needs it; without it the forecast
  model cannot load and about 40 tests fail with
  `Library not loaded: @rpath/libomp.dylib`.

In short:

```bash
git clone https://github.com/kathyxing0112-ai/parking-recommendation-system.git
cd parking-recommendation-system
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests/ -q
```

The tests should end with **1 failed** and everything else passing. The
failure is the placeholder for work that needs a real pilot (SR-01). It is
expected
([README → Running the Acceptance Tests](../README.md#running-the-acceptance-tests)).

Optional: install [Ollama](https://ollama.com), run `ollama pull qwen3:4b`,
and leave it running. Without it, the product still works through the
six-field form.

No install? Use GitHub Codespaces ([README → GitHub Codespaces](../README.md#github-codespaces)).
It installs `requirements.txt` on its own, so skip the venv and pip commands above.
Ollama is not available there, so it runs in form-only mode.

| Item | Version the team ran |
|---|---|
| Python | 3.13 (CI: `.github/workflows/tests.yml`) |
| Python packages | pinned in `requirements.txt` |
| Ollama | 0.40.13 |
| Language model | `qwen3:4b`, Ollama ID `359d7dd4bcda`, Q4_K_M |
| Forecast model | LightGBM 4.7.0 files in `estimate_arrival_time_availability/model/` (ALT-F2, ADR-0004) |

## 2. Operate

```bash
python web_app.py        # then open http://127.0.0.1:8000
```

**Running after 2026-12-06?** The pilot's simulated data cover fall 2026 weeks 1–15 only. After that date the page still works, but its forecasts come from the historical baseline instead of the trained model. This is expected. The verification results in `docs/verification/ch14/` do not depend on the run date and reproduce on any day.

- **Home page:** simulated live status of the three pilot lots, refreshed
  every 30 seconds.
- **Plan Your Trip:** the primary use case UC.1 Find Suitable Parking. Enter
  the trip in the form, or type a sentence on the "Ask the assistant" tab if
  Ollama is running. Confirm the six fields, then read the primary and backup
  options and their reasons.
- **Terminal version:** `python app.py` runs UC.1 once and prints each
  step, including the pre-arrival status recheck (UC.1.18–UC.1.21), which
  the web page does not offer.

A step-by-step walk-through with what you should see at each step is in
[`docs/demo-script.md`](demo-script.md). It covers both paths (with and
without the model).

Switches for testing (restart the app after setting one):

| Setting | Effect |
|---|---|
| `PARKING_FORECAST=baseline` | Every forecast comes from the historical baseline and is labeled "For reference only" |
| `PARKING_FORECAST=none` | No forecast; options are ranked by walking time |

## 3. Data the product depends on

All data are simulated or drafted by the team. None comes from a live Cornell
system. The owner and permission record for each source is in
[`docs/data-sources.md`](data-sources.md).

| Data | File | Where it comes from | Refresh assumption | What breaks when it changes or goes out of date |
|---|---|---|---|---|
| Live occupancy feed | `parking_availability_data_sources/__init__.py` | Seeded simulator (seed 5151), report every 30 s | Generated on demand; nothing to refresh | Changing the simulator or seed changes every count and invalidates the recorded test numbers and the holdout record. Regenerate the 15-minute series and retrain. |
| Lot inventory (capacity, zones) | same module | Team assumptions (lot names are public; capacities are not) | Change only when the pilot lots change | Capacity is used in interval checks and ranking. A change needs the occupancy series rebuilt and the forecast retrained. |
| 15-minute occupancy history | `data/simulated/occupancy_15min.csv` | Built from the simulator by `scripts/build_modeling_table.py` | Rebuild whenever the simulator, calendar or events change | Forecast lags and training read it. It covers 2026-08-24 to 2026-12-06 only. **From 2026-12-07 on, the LightGBM part has no look-back inputs, so every live forecast falls back to the historical baseline** (`"method": "historical_baseline"`). The option card does not say so. This is outside the pilot period (fall 2026 weeks 1–15). To use the selected model for a later period, extend the series and retrain. |
| Parking rules | `cornell_transportation_and_parking_services/parking_rules.json` | Team draft from public Cornell pages, confirmed 2026-11-03. **Not Cornell policy.** | Whenever a permit, zone, hour or closure changes | Wrong rules mean wrong eligibility (SR-10). The file is read on every request, so edits take effect at once. `tests/test_rule_table.py` checks the shape, not whether a rule is right. |
| Walking times | `contextual_information_sources/walking_times.csv` | Read by hand from Google Maps, 2026-11-03 | When a destination or lot is added | A destination not in the file cannot be chosen. A wrong time changes the ranking and the fallback order. |
| Academic calendar | `contextual_information_sources/academic_calendar_fall2026.csv` | Cornell Registrar, fall 2026 | **Before every semester** | Only fall 2026 dates are listed. Any later weekday is treated as a class day, so break days are forecast as busy days without any error message. |
| Campus events | `contextual_information_sources/campus_events_fall2026.csv` | Team-made draft, "not a real schedule" | Before every semester | Missing events are not flagged. Event-day forecasts were already far off in the holdout (MAE about 59 spaces). |
| Simulated weather | `contextual_information_sources/__init__.py` | Seeded code | None | The same forecast is used at every lead time, which is optimistic for long leads. |
| Forecast model files | `estimate_arrival_time_availability/model/` | `scripts/train_forecast.py`, weeks 1–10 | Retrain when the history, calendar or simulator changes | The holdout (weeks 13–15) has been used once and must not be reused for model selection. A retrained model needs a new, separate evaluation. |

## 4. Known limits

### When not to trust the language model

The model (Qwen3 4B) only turns a sentence into the six trip fields. It does
not rank, forecast or decide eligibility. Its output should not be trusted
when:

- **The reply is well-formed but wrong.** The model can return valid JSON
  with the wrong destination, time, permit or accessibility need (risk R-01 /
  AI-1). **What the system does:** the adapter accepts only supported values
  and arrival times inside the allowed window, and treats anything else as
  missing. Then the driver must confirm all six fields before any search.
  A wrong value the driver does not notice still goes through. Confirmation
  lowers this risk but does not remove it.
- **The model is slow, offline or not installed** (AI-2). **What the system
  does:** after the timeout it shows the six-field form. Recommendations still
  work.
- **The message is outside the pilot:** another campus, a destination that is
  not listed, or a permit type the pilot does not know. **What the system
  does:** the value counts as missing and the driver must choose from the
  form lists.

Evidence: `tests/test_model_adapter.py`, `docs/model-adapter.md`,
`docs/integration/interface-verification.md` (INT-2).

### Other limits

- **Forecasts on break days, event days and long leads.** On the registered
  holdout, coverage was 0.18 on Thanksgiving break days, and event-window MAE
  was about 59 spaces. Coverage of the 80% interval fell to 0.69–0.70 for
  leads of 6–72 h. The primary SR-14 checks passed; these secondary results
  are recorded as non-conformances in
  [`docs/verification/ch14/README.md`](verification/ch14/README.md).
- **Pilot period: fall 2026 instruction weeks 1–15.** The simulated data
  end on 2026-12-06. A live forecast made after that date comes from the
  historical baseline, not from LightGBM, by design (see the data table
  above). ALT-F2's measured performance is the registered holdout result.
  Winter and summer breaks and later terms are outside the pilot.
- **Stale data.** An observation older than 120 s is labeled out of date
  and gets no forecast. If any eligible lot lacks a supported forecast, all
  lots are ranked by walking time, and the page says so.
- **The status recheck is terminal-only.** The web page has no pre-arrival
  recheck. The terminal recheck returns the newest observations for the
  selected lot without a freshness label.
- **Tested on Python 3.13 only.** CI runs Python 3.13. Python 3.14 and
  older versions were not tested.
- **Simulated data only.** No result here shows real-world accuracy.
- **No hosting.** It runs on one machine. X.C.5 Cloud and Network
  Infrastructure was not built (DEC.1 open, ADR-0005).

## 5. Support, maintenance and disposal

**Maintainer:** Katherine Xing, the repository owner. A later project team can
take over with this package. The team report, section "Operation, Maintenance and
Disposal", has the longer version.

**Routine maintenance**

| What | When | What to do |
|---|---|---|
| Parking rules | A rule or closure changes | Update `parking_rules.json`, then run the eligibility tests (`tests/test_rule_table.py`, `tests/test_eligibility_filter_independent.py`) |
| Academic calendar and events | Before each semester | Update the CSV files in `contextual_information_sources/` |
| Simulated data and forecast model | The simulator, lots, calendar or events change | Rebuild the 15-minute series, retrain with `scripts/train_forecast.py`, and evaluate on new data, not on the used holdout |
| Ollama and Qwen3 | A version changes | Record it in `docs/environment.md`, then check the natural-language input and the form fallback |
| Python packages | Before a release | Review `requirements.txt` and run the full test suite |

**First three likely failures**

| Failure | What the system does | What the maintainer does |
|---|---|---|
| The language model misreads a trip | Accepts only supported values, and the driver confirms all six fields before any search | Reproduce it with a made-up request, check the adapter and the prompt, add a regression test |
| Ollama is off or slow | Shows the six-field form; recommendations still work | Check the service, the installed model and the version, then test both inputs again |
| The parking feed stops | Marks data older than 120 s as out of date, gives no forecast and ranks by walking time | Restore the feed, then confirm that the update time is current |

Points a maintainer needs on day one:

- **No trip records are stored** (team decision 2026-11-03). Driver messages
  stay in memory for one request and are not logged
  ([`docs/trip-record-data.md`](trip-record-data.md)). The SQLite database is
  in memory and disappears when the app stops.
- **Before every merge**, run `python -m pytest tests/`. `tests.yml` in CI must
  stay green. `requirement-status.yml` stays red until the SR-01 placeholder
  requirement is met.

**Retirement and disposal**

| Item | What to do |
|---|---|
| Application and SQLite database | Stop `web_app.py`. The database is in memory, so no file is left |
| Trip records and cached model outputs | None are stored. Delete any saved terminal output or screenshots that show a trip, and check the Ollama logs |
| Language model | Stop Ollama, and run `ollama rm qwen3:4b` if nothing else uses it |
| Forecast model files and simulated data | Keep them in the repository at the final tag; delete other local copies |
| Repository and Innoslate model | Keep the final tag and the final model export, because they hold the verification evidence |

## 6. Where to find the rest

| Need | Page |
|---|---|
| Requirements and acceptance criteria | [`SPEC.md`](../SPEC.md) |
| Architecture and what runs where | [`docs/deployment.md`](deployment.md) |
| Decisions and divergence from the model | [`docs/adr/`](adr/), especially ADR-0005 |
| Risks | [`docs/risks.md`](risks.md) |
| Interface checks and integration defects | [`docs/integration/`](integration/) |
| Chapter 14 verification results | [`docs/verification/ch14/README.md`](verification/ch14/README.md) |
| How AI tools were used | [`docs/prompt-log.md`](prompt-log.md) |
