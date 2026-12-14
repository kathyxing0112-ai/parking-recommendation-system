# Chapter 13 Inventory: Build Increments and Interfaces

K1, 2026-12-05. Interface IDs INT-1 to INT-8 are fixed; all Chapter 13 tables
use them.

This file takes stock of what Chapters 1–12 produced (Lab Manual §13.1,
Table 13-1) and fixes the list of interfaces that Chapter 13 integration
verifies. It reports what is in the repository at `main` `4be1cda`. Where a
chapter's record is thin or out of date, the table says so; nothing here was
reconstructed.

Test counts are from `python -m pytest tests/ -q` on 2026-12-05 on the
author's machine: 323 passed, 5 failed as expected (SR-01, SR-06 and the user
studies of SR-09, SR-11 and SR-15; see `README.md`). This is not a
clean-machine result.

> **Note, 2026-12-14:** this is a snapshot of `4be1cda`. Both "Thin" rows
> (Chapters 2 and 6) have since been closed with dated notes in
> `docs/walking-skeleton.md` and `docs/route-table.md`, and only SR-01 still
> fails.

## 1. Build increments by chapter

Status: **Present** = the increment exists and is tested; **Thin** = it exists
but its record is incomplete or out of date; **Missing** = not in the
repository.

| Ch | Build increment (Table 13-1) | Files in the repository | Tests / evidence | Prompt log (`docs/prompt-log.md` line) | Status |
|---|---|---|---|---|---|
| 1 | Repository and system context | `README.md`, `docs/context.md`, `docs/environment.md`, `docs/adr/0001-initial-toolchain.md`; one package per external system: `parking_availability_data_sources/` (X.C.2), `contextual_information_sources/` (X.C.3), `cornell_transportation_and_parking_services/` (X.C.4), `cloud_and_network_infrastructure/` (X.C.5) | Commit `504855d` | 3, 12 | Present |
| 2 | Walking skeleton | `app.py`, `cornell_driver_interface/`, `smart_parking_service/`, `docs/walking-skeleton.md`; stubs in `contracts/generated/*_stub.py` (since Ch 7) | Commits `47a1a1c`, `a38e516` | 20, 51 | Thin: `docs/walking-skeleton.md` still says UC.1.12 has no forecast and A4 has no body; both were implemented later (A2 on 2026-11-22, A4 on 2026-11-24) |
| 3 | Specification and acceptance criteria | `SPEC.md` (needs, verification methods, Data Contract, Model Response Contract) | `tests/test_spec_acceptance.py`, 19 tests: 14 pass, 5 red on purpose | 29 | Present |
| 4 | Module decomposition from the IDEF0 | One package per A1–A6; A1.1–A1.4 as modules in `prepare_eligible_parking_information/`; `docs/traceability.md` | `tests/test_interface_contract.py` checks signatures | 61 | Present |
| 5 | Requirement-driven tests and first implementations | Module bodies A1–A6; `.github/workflows/tests.yml` (must stay green) and `requirement-status.yml` (full suite) | `tests/test_functional_requirements.py`, 1.4.1–1.4.6 all pass | 70–112 | Present |
| 6 | Endpoint-to-use-case audit | `docs/route-table.md` | `prompts/2026-10-24-entry-point-enumeration.md` | 121, 130 | Thin: the table still lists A5/A6 as "Planned — Chapter 8" and UC.1.10–UC.1.13 as one placeholder; the 2026-11-03 decision that no trip record is stored (so A5/A6 have no caller) is not reflected |
| 7 | Internal interface contract | `contracts/api-v1.yaml` (internal flows I-01–I-12, boundary items E-01–E-12), `contracts/generate_stubs.py`, `contracts/generated/`, `docs/adr/0003-internal-interface-contract.md`, `docs/verification/ch7-actual-results.md` | `tests/test_interface_contract.py` | 140 | Present. The contract covers the in-process A1–A6 calls only; the REST API, the Ollama call and the X.C.2–X.C.4 sources are specified elsewhere (see Section 2) |
| 8 | Data and model adapters | `parking_data_access/` + `schema.sql` (C.1.2), `language_model/` (C.1.1 adapter), `docs/model-adapter.md`, `docs/deployment.md`, `docs/data-sources.md`, `scripts/live_model_check.py` | `tests/test_data_access.py`, `tests/test_model_adapter.py` (fake transport; CI never calls the real model) | 165 | Present. Data are simulated by team decision |
| 9 | Component implementation from specification | `prepare_eligible_parking_information/determine_eligible_parking_areas.py` (C.1.4), `docs/deviation-log.md`, `prompts/2026-10-31-c14-eligibility-filter.md`, `prompts/2026-11-01-c14-independent-tests.md` | `tests/test_eligibility_filter.py`, `tests/test_eligibility_filter_independent.py` | 261–470 | Present |
| 10 | Instrumentation and measured behavior | `stage_timing/`, `scripts/measure_uc1.py`, `docs/measured-behavior.md`, `docs/measurements/2026-11-15/` | `tests/test_stage_timing.py`, `tests/test_measure_uc1.py` | 636 | Present |
| 11 | Implementing the selected alternative | `estimate_arrival_time_availability/` + `model/` (ALT-F2), `docs/adr/0004-forecast-architecture-alt-f2.md`, `scripts/spike_forecast.py`, `backtest_forecast.py`, `train_forecast.py`, `evaluate_sr14_holdout.py`, `docs/measurements/ch11/` | `tests/test_a2_forecast.py`, `tests/test_arrival_window.py` | 665 | Present |
| 12 | Guardrail for the top risk | `docs/risks.md`; `smart_parking_service.guard_forecasts` (R-04) | `tests/test_r04_forecast_guard.py` | 665 (shared entry with Ch 11) | Present. Ch 11 and Ch 12 share one prompt-log entry |

Work after Chapter 12 that the table does not name: A4 body (2026-11-24,
line 695), acceptance tests replacing the Ch 3 placeholders (2026-11-26,
line 714), verification methods and SR-06 handoff (2026-11-29, line 739), the
browser product `web_app.py` + `web/index.html` (2026-11-06, line 566).

## 2. Interfaces to verify in Chapter 13

Order follows the UC.1 thread. ★ marks the interface the integration proposal
treats as highest risk (open point 1).

| ID | Interface | Code boundary | Contract flow IDs | Contract | I² / Innoslate location | UC.1 Seq | Existing tests |
|---|---|---|---|---|---|---|---|
| INT-1 | Front end ↔ REST API | `web/index.html` ↔ `web_app.py`: `POST /api/interpret`, `POST /api/confirm`, `GET /api/options`, `GET /api/live` | E-01 (request in); results returned as A0 boundary outputs | Not in `api-v1.yaml`. Payloads follow E-01 (`api-v1.yaml`) and SPEC Data Contract §5 | Conduit *Driver Interaction* (X.C.1 ↔ C.0). `/api/live` is the supplementary page E7 and has no model entity | #1–#10 in the browser; #11–#16 only through `app.py` | `tests/test_spec_acceptance.py`, `tests/test_measure_uc1.py` |
| INT-2 ★ | C.1.1 model adapter ↔ Ollama / Qwen3 4B | `language_model.interpret_trip_request` → `http://127.0.0.1:11434/api/chat` | none | SPEC Model Response Contract; `docs/model-adapter.md` | I/O 308673 *Model inference request* (s1.2 → s1.3) and 308674 *Model inference response* (s1.3 → s1.4); asset C.1.1.1. No conduit between C.1.1 and C.1.1.1 in the I² view | #2 | `tests/test_model_adapter.py` (fake transport), `scripts/live_model_check.py` (manual) |
| INT-3 | C.1.2 data access ↔ X.C.2 simulated feed + SQLite | `parking_data_access.ParkingDataStore` ↔ `parking_availability_data_sources`; `schema.sql` | E-03, E-07 | `api-v1.yaml` E-03 `SensorEvent`, E-07 `UpdatedParkingAvailability`; SPEC Data Contract §1, §3 | Conduits *Parking Availability Data Interface* and *2a. Parking Availability Data* (C.0 ↔ X.C.2) | #4, #7, #14, #15 | `tests/test_data_access.py` |
| INT-4 | Service ↔ X.C.3 / X.C.4 tables | `smart_parking_service` ↔ `contextual_information_sources/walking_times.csv`, `cornell_transportation_and_parking_services/parking_rules.json` | E-04, E-12 | `api-v1.yaml` E-04, E-12; SPEC Data Contract §4 | Conduits *Context Data Interface*, *2b* (X.C.3) and *Parking Policy Interface*, *2c* (X.C.4) | #5, #6, #8, #9 | `tests/test_rule_table.py` (rule-table shape); walking times only indirectly, through `tests/test_functional_requirements.py` and `tests/test_spec_acceptance.py` |
| INT-5 | A1 → A2 | `prepare_eligible_parking_information` → `estimate_arrival_time_availability` | I-01–I-05 | `api-v1.yaml` `/internal/prepare-eligible-parking-information` → `/internal/estimate-arrival-time-availability`; flows I-01–I-05 | Conduit *Parking Information Subsystem / Availability Forecasting Subsystem* (C.1 ↔ C.2) | internal (UC.1.10–UC.1.12) | `tests/test_interface_contract.py`, `tests/test_a2_forecast.py` |
| INT-6 | A2 → forecast guard → A3, A4 | `estimate_arrival_time_availability` → `smart_parking_service.guard_forecasts` → `rank_parking_options` and `present_parking_recommendations_and_status` | I-06, I-07 | `api-v1.yaml` flows I-06, I-07 into `/internal/rank-parking-options` and `/internal/present-parking-recommendations-and-status`. The guard has no contract entry and no model entity; it appears only as the timing stage `C.0.forecast_guard` | Conduits *Availability Forecasting Subsystem / Recommendation Ranking Subsystem* (C.2 ↔ C.3) and *Availability Forecasting Subsystem / Driver Presentation Subsystem* (C.2 ↔ C.4) | internal (UC.1.12–UC.1.13) | `tests/test_r04_forecast_guard.py` |
| INT-7 | A3 → A4 → driver interface | `rank_parking_options` → `present_parking_recommendations_and_status` → `cornell_driver_interface` | I-08 | `api-v1.yaml` flow I-08, `/internal/present-parking-recommendations-and-status` | Conduit *Recommendation Ranking Subsystem / Driver Presentation Subsystem* (C.3 ↔ C.4); *Driver Interaction* | #10, #12, #16 | `tests/test_functional_requirements.py`, `tests/test_spec_acceptance.py` |
| INT-8 | A5 / A6 (SYS.1, SYS.2) | `authorize_protected_data_operations`, `apply_personal_data_retention_rules` | I-09–I-12 | `api-v1.yaml` flows I-09–I-12 | Conduits C.1/C.4/C.6 ↔ C.5 and C.1/C.4 ↔ C.6 | not on UC.1. No product code calls A5 or A6, because no trip record is stored | `tests/test_functional_requirements.py`, `tests/test_interface_contract.py` |

## Notes on the interface list

- **Naming.** Integration interfaces are INT-1 to INT-8 (team decision,
  2026-12-05), so that they are not confused with the contract's internal flows
  I-01 to I-12 and boundary items E-01 to E-12. The "Contract flow IDs" column
  maps each INT to them.
- **Highest-risk interface (★).** INT-2 is tested first although the risk
  register rates R-04 (12, on INT-6) above R-01/AI-1 (9, on INT-2). The
  reasons are in the integration proposal (V2, section 2): the register scores
  are pre-mitigation operating risks; R-04 already has the Chapter 12
  guardrail, including two whole-flow tests; INT-2 is the only
  non-deterministic output and has never been exercised systematically in the
  assembled system. INT-6 is verified in Step 3.
- **INT-8 is not exercised.** No product code calls A5 or A6, because no trip
  record is stored. Only contract-level checks apply; timing and volume do not.
  It is to be marked as a secondary function that is not exercised, in both the
  report and the model.
