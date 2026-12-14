# Prompt Log

## 2026-09-20 — Katherine Xing — Codex

- Built from: `SYSEN_5151_Innoslate_Lab_Manual_v3_0_23_5_5.pdf`, `Wk03_Business_Mission_Analysis_Behavior.pdf`, and the team Business or Mission Analysis document
- Prompt: Asked the assistant to identify the Chapter 1 repository scaffold requirements, explain the required files, and draft content for `README.md` and `docs/context.md`
- Reviewed by: Katherine Xing
- Accepted: Repository structure
- Rejected or removed: Any unrequested application functionality, API endpoint, sample parking data, or behavior beyond the repository scaffold
- Assistant assumptions: External interface protocols, data formats, authentication methods, and update frequencies have not yet been selected and were therefore documented as not yet specified

## 2026-09-20 — Katherine Xing — Codex

- Built from: Chapter 1 toolchain requirements, the current local development environment, and the project’s anticipated FastAPI and LLM needs
- Prompt: Asked the assistant to compare local and hosted LLM options, evaluate whether Docker was necessary, recommend an initial model runner and model, and draft `docs/adr/0001-initial-toolchain.md`
- Reviewed by: Katherine Xing
- Accepted: Python 3.13, a local Python virtual environment, PyCharm and Visual Studio Code, and evaluation of Ollama with Qwen3 4B as the initial candidate
- Rejected or removed: Immediate Docker configuration, paid hosted API integration, larger local models, and untested Python dependencies
- Assistant assumptions: The LLM will initially explain recommendations rather than perform the core parking ranking logic, and the initial prototype will be developed and demonstrated locally
## 2026-09-20 — Katherine Xing — Claude

- Built from: `docs/walking-skeleton.md` (UC.1 sequence, 10 calls); no requirements exist yet — the code traces to UC.1 and the sequence diagram, not to a requirement ID
- Prompt: Asked the assistant to implement each participant in the UC.1 call list as a stub returning a hard-coded value of the correct shape, and to wire them so one Cornell Driver action traverses every participant and returns
- Reviewed by: Katherine Xing
- Accepted: The six participant stubs, the `smart_parking_service` orchestration layer, the `recommendation_model` stand-in for the local language model, and the `app.py` entry point that runs one driver action end to end. During review the `ranked_options` value was changed from a pass-through of the availability list to a hard-coded value carrying a `rank` field, so the returned shape matches the message name in call 10 of the sequence diagram ("return ranked parking recommendations"); no ranking is computed
- Rejected or removed: An earlier assistant-generated version that added FastAPI, uvicorn, and pydantic as dependencies; pydantic field validation on the trip request; a real availability/vehicle-type/eligibility filtering chain; a ranking algorithm sorting on walking time and available spaces; and HTTP error handling returning 422. None of these is specified yet, all three dependencies are absent from `docs/environment.md`, and the data contract they assumed belongs to `SPEC.md` in Chapter 3. They were removed rather than kept so they do not surface as orphans in the Chapter 6 audit
- Assistant assumptions: Assumed the `Recommendation Model` participant belongs in the UC.1 call list because ADR-0001 commits to a local model for explaining recommendations. Because that decision runs the model locally, it is treated as a component internal to the system-of-interest rather than an external system, so it does not appear on the system context diagram, the Universe hierarchy, or the use case diagram, and needs no lifeline of its own in the sequence diagram, which shows interactions between actors rather than actions internal to one. During review the Chapter 1 package `cornell_driver/` was renamed to `cornell_driver_interface/`: X.C.1 is a person, so what the repository holds is the system's interface to that actor, following the naming pattern Chapter 1 uses for boundary elements. The call list was expanded from ten calls to twelve so that the human actor and that interface are separate participants. Assumed `Cloud and Network Infrastructure` (X.C.5) is an enabling system outside this call sequence and therefore needs no stub

## 2026-10-04 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: Draft `SPEC.md` (Needs and Acceptance Criteria for SN-01–SN-08 and SR-01–SR-15, Data Contract, and Model Response Contract); the team's Stakeholder Needs Analysis and Requirements Definition report (Table 3.1 and Table 4.1); Lab Manual §3.5; `docs/adr/0001-initial-toolchain.md`; `docs/walking-skeleton.md`; and the team-written red acceptance suite `tests/test_spec_acceptance.py` with `.github/workflows/tests.yml`
- Prompt: Asked the assistant to check `SPEC.md` against the report, identify conflicts between the Data Contract and the Model Response Contract, identify acceptance criteria that could not be evaluated objectively or were ambiguous about units or conditions, and check whether the failing tests and CI configuration met the Chapter 3 build steps. The assistant was asked to flag issues, not to write needs or criteria
- Reviewed by: Katherine Xing. All needs, requirements, acceptance criteria, and decisions remain the team's own. For some sentences, the assistant suggested English wording after the team had made the decision; the team edited that wording before adding it to `SPEC.md`. These sentences cover user editing before confirmation, the arrival-time window, the forecast-horizon rounding rule, the walking-time-only ranking fallback, the normalization TBD, and the `access_needs` missing-field rule
- Accepted: The team revised `SPEC.md` in response to these findings:
  (1) `declared_eligibility` cannot be unknown; a request with an unknown value is blocked until it is corrected. The SR-10 and Common rules statements now refer to "an option whose eligibility is not resolved by a confirmed rule."
  (2) The user-confirmed values, including any edits the user makes before confirming, enter the pipeline, and edited values are validated again. The fallback condition "content inconsistent with the user's confirmed input" was removed.
  (3) The language model only interprets chatbot input. This change is recorded in ADR-0002, and ADR-0001 is marked partially superseded.
  (4) "LightGBM" in the fallback was replaced with "the forecasting model."
  (5) "Raw assistant messages" was replaced with "raw chatbot messages," so that the product's chatbot is not confused with the development assistant.
  (6) The SR-04 inspection scope now lists the database, cache, logs, and backups, matching the report and the retention section.
  (7) `arrival_time` must be no earlier than the request time and no more than 60 minutes after it, and SR-14 uses the nearest 15-minute forecast horizon. The examples were updated to match, and the same window was added to the SR-12 validation criteria in the report.
  (8) When any eligible area lacks a supported forecast, SR-13 ranks all eligible areas by walking time alone, and the explanation states that forecasts are unavailable.
  (9) SR-11 now specifies exactly 10 participants and a median task completion time of no more than 60 seconds.
  (10) The sensor timestamp tolerance is 5 seconds ahead of the application clock.
  (11) The SR-05 MOE target is zero requirement-changing pull requests merged while a blocking ambiguity remains unresolved, and the SR-07 MOE target is zero.
  (12) The sentence referring to an unavailable screenshot was removed.
  The assistant also made two documentation edits directly, and Katherine Xing reviewed and accepted both: it removed a leftover comment from `requirements.txt`, and it added the Qwen3 4B role and the LightGBM forecasting candidate to `docs/environment.md`
- Rejected or removed: The suggestion to make `access_needs` default to `false` was rejected, because the team chose not to assume that a driver does not need accessible parking. The field remains required, and the model lists it as missing rather than assuming a value
- Deferred: (1) The method for normalizing walking time, availability, and uncertainty in SR-13 is recorded as TBD, to be agreed by the team before evaluation. (2) The walking-time data source is not yet in the Data Contract, because the team has not decided whether a map service is needed to obtain walking time or distance. (3) The accepted values for `vehicle_category` and `declared_eligibility` will be listed after the team collects them. (4) Walking-skeleton calls 9–10 ("request recommendation explanation") will be updated in the Innoslate model and in `docs/walking-skeleton.md` when the language model is implemented
- Assistant assumptions: None. This was a critique, not a generation, apart from the two documentation edits listed under Accepted
## 2026-10-07 — Katherine Xing — Claude (Opus 5.5)

- Built from: The updated UC.1 sequence diagram in Innoslate (messages UC.1.1–UC.1.21); `SPEC.md` (six-field trip request, Model Response Contract, SR-13, SR-14); `docs/adr/0002-model-responsibilities-and-forecast-candidate.md`; and the team's report (Table 3.1)
- Prompt: Asked the assistant to align the walking skeleton with the updated UC.1 sequence diagram and the six-field trip contract, keep every participant a stub, and synchronize `SPEC.md` SR-13 and SR-14 with the report
- Reviewed by: Katherine Xing
- Accepted: `app.py` now plays the Cornell Driver through UC.1.1–UC.1.21 and labels each printed step with its message identifier. `recommendation_model/` was renamed `language_model/` and now only interprets the driver's message (UC.1.2), per ADR-0002; explanations are derived in `smart_parking_service` from the factors it used (SR-15). The X.C.4 stub was renamed `get_parking_rules_and_closures()` to match UC.1.8, and X.C.2 gained `get_updated_parking_availability()` for UC.1.19/UC.1.20. Stubs now return two lots so a primary and a backup option exist. `docs/walking-skeleton.md` was rewritten as a message-to-code table replacing the Lab 2 call list; `README.md` and `docs/context.md` were updated for the six-field contract. `SPEC.md` now states the SR-13 scoring and tie-break rules and SR-14 interpolation from the report, and cites the SYSEN 5151 Team 26 report
- Rejected or removed: No real validation, filtering, forecasting, or scoring was added; UC.1.10–UC.1.13 remain one placeholder, so no unspecified behavior surfaces as an orphan in the Chapter 6 audit
- Deferred: Deferred item (4) from 2026-10-04 is closed by this entry. The skeleton issues each external request and receives its response before the next, whereas the diagram shows three requests before three responses
- Assistant assumptions: UC.1.15 and the trip-completion Actions after UC.1.21 have no message in the sequence diagram and are left out of the skeleton

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: A0 Provide Parking Decision Support and its first-level functions A1–A6 (IDEF0, Innoslate model v3); the ICOM allocation in Table 4 of the team's Chapter 4–5 report section; Lab Manual §4.4
- Prompt: Asked the assistant to create one module per first-level function, named with the function's verb phrase, with a signature written from the function's ICOMs only (inputs as parameters, controls as keyword-only parameters, outputs as return values, mechanisms as injected dependencies), a docstring stating the function identifier, unimplemented bodies, and `docs/traceability.md` mapping each function to its module
- Reviewed by: Katherine Xing — checked the input, control, and output counts of each signature against Table 4 and accepted all six signatures and `docs/traceability.md`. Accepted two decisions the assistant proposed: (1) A1.1–A1.4 are implemented inside `prepare_eligible_parking_information/` rather than as separate modules, because the build step asks for one module per top-level function; (2) `smart_parking_service/`, `cornell_driver_interface/`, `language_model/`, and the external-participant stubs are not functions on the IDEF0, so they are unchanged and have no traceability row
- Rejected or removed: None
- Deferred: Two modeling findings from the signatures. (1) Every function's mechanism is C.0, so no signature has an injected dependency, although A1.1 will use the local language model and A2 the forecasting model; this will be revisited in the physical architecture. (2) A1 and A4 receive inputs that arrive at different times (for example, the trip request and the status recheck request), so the Chapter 5 bodies must handle inputs that are not yet present
- Assistant assumptions: Parameter types (`dict`, `list[dict]`, `str | dict`) are not specified by the model; they were chosen to match the shapes in `SPEC.md` and the walking skeleton and will be confirmed by the internal interface contract in Chapter 7

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: System functional requirements 1.4.1–1.4.6 (children of 1.4 Provide Parking Decision Support, Innoslate model v3) and the first-level functions A1–A6 they correspond to; the stakeholder requirements each function traces to in Table 2 of the team's Chapter 4–5 report section, with their acceptance criteria in `SPEC.md`; the Chapter 4 signatures; Lab Manual §5.3
- Prompt: Asked the assistant to write one test per functional requirement, named with the requirement identifier and derived from the requirement text rather than from any code, to extend `docs/traceability.md` with requirement and test columns, and to leave every module body unimplemented. Implementations will be generated in a separate session
- Reviewed by: Katherine Xing — accepted all six tests in `tests/test_functional_requirements.py` and the extended `docs/traceability.md`. All six fail with `NotImplementedError`, so the build is red for the right reason. At Katherine Xing's instruction, the assistant also rewrote the SR-03 acceptance criterion in `SPEC.md` (see Accepted)
- Accepted: The tests check the following, taken from the traced stakeholder requirements: 1.4.1, that the confirmed six fields are preserved (SR-12), closed areas are excluded (SR-10), and an observation older than 120 seconds is marked stale (SR-09); 1.4.2, that no forecast is produced from stale data and that a supported estimate lies within its interval and the area capacity (SR-14); 1.4.3, the SR-13 score order and the walking-time fallback; 1.4.4, the stale label with the last-observed time, an explanation for every option, and no implied reservation or guarantee (SR-09, SR-15, SR-13); 1.4.5, that only operations in the role-permission matrix are permitted and unknown roles are denied (SR-03); 1.4.6, that records older than 24 hours are deleted only when authorized (SR-04). The assistant raised four findings, and the team resolved them as follows. (1) Requirements 1.4.1–1.4.6 state only the function name and have no verification criteria; the team assigned a member to add verification criteria in Innoslate and the report. (2) The IDEF0 has no current-time input; the team added to the A1.3 and A6 descriptions in Innoslate that data freshness is computed from the request submission time and record expiry from the C.0 system clock. (3) A3 needs area capacity for the SR-13 score, but its inputs carry none; the team added to the description of Arrival-Time Availability Estimates in Innoslate, and to the report, that each estimate carries its area capacity. (4) The record shapes inside inputs and controls were chosen by the assistant from the `SPEC.md` Data Contract; the team accepted them, to be confirmed in the Chapter 7 interface contract. The assistant also identified that `SPEC.md` SR-03 (driver and maintainer) and the report's A5 design (driver and Retention Service) described different role matrices. The team merged them into a three-role matrix (driver, maintainer, Retention Service), updated the report and the Approved Role-Permission Matrix entity in Innoslate, and updated the 1.4.5 test to match
- Rejected or removed: None
- Deferred: Verification criteria for 1.4.1–1.4.6 are in progress by a teammate. Maintainer configuration requests have no source function in the current IDEF0, because maintenance is outside UC.1; this is recorded in the report's Open Decisions
- Assistant assumptions: The record shapes and field names in the test inputs (for example `data_quality_and_freshness_status` values "current" and "stale", and `forecast_validity_status` values "supported" and "unsupported") were not specified by the model; the team accepted them as described in finding (4)

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: A5 Authorize Protected Data Operations; requirement 1.4.5; SR-03 (`SPEC.md`, three-role matrix); the failing test `test_FR_1_4_5_authorizes_protected_data_operations`
- Prompt: see `prompts/2026-10-18-module-bodies.md` (A5), run in a new session separate from the one that wrote the tests
- Reviewed by: Katherine Xing, who also ran the generation; no other team member reviewed this module. Accepted as generated: the body looks up the operations permitted for the request's role and denies any role not in the matrix. The test passed on the first run, and no test file was modified
- Rejected or removed: None
- Assistant assumptions: None

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: A6 Apply Personal Data Retention Rules; requirement 1.4.6; SR-04 (`SPEC.md`); the A6 model description (expiry judged against the C.0 system clock); the failing test `test_FR_1_4_6_applies_personal_data_retention_rules`
- Prompt: see `prompts/2026-10-18-module-bodies.md` (A6), run in a new session separate from the one that wrote the tests
- Reviewed by: Katherine Xing, who also ran the generation; no other team member reviewed this module. Accepted as generated: records whose submission time plus the scheduled retention period has passed are identified as expired and deleted only when the authorization decision permits it. The test passed on the first run, and no test file was modified
- Rejected or removed: None
- Assistant assumptions: The delete request sent to A5 uses the role `retention_service` and the operation `delete_expired_trip_record`, matching the three-role matrix in `SPEC.md` SR-03. Accepted

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: A3 Rank Parking Options; requirement 1.4.3; SR-13 (`SPEC.md`, score, tie-break, and fallback rules); the failing test `test_FR_1_4_3_ranks_parking_options`
- Prompt: see `prompts/2026-10-18-module-bodies.md` (A3), run in a new session separate from the one that wrote the tests
- Reviewed by: Katherine Xing, who also ran the generation; no other team member reviewed this module. Accepted as generated; the test passed on the first run, and no test file was modified. During review, the test-writing session found that the body raised `ValueError` when there were no eligible areas, a case the test did not cover; see the next entry
- Rejected or removed: None
- Assistant assumptions: Each returned option also carries `score`, `walking_time_minutes`, and `ranking_basis` ("score" or "fallback_walking_time"), and `_is_valid_estimate` treats a malformed estimate as invalid. None of these was in the prompt. The team kept them: `ranking_basis` provides the labeled fallback that SR-13 requires, the score and walking time support the explanations in SR-15, and treating a malformed estimate as invalid follows the SR-13 fallback rule

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: 1.4.3; SR-13 ("With one eligible area, show one option; with none, state that no confirmed eligible option is available"); the extended test `test_FR_1_4_3_ranks_parking_options`
- Prompt: In the test-writing session, the assistant added the one- and zero-eligible-area cases from SR-13 to the 1.4.3 test, which then failed with `ValueError: min() iterable argument is empty`. The fix was generated in a new session; see `prompts/2026-10-18-module-bodies.md` (A3 — Fix for zero eligible areas)
- Reviewed by: Katherine Xing, who also ran the generation. Accepted: a two-line change that returns an empty list when no area is eligible. The extended test passes, and the test was not modified by the fix session
- Rejected or removed: None
- Assistant assumptions: None. The gap was in the test coverage of SR-13, not in the requirement

## 2026-10-18 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: Review comments on PR #4; requirements 1.4.4, 1.4.5, 1.4.6; SR-03, SR-04, SR-13 (`SPEC.md`)
- Prompt: Asked the assistant, in the test-writing session, to assess the review comments and then to revise the tests, `docs/traceability.md`, and the component prompts for the comments the team accepted. The fixes were generated in two new sessions; see `prompts/2026-10-18-module-bodies.md` (A5 — Fix for session ownership; A6 — Fix for disposition field)
- Reviewed by: Katherine Xing, who also ran both fix generations. Both fixes are minimal diffs; the 1.4.3, 1.4.5, and 1.4.6 tests pass, and the fix sessions did not modify any test
- Accepted: (1) A5 did not enforce SR-03's own-session rule, because session-ownership checks had been placed out of scope in the first A5 prompt. The 1.4.5 test now covers same-session access, cross-session access, and missing session information, and the matrix records an `own_session` or `any` scope for each operation; A5 was fixed to match. (2) A6 returned its expired records as `deleted` although nothing is deleted from storage in this increment. The field is now `authorized_for_deletion`, the 1.4.6 test adds the 23 h 59 min and 24 h 1 min boundaries, and `docs/traceability.md` states that SR-04 is only partly satisfied until the storage adapter in Chapter 8. (3) The 1.4.4 test rejected any explanation containing "reserved" or "guaranteed", which would fail a compliant disclaimer such as "Spaces are not reserved or guaranteed." The test now requires an `advisory_notice` and rejects affirmative claims such as "is reserved" and "guaranteed space". This corrects the verification criterion; A4 is not yet implemented, so no implementation was accommodated. (4) `docs/traceability.md` claimed that 1.4 was verified through the acceptance suite, which does not yet call the system; it now states that verification of 1.4 is planned and not complete, and that A1.1–A1.4 are allocated to A1 with implementation pending
- Rejected or removed: Implementing an in-memory personal-record store so that A6 performs a physical deletion now, because the model has no storage mechanism yet and storage arrives with the Chapter 8 adapter. Identity establishment in A5, because it remains an open decision in the report
- Assistant assumptions: The `own_session` and `any` scope values in the role-permission matrix and the `caller_session_id` and `record_session_id` request fields were chosen by the assistant; they are to be confirmed in the Chapter 7 interface contract

## 2026-10-24 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: Requirements 1.4.1 and 1.4.3; SR-10 and SR-13 (`SPEC.md`); the existing `tests/test_functional_requirements.py`; Lab 6–7 verification work
- Prompt: Asked the assistant, without changing any module body, to create branch `lab6-lab7-architecture-definition`, add a permit-not-allowed case to the 1.4.1 test, add a new SR-13 tie-break test for 1.4.3, run the functional-requirement suite, record the actual results in `docs/verification/ch7-actual-results.md`, and commit and push
- Changed: (1) `test_FR_1_4_1_prepares_eligible_parking_information` adds LOT-4, whose confirmed rule does not allow the declared permit, using a local walking list so the shared `WALKING` constant is unchanged; the existing assertion that only LOT-1 and LOT-3 are eligible still applies, so LOT-4 must be excluded (SR-10). (2) New `test_FR_1_4_3_tie_breaks_follow_sr13`: equal scores of 0.5 are ordered by ascending walking time, and equal scores and walking times by area ID (SR-13). (3) New `docs/verification/ch7-actual-results.md` recording the run. No existing assertion and no module body was changed
- Verification run: `python -m pytest tests/test_functional_requirements.py -v` on 2026-10-24 with Python 3.13.9 and pytest 8.4.2 — 3 failed, 4 passed. 1.4.3 (both tests), 1.4.5, and 1.4.6 pass; 1.4.1, 1.4.2, and 1.4.4 fail with `NotImplementedError` because those bodies are not yet implemented
- Reviewed by: Katherine Xing
- Assistant assumptions: None. Test data and expected orders were specified in the prompt; the assistant checked by hand that both Case 1 areas score 0.5 under the SR-13 formula

## 2026-10-25 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: `docs/route-table.md` (this increment's audit); `B2_Trace_Mapping.xlsx` and report Table 1 for the use-case mapping; Innoslate V2 model (`Team26_V2_Model.xml`)
- Prompt: see `prompts/2026-10-24-entry-point-enumeration.md`. The assistant enumerated the entry points and their callers read-only. In a follow-up, it was asked to compare that list with the report and to transcribe the team's existing B2/Table 1 mapping into `docs/route-table.md`
- Reviewed by: Katherine Xing. Accepted the enumeration as read: five entry points (`app.main` and the four `cornell_driver_interface` functions), all tracing to UC.1; no orphan entry points
- Changed: The audit found one orphan payload. `find_suitable_parking()` returned an `"inputs"` field carrying the raw X.C.2–X.C.4 responses to the driver; it arrived in commit `a38e516` and traces to no model output. The team removed it and kept `"data_mode"` (SPEC requires simulated data to be labeled). In its place the team added `"trip_summary"` with the six confirmed fields, justified by flow 9.13 (Normalized Trip Requirements into A4). This is a team decision, not an assistant proposal
- Recorded: SYS.2 Delete Expired Personal Records and SYS.1 Authorize Protected Data Operations have no entry point and are planned for Chapter 8. UC.1.15, UC.1.22 and UC.1.23 are driver-only actions and need none. `python -m pytest` is classified as a verification harness rather than a product entry point; the team confirmed this classification
- P2 resolved by the team: the assistant flagged that the report's statement that UC.1 triggers no protected-data operation conflicted with SR-03/SR-04 trip-record retention. The team chose decision (b): storing the confirmed trip record at UC.1.3 is a protected operation, but it stays outside the selected UC.1 trace and is realized by SYS.1/SYS.2 in Chapter 8. Report §2.1.1 and the SYS.1 row of `docs/route-table.md` were updated to match
- Assistant assumptions: None in the mapping, which was transcribed from the team's B2 workbook

## 2026-10-25 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: Internal flows I-01–I-12 (`B2_Trace_Mapping.xlsx`, sheet 02 I-O Coverage; Innoslate V2); the `SPEC.md` Data Contract; `contracts/api-v1.yaml`
- Prompt: see `prompts/2026-10-25-interface-contract.md`
- Reviewed by: Katherine Xing. The team chose the contract structure (one operation per receiving function), the lot-level Validated Parking Data shape, the A5 session fields, `trip_summary`, and generated stubs with a conformance test, before the contract was written
- Changed:
  - New `contracts/api-v1.yaml`
  - New `contracts/generate_stubs.py` and `contracts/generated/`
  - New `tests/test_interface_contract.py`
  - `pyyaml` added to `requirements.txt`
  - New ADR-0003
- Divergences the stubs exposed:
  - (1) The A1 signature took `trip_information_and_parking_request: str | dict`. The contract defines an object, so the type was narrowed to `dict`.
  - (2) The 1.4.4 test passed Ranked Parking Options as `{lot_id}` only. That violates I-08, so the fixture now carries the four required fields. No assertion changed. Katherine Xing reviewed and approved this test change.
  - A2–A6 already matched their stubs.
- Not resolved, recorded in ADR-0003:
  - `smart_parking_service` is not yet behind the contract.
  - The X.C.2 stubs return lot-level data rather than SPEC sensor events (Chapter 8 adapters).
  - SR-15 eligibility basis has no field in I-05.
  - Eight of the twelve flow entities have empty descriptions in the V2 model.
- Verification run:
  - `python -m pytest tests/test_functional_requirements.py tests/test_interface_contract.py -q`: 3 failed, 19 passed. The three failures are the unchanged `NotImplementedError` cases for 1.4.1, 1.4.2 and 1.4.4.
  - `python app.py` runs.
- Assistant assumptions: The control shapes (for example `stale_after_seconds` and `weights`) were taken from the existing accepted test fixtures. They are recorded in the contract as v1 and should be checked against the model's control entities

## 2026-10-28 — Katherine Xing — Claude Code (Opus 5.5)

- Built from:
  - Lab Manual §8.5
  - `SPEC.md`: Data Contract sections 1, 3 and 5, and the Model Response Contract
  - `contracts/api-v1.yaml`: `SensorEvent`, `UpdatedParkingAvailability`
  - ADR-0002, ADR-0003
  - The team's asset naming for C.1–C.6 and C.1.1–C.1.4 (Ch8–9 task sheet)
- Prompt: see `prompts/2026-10-28-data-and-model-adapters.md`. The adapter
  specification `docs/model-adapter.md` was written before the adapter was
  generated.
- Changed:
  - New `docs/deployment.md` (K1).
  - `parking_availability_data_sources/` is now a seeded simulated X.C.2
    feed of space-level sensor events.
  - New `parking_data_access/`, with `schema.sql` and the data access
    component (K3).
  - `language_model/` is now the Qwen3 adapter with the schema-violation
    fallback (K4).
  - `smart_parking_service` replaces the two stubs, one at a time.
  - `app.py` falls back to the six-field form.
  - New `tests/test_data_access.py` and `tests/test_model_adapter.py`.
  - `docs/walking-skeleton.md`, `docs/traceability.md`, `README.md` and the
    ADR-0003 divergence note are updated.
  - Drafts prepared for K6, with no generation yet:
    `prompts/2026-10-31-c14-eligibility-filter.md` and
    `docs/deviation-log.md`.
- Verification run: `python -m pytest tests/ -q` on 2026-10-28 with Python
  3.13.9 and pytest 8.4.2 gave 22 failed and 65 passed.
  - The 22 failures are the same pre-existing red tests: 19 acceptance
    placeholders, plus 1.4.1, 1.4.2 and 1.4.4 with `NotImplementedError`.
  - All 46 new tests pass, and the 19 tests that passed before still pass.
  - `python app.py` runs end to end.
- Live model call, 2026-10-30: Ollama 0.40.13 with `qwen3:4b` (Q4_K_M,
  digest `359d7dd4…`), served on `127.0.0.1:11434`. Done-When item 2 is
  met: the model returned a response through the adapter, and the
  schema-violation path fired on real output.
  - Three simulated messages were sent with `submitted_at`
    2026-10-30T15:00-04:00. Each call took 3.6–8.2 s (the first call
    loads the model) and produced about 120 output tokens, with
    `done_reason` `stop`.
  - All three replies were rejected as `invalid_fields`, and the driver
    got the six-field form:
    - A full request ("3:30 pm … leaving at 6 pm") came back with
      `departure_time` `2026-10-30T1:00:00-04:00`, which is not a valid
      timestamp.
    - A request with only the destination ("parking near Gates Hall
      soon") came back as `complete`. The model invented the vehicle,
      eligibility and access values, and set departure equal to arrival.
      The adapter caught this only because departure was not after
      arrival.
    - A full request ("3:45pm and stay two hours") came back with the
      offset `-04:0:00`.
  - `python app.py` ran end to end through the form fallback in 4.1 s.
  - Not in the repository: a scratch trial (not committed) asked the model
    for nullable fields, enum-limited values and `HH:MM` times, with the
    adapter assembling the contract object. That trial got four of four
    messages right, including `null` for the unstated fields. This changes
    what the model itself returns, which SPEC.md's Model Response Contract
    fixes. It waits for a team decision and is not applied.
    A second scratch trial on four harder messages found that design's own
    problems:
    - The enum forced the unsupported "Statler Hall" onto "Gates Hall".
    - The enum forced a "faculty CU permit" onto `permit_O`.
    - "Arriving 3:20" became `03:20`.
    - An explicit "no accessibility needs" became `null`.
  - `scripts/live_model_check.py` was added, so the team can rerun these
    checks. Its first run, on 2026-10-30 with the current adapter, gave
    2 of 8 messages as expected. Two wrong values passed the adapter as
    `complete`:
    - An unstated `access_needs` became `false`, against the Model
      Response Contract.
    - A "faculty CU permit" became `permit_O`.
- Reviewed by: Xichen Wang (GitHub `Lily03318`, PR #6, approved
  2026-11-01).
- Assistant assumptions, to be confirmed by the team:
  - (1) Simulator values: lot capacities, coordinates, the hourly occupancy
    profile, the 1% unknown rate and seed 5151. All are labeled simulated.
  - (2) The provisional supported destinations, vehicle categories and
    eligibility values in `smart_parking_service.PROVISIONAL_SUPPORTED_VALUES`.
    Deferred item 3 is still open.
  - (3) The adapter parameters: 60 s timeout, 512 output tokens, 4096
    context and a 2000-character input limit.
  - (4) A model that cannot be reached is treated like a schema violation,
    so the driver falls back to the six-field form. SPEC's Fallback
    paragraph names only malformed, unsupported or invalid output.
  - (5) Extra keys in a model reply are a violation, because the contract
    says "exactly one of the following JSON objects".
  - (6) The adapter applies the Data Contract §5 arrival-window and
    departure checks to `complete` replies.
  - (7) The database is in memory and holds no rule table, modeling table
    or trip records yet.
  - (8) The orchestration still uses the hard-coded ranking placeholder.
    It fetches availability through the component but does not use it to
    rank. Ranking waits for the A1, A2 and A4 bodies (ADR-0003).

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from:
  - The 2026-10-30 live run recorded in the 2026-10-28 entry.
  - The team's decisions on the Model Response Contract, already entered
    in `SPEC.md` by Katherine Xing:
    - The interpretation step, meaning the model and its adapter, returns
      the contract object.
    - An unstated `access_needs` is `false`.
    - Other unstated or unsupported values are listed in `missing_fields`.
    - The Fallback paragraph covers only replies without the six fields.
  - Katherine Xing's further decisions in this session:
    - The model writes `HH:MM` times, and the adapter adds the date and
      offset.
    - A time with no am/pm is read as 24-hour.
    - The reply schema has no enum.
    - The live check keeps four ordinary and two non-standard messages.
- Prompt: Asked the assistant to implement those decisions in the C.1.1
  adapter, its tests, `docs/model-adapter.md` and the live check.
- Output:
  - `language_model/__init__.py`: new system prompt, user prompt, nullable
    reply schema, and `assemble_contract`.
  - `tests/test_model_adapter.py` was rewritten.
  - `scripts/live_model_check.py` now has six cases.
  - `docs/model-adapter.md` and the adapter paragraph of
    `docs/deployment.md` were updated.
- Trials before the code change, run in a scratch script and not committed:
  - With supported eligibility meanings in parentheses, the model copied
    the parentheses, and still mapped "faculty CU permit" to `permit_O`.
  - Two changes fixed both: the meanings were moved to their own prompt
    line, and the prompt now says a permit counts only if the driver names
    that exact permit.
- Verification, on 2026-11-01:
  - `python -m pytest tests/ -q` gave 22 failed and 67 passed. The 22 are
    the same pre-existing red tests. All 34 adapter tests pass.
  - `python scripts/live_model_check.py`, with Ollama 0.40.13 and
    `qwen3:4b`, gave 6 of 6 as expected. Each call took 1.6–2.3 s.
    - Both full requests came back complete, with the right times.
    - "Gates Hall soon" listed the four unstated fields.
    - "Statler Hall" listed `destination` as missing.
    - "Faculty CU permit" listed `declared_eligibility` as missing.
- Not verified:
  - Messages outside these six cases. The team chose not to test harder
    phrasings.
  - The confirmation card that shows missing fields, which belongs to A4
    and is not built.
- Reviewed by: Xichen Wang (PR #6, approved 2026-11-01).
- Open:
  - The 60-minute arrival window is under team review.
  - An `incomplete` result carries only `missing_fields`, so the
    confirmation card cannot pre-fill the values the model did recognize.
    Pre-filling would need the SPEC example for `incomplete` to also carry
    the known values.

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from:
  - Bochao Liang's review comments to Katherine Xing.
    - Mark the ingestion checks as defensive.
    - Define the fields of `UpdatedParkingAvailability`.
  - Katherine Xing's request for a draft §4 rule table, researched online,
    because the data-and-rules owner has left the team.
  - Public Cornell Transportation pages, retrieved 2026-11-01:
    - https://fcs.cornell.edu/node/2296: night and weekend open parking.
      The page is undated.
    - https://fcs.cornell.edu/sites/default/files/2026-08/ParkmobileMap26.pdf:
      the August 2026 hourly-parking map.
- Output:
  - `docs/deployment.md`: the ingestion checks are described as defensive.
    A1.3 still owns validity and freshness, and no ADR is needed.
  - `contracts/api-v1.yaml`: `UpdatedParkingAvailability` now has the
    `lot_id` and `observations` fields, matching the data access component.
    The generated stubs did not change.
  - New `cornell_transportation_and_parking_services/parking_rules_draft.json`
    with nine draft rules, R-01 to R-09, and a `get_rule_table()` loader.
  - New `tests/test_rule_table.py`, which checks structure only.
- What is sourced and what is assumed:
  - Sourced:
    - Weekday enforcement 07:30–17:00.
    - Hoy Road Garage is open parking on weekday evenings and weekends
      (R-03, R-04).
    - Accessible spaces are restricted at all times (R-07, R-08).
  - Assumed and labeled in each rule's `source`:
    - Which permit each zone accepts (R-01, R-05, R-06).
    - That LOT-1 is Hoy Road Garage.
    - The event-day closure (R-09).
  - Not found online: whether O permits are valid at Hoy Road Garage or
    Peterson Lot. A contractor page groups Hoy G with a "Mid" permit
    group, not O.
- Verification: `python -m pytest tests/ -q` on 2026-11-01 gave 22 failed
  and 78 passed. The 22 are the same pre-existing red tests.
- Reviewed by: Xichen Wang
  (SR-10). Responsibility for data and rules needs a new owner under SR-07.
- Open: the mapping from lot IDs to real lot names. "Sage Garage" in the
  October slides does not appear in Cornell's sources. Peterson Lot is
  listed as an hourly pay lot, which does not match the slides' O-permit
  use.

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from:
  - Katherine Xing's approval of the lot mapping:
    - LOT-1 Hoy Road Garage: 150 O-permit / 40 visitor / 10 accessible.
    - LOT-2 Peterson Lot: 0 / 110 / 10.
    - LOT-3 Campus Road O Area: 140 / 0 / 10.
  - The Innoslate export `5151 Team Project- Nov1.xml`. Its contents:
    - The C.1 Component Specification.
    - DO-04.
    - The A1.4 ICOM relationships, NFR.4 and SR-10.
- Output:
  - The simulator inventory was renamed and resized, to 470 spaces.
  - The walking-time and rule stubs and the placeholder ranking now use
    LOT-3 instead of LOT-2 as the O-permit backup.
  - The draft rule table moved to version `draft-2026-11-01b`:
    - Lot wildcards were replaced with explicit lots, so an O-permit rule
      no longer reaches Peterson Lot, which has no O zone.
    - The rules that disallow placard holders were dropped.
    - The simulated closure moved to Wednesday 2026-11-04, LOT-3.
  - `prompts/2026-10-31-c14-eligibility-filter.md` is filled from the
    export and is ready for team review. It has not been sent or generated
    yet.
- Verification: `python -m pytest tests/ -q` on 2026-11-01 gave 22 failed
  and 81 passed. The 22 are the same pre-existing red tests.
- Inconsistencies found and left for the team's Innoslate review meeting:
  - "1.4.4" is used for two different requirements: C.1's "Determine
    Eligible Parking Areas" and the system-level "Present Parking
    Recommendations and Status".
  - Contract E-12 `ParkingPolicyConstraints` has only four rule fields,
    while SPEC §4 has the full set.
  - The C.1 specification has no number for its response-time budget
    (2.3.1).
- Reviewed by: Xichen Wang

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: `prompts/2026-10-31-c14-eligibility-filter.md`, whose four
  decisions Katherine Xing confirmed on 2026-11-01.
  - Decision 1 matches her reading. A lot must accept the declared permit,
    and it must also have accessible spaces the trip may use.
- Prompt: the component prompt, sent once (Lab Manual §9.4, task K6).
- Output, generated once and not modified since:
  - `prepare_eligible_parking_information/determine_eligible_parking_areas.py`
  - `tests/test_eligibility_filter.py`
- Verification on 2026-11-01:
  - The ten DO-04 scenarios: 10 of 10 passed.
  - The full suite: 22 failed and 91 passed. The 22 are the same
    pre-existing red tests.
- Deviations: see `docs/deviation-log.md`. It lists six specification
  defects, all at the input boundary, and no assistant errors or
  unrequested additions. The most serious is row 2: a trip whose departure
  is not after its arrival returns every candidate.
- Reviewed by: Xichen Wang (PR #6, approved 2026-11-01).
- Not done: A1 does not call the module yet. The deviation-log corrections
  wait for the team to promote the requirements.

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: `docs/deviation-log.md` rows 1–6, with Katherine Xing's
  dispositions from 2026-11-01.
  - Rows 2, 3 and 5 are promoted to requirements and corrected in the code.
  - Rows 4 and 6 are accepted as they are.
  - Row 1 is replaced by a real non-matching-permit test.
  - Permit holders may also use pay/visitor areas, by Katherine Xing's
    decision.
- Output:
  - `determine_eligible_parking_areas.py` now returns `[]` in two cases:
    when departure is not after arrival, and when `access_needs` is not a
    boolean. A rule window that starts and ends at the same time is now
    unreadable.
  - `tests/test_eligibility_filter.py` was updated; it has 15 tests.
  - The rule table moved to `draft-2026-11-01c`. R-07 and R-08 now use
    `eligibility_class` `*`.
  - The `SPEC.md` §4 window definition was updated.
- Verification on 2026-11-01: `python -m pytest tests/ -q` gave 22 failed
  and 96 passed. The 22 are the same pre-existing red tests.
- Innoslate changes, made by Katherine Xing: the DO-04 sentence for rows 2
  and 3, and the Parking Policy Constraints sentence for row 5.
- Reviewed by: Xichen Wang (PR #6, approved 2026-11-01).

## 2026-11-01 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: a team member's review of the K5 PR, five points. Katherine
  Xing asked the assistant to check them.
- Checked against the Lab Manual and the code:
  - **Point 1 is confirmed.** Lab Manual p.21 says "Never let one
    generation write both the code and its test". The K6 prompt asked for
    both. This is recorded as deviation-log row 7, a process deviation. It
    stays open until a member who did not run the generation writes
    independent tests.
  - **Point 2 is confirmed.** Lab Manual p.20 says the reviewer "must be a
    team member who did not run the generation". Katherine Xing ran it, so
    "Reviewed by" stays open for another member.
  - **Point 3 was confirmed as an adapter defect, introduced on
    2026-11-01.** `assemble_contract` turned any non-boolean `access_needs`
    into `false`, and a test asserted that behavior. It is fixed:
    - Only `null` defaults to `false`.
    - Any other value is listed as missing.
    - The test now asserts the new behavior, and `docs/model-adapter.md`
      is updated.
  - **Point 4 is valid.** The CI signal is mixed with the 22 intended red
    tests. The CI change is left to the testing/CI owner, Xichen Wang
    (SR-07).
  - **Point 5 is confirmed.** `docs/deviation-log.md` now has a single
    final status and a "Requirement back-fill" table listing each element,
    the text added, the date and the person. The post-edit Innoslate
    export is still to be attached.
- Verification on 2026-11-01: `python -m pytest tests/ -q` gave 22 failed
  and 99 passed. The 22 are the same pre-existing red tests.
- Reviewed by: Xichen Wang (PR #6, approved 2026-11-01).

## 2026-11-01 — Katherine Xing — ChatGPT web, separate session (model: GPT-6.1 Sol)

- Built from: `prompts/2026-11-01-c14-independent-tests.md`. Only the part
  below its paste marker was used: the requirements, interface, decisions
  and rule table. The C.1.4 code and its first tests were not given to the
  session.
- Prompt: write requirement-based pytest tests for
  `determine_eligible_parking_areas` without seeing it. This remediates the
  process deviation in deviation-log row 7 (Lab Manual p.21).
- Output: `tests/test_eligibility_filter_independent.py`, 16 test
  functions.
- Verification on 2026-11-01, run by Claude Code in Katherine Xing's
  session:
  - The independent tests: 73 passed and 0 failed against commit `db85650`
    plus this file.
  - The full suite: 22 failed and 172 passed. The 22 are the same
    pre-existing red tests.
- Reviewed by: Xichen Wang. A team member who did not run either generation
  must review it.

## 2026-11-03 — Katherine Xing — Claude Code (Opus 5.5)

- Built from:
  - The requirements for the recorded demo: a working function, code
    traceability and a passing CI run.
  - DO-01, DO-02 and DO-03; C.1 Spec 1.4.1 to 1.4.4; the A1.1 to A1.4 ICOMs.
  - Katherine Xing's decisions on 2026-11-03: split CI into two workflows, and
    generate the module tests in a separate AI session.
- Prompt: implement A1 and its second-level modules, connect them to the
  product, and split CI. Do not write the tests for the new modules.
- Output:
  - `prepare_eligible_parking_information/`: new A1.1, A1.2 and A1.3 modules,
    and the A1 body that calls them with the existing A1.4 module.
  - `smart_parking_service` now calls A1 and A3 instead of returning hard-coded
    options. X.C.4 returns the draft rule table.
  - `.github/workflows/tests.yml` covers implemented behavior;
    `requirement-status.yml` runs the full suite.
  - `prompts/2026-11-03-a1-modules-independent-tests.md`.
  - Updated: `docs/traceability.md`, `docs/route-table.md`,
    `docs/deployment.md`, `docs/walking-skeleton.md`, `README.md`, ADR-0003.
- Verification on 2026-11-03:
  - `test_FR_1_4_1_prepares_eligible_parking_information`, written in Chapter 5
    and not modified, passes.
  - The `tests.yml` selection gave 173 passed locally; the full suite gave 21
    failed and 173 passed. The 21 are 19 acceptance placeholders and FR 1.4.2
    and 1.4.4.
  - `python app.py` with the live local model ran from the message to the
    recheck.
- Assumptions, to be confirmed by the team:
  - (1) `unknown` spaces count as occupied at lot level (SPEC section 1).
  - (2) `capacity` is the number of spaces with a valid event, because A1 has no
    inventory input. DO-03's "occupied outside 0 to capacity" case cannot occur
    through this interface.
  - (3) A timestamp up to 5 s ahead counts as valid and current.
- Not done: the independent module tests, which are not yet generated, and the
  review by a team member who did not write this code.
- Reviewed by: Xichen Wang (PR #8, approved 2026-11-09).

## 2026-11-03 — Katherine Xing — Claude Code (Opus 5.5)

- Built from: decisions Katherine Xing reported on 2026-11-03 for the Innoslate
  baseline review.
- Decisions recorded:
  - The 60-minute arrival window stays, as a known limit (SPEC section 5).
  - The rule table is confirmed, including permit holders using pay and visitor
    zones. Version `confirmed-2026-11-03`; no rule's logic changed.
  - Katherine Xing, who wrote the rule table, is now the `owner` on its rules
    and the data-and-rules owner in SR-07.
    No rule's logic changed.
  - The lot mapping is confirmed, and Xichen Wang owns the walking-time table.
  - The simulator produces no `unknown` readings (`UNKNOWN_RATE` is 0). SPEC
    section 1 still allows the status, so A1.3 still handles it.
  - An `incomplete` result now carries the fields that passed.
- Changed: SPEC.md (SR-07, section 5, Model Response Contract); the rule table,
  renamed `parking_rules.json`; the simulator; the adapter and service.
- Tests changed because the requirement changed, not to fit the code:
  `tests/test_rule_table.py` (the confirmed label) and three `incomplete`
  assertions in `tests/test_model_adapter.py`. The same session wrote this code
  and these edits, so the independent prompt
  `prompts/2026-11-03-a1-modules-independent-tests.md` now also covers the
  prefill result.
- Assumption (2) above: the simulator reports every space, so `capacity` always
  equals the inventory in the pilot.
- Still open: trip-record storage, the C.1 2.3.1 number, and the DO-03
  occupied-count clause. The Innoslate side of these decisions is the team's.
- Reviewed by: Xichen Wang.

Later on 2026-11-03, further decisions from Katherine Xing:

- `unknown` is removed from the status list everywhere, not just from the
  simulator: SPEC section 1, the contract, the schema, A1.3 and the independent
  test prompt. This replaces the `UNKNOWN_RATE` note above and assumption (1).
- The pilot stores no trip records, and A6 and C.6 stay. SPEC SR-03, SR-04 and
  the retention boundary say so. Their matrix, code and tests are unchanged.
- The C.1 2.3.1 limit is 5 seconds, the SR-13 limit. The Innoslate text is the
  team's edit.

## 2026-11-03 — Browser page for UC.1 (PMC2 demo)

- Tool: Claude Code (Claude Opus 5.5).
- Built from: Katherine Xing's request for a thin page that follows A1.1–A1.4
  on the real product, for the classroom demo on 2026-11-04.
- Added: `web_app.py` (standard library), `web/index.html`, and route-table
  entry E6. The service now returns `a1_outputs`, and the driver interface has
  `get_trip_form_options()`.
- The page follows the team's UI sample (`Cornell Smart Parking.pptx`, slides 6
  and 7): a form and an assistant tab, a confirmation card in the chat, and
  primary and backup cards. Group size and chance of a free space are left out,
  because group size is outside SPEC section 5 and A2 has no forecast yet. Date
  and time text is built in English, not by native browser inputs.
- Later the same evening, at Katherine Xing's request: a live status home page,
  a page per lot, and the trip screens moved into a Plan Your Trip popup
  (slides 4 and 5 of the sample). A Replay button was tried and removed at her
  request: the page now follows the real clock. It refreshes every 30 seconds
  (SR-08, NFR.2), and occupancy changes every 5 minutes. The SPEC 15-minute modeling
  table is unaffected: it can sample these slots every 15 minutes.
  The sample's forecast preview and parking levels are left out: A2 has no forecast,
  and the data has no levels.
- The simulator changed so cars stay parked between rounds. Each space had been
  drawn independently every slot, which looked like noise on the lot page.
- Assumption: a lot is shown as closed only from a confirmed `closure` rule.
- Route-table entry E7, the live status page, has no UC.1 message. Katherine Xing
  decided to keep it as a supplementary feature.
- LOT-3 is renamed Robert Purcell Community Center Parking Lot, because Campus Road
  O Area cannot be found on a map. Katherine Xing chose the name from Google Maps. Its capacity, zones and rules are still simulator assumptions.
- A1.4 returns only the eligible areas, so the page gives one general reason for
  an excluded lot. It does not name the rule.
- Checked by hand in a browser with `qwen3:4b`: a complete message, an incomplete
  message, a missing form field, an arrival outside the window, the replay and the popup. Wednesday daytime rules were checked through the service.
  No test covers the page itself.
- Reviewed by: Xichen Wang.

## 2026-11-07 — Walking-time table

- Tool: Claude Code (Claude Opus 5.5).
- Built from: `walking_times.xlsx`. Katherine Xing measured the walking times in
  Google Maps, walking mode, on 2026-11-03, and Codex then checked the workbook.
  The CSV records her as the person who checked them.
- Changed: the workbook became `contextual_information_sources/walking_times.csv`,
  one row per building and lot, 43 buildings by 3 lots. X.C.3 reads it, and the
  supported destinations are now the buildings in the table, not three. The
  workbook itself is not committed.
- `scripts/live_model_check.py`: the unsupported-destination case now uses Bailey
  Hall, because Statler Hall is in the table. Checked with `qwen3:4b`: eight
  messages naming table buildings, including short forms such as "Baker Lab",
  matched the table, and an area name came back missing.
- Not changed: A1, A3 and the ranking rules. The example values in the tests do
  not come from this table.
- Reviewed by: Xichen Wang.

## 2026-11-07 — Katherine Xing — ChatGPT (model: GPT - 6.1 Sol)

- Purpose: Lab Manual p.21. Claude Code wrote A1.1, A1.2, A1.3 and the adapter's
  prefill result, so their requirement-based tests come from a separate session.
- Prompt: `prompts/2026-11-03-a1-modules-independent-tests.md`, the part below
  its paste line, in a new ChatGPT conversation with no access to the
  repository. No module or existing test was pasted.
- Output: `tests/test_a1_modules_independent.py`, saved unchanged by Katherine
  Xing. It has 20 test functions, 52 cases, covering DO-01, DO-02, DO-03 and the
  adapter's prefill result, with the 119/120/121-second and 5/6-second
  boundaries.
- Verification on 2026-11-07, run by Claude Code at commit `f679846` plus this
  file: 52 passed, 0 failed. No code or test was changed. The `tests.yml`
  selection gave 225 passed; the full suite gave 21 failed and 225 passed, and
  the 21 are the same planned red tests.
- Reviewed by: Xichen Wang

## 2026-11-09 to 2026-11-15 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: Lab Manual §10.4, which names the instrumentation harness, the data
  collection script and the comparison plots as good work for the assistant.
- Prompts: in the Claude Code session, Katherine asked for timestamps at every
  participant boundary of the UC.1 sequence diagram, a script that runs each
  scenario at least thirty times, an HTTP mode for the SR-13 window
  (POST /api/confirm), and a per-stage comparison with the B4 Innoslate samples.
- Output: `stage_timing/`, `scripts/make_uc1_requests.py`,
  `measurements/uc1_requests.json`, `scripts/measure_uc1.py`,
  `scripts/compare_sim_measured.py`, `tests/test_stage_timing.py`,
  `tests/test_measure_uc1.py`, and the timing wrappers in the driver interface,
  service, A1 and the model adapter.
- Also changed: the model adapter now reads a clock time earlier than the
  moment it follows as the next day. An evening trial on 2026-11-10 sent 24 of
  30 Scenario 1 runs to the form because times past midnight were dropped.
  Four adapter tests cover it.
- Also changed after the team chose to keep the model warm (option C in the
  §10.4 decision): `keep_alive` of 30 minutes on every request, and one full
  warm-up request when `web_app` starts. A bare model load was tried first and
  left the first request at about 3.5 s, so the warm-up sends a full request.
  Three adapter tests cover it. Scenario 1 was measured again after the change.
- Not delegated: the explanation of why measured and simulated times differ
  and the decision that follows (Lab Manual §10.4.3). Claude Code produced the
  numbers and figures only.
- Verification: `tests.yml` selection 241 passed.
- Reviewed by: Xichen Wang (PR #9, approved 2026-11-17).


## 2026-11-16 to 2026-11-22 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: Lab Manual §11.2 (prototype spike, implementation of the selected
  option, ADR) and §12.3 (product risk register, guardrail with failure-path
  tests).
- Prompts: in the Claude Code session, Katherine asked for:
  - a list of trade-off measures for the three forecast architectures (ALT-F1, F2, F3);
  - a spike that scores them on validation weeks 11–12 with the same inputs, then usage-weighted scores, event-free calibration and a backtest on training weeks;
  - the 72-hour arrival window;
  - the selected ALT-F2 in A2;
  - review notes on Xichen Wang's X4;
  - drafts of ADR-0004 and this risk register from the team's B3 sheet;
  - a guardrail for the top-rated risk.
- Output:
  - `scripts/spike_forecast.py`, `scripts/backtest_forecast.py` and `docs/measurements/ch11/` (branch `ch11-forecast-spike`);
  - the 72 h window (`ch11-forecast-trade`);
  - `scripts/train_forecast.py`, `estimate_arrival_time_availability/` and `tests/test_a2_forecast.py`;
  - `docs/adr/0004-forecast-architecture-alt-f2.md` and `docs/risks.md`;
  - `smart_parking_service.guard_forecasts` and `tests/test_r04_forecast_guard.py`.
- Not delegated:
  - the T_c reading without the event window, the usage shares, the choice not to build an event-aware baseline, and the 120–180 min interpolation (option A), all decided by the team or Katherine;
  - the swing weights and the selection (Xichen Wang, X4);
  - all risk likelihood and impact ratings (assigned and verified manually by the team, B3 sheet);
  - the license check of Chronos (Katherine Xing, primary sources, 2026-11-21).
- The guardrail's bad-output cases were written in the same Claude Code session
  that wrote the guardrail, so they are not independent tests.
- Verification: `tests.yml` selection 302 passed (2026-11-22). The holdout
  weeks 13–15 were not read. The pre-holdout predictions are in commit 92303d0.
- Reviewed by: Xichen Wang (PR #16, approved 2026-11-22).

## 2026-11-24 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: issue #14, a body for A4 Present Parking Recommendations and Status (C.4).
- Prompt: Katherine asked Claude Code to complete A4.
- Output:
  - `present_parking_recommendations_and_status/` builds the primary and backup options, the
    explanation, the stale label and last-observed time, a forecast only for lots A2 marked
    supported, the advisory notice, the trip summary, the selected option and the rechecked status.
  - `smart_parking_service` calls A4 in stage `C.4.present` instead of building the result itself
    (`C.0.assemble_result` stays in `stage_timing.STAGES` for the earlier measurement runs).
  - The page shows A4's advisory notice.
  - `tests.yml` no longer deselects `test_FR_1_4_4`.
- Not changed: the explanation wording, the ranking and the guardrail. No trip record is stored,
  so A4 sends no protected data operation request to A5.
- Verification: `test_FR_1_4_4` passes. The full suite has 308 passed and 19 failed; the 19 are
  the acceptance placeholders in `tests/test_spec_acceptance.py`. One confirmed trip was checked
  in the browser.
- Reviewed by: Bochao Liang

## 2026-11-26 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: replace the Chapter 3 acceptance placeholders that the product or the repository
  records can verify, and add the SR-02, SR-05 and SR-07 records they inspect.
- Prompt: Katherine asked Claude Code to turn the automatable placeholders into real tests, to
  draft the SR-02 source inventory and the SR-05 verification methods, and to change the SR-07
  final-handoff owner to Xichen Wang.
- Output:
  - `tests/test_spec_acceptance.py`: 12 placeholders now call the system or inspect records
    (SR-03, SR-04, SR-07, SR-08 ×2, SR-09, SR-10 ×2, SR-12, SR-13, SR-14, SR-15) and pass. SR-02
    and SR-05 are real tests that stay red until the team fills the open cells. SR-01, SR-06 and
    the user studies of SR-09, SR-11 and SR-15 keep their placeholders.
  - SR-14 reads the stored holdout record (script commit d0dbe52) and does not rerun it. Fixed
    dates are in weeks 11-12, outside the holdout weeks.
  - `docs/data-sources.md`: draft inventory built from the dates and sources recorded in each file.
    Open cells: walking-time permission, and review dates for the events list and the weather.
  - `SPEC.md`: proposed Verification Methods table (needs team confirmation); SR-07 final handoff
    owner is Xichen Wang, with the change dated 2026-11-26.
  - `tests.yml` runs the acceptance file and deselects the seven tests still red.
- Not changed: product code. The expected eligibility in the SR-10 cases was worked out by hand
  from `parking_rules.json`, then compared with the output.
- Verification: full suite 320 passed, 7 failed (the seven deselected in `tests.yml`). With the
  open cells filled in a trial copy, SR-02 and SR-05 pass and 5 remain red.
- Reviewed by: Xichen Wang

## 2026-11-29 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: record the team's confirmation of the verification methods, prepare the SR-06
  handoff documentation, and make the arrival-time forecast the main figure on the
  recommendation cards.
- Prompt: Katherine confirmed the Verification Methods table with the SR-13 display evidence
  added, asked for the README setup steps, the five SR-06 tasks and pinned dependencies, and
  said the cards should lead with free spaces at arrival, with the current count only as a
  reference.
- Output:
  - `SPEC.md`: Verification Methods confirmed 2026-11-29; SR-13 evidence adds the 2026-11-15
    browser display timing. `tests.yml` no longer deselects SR-05.
  - `README.md`: clean-checkout setup, current run description (A1–A4), and the five SR-06
    handoff tasks. `requirements.txt` pins the versions the team ran with and adds numpy,
    scipy, pandas and psutil.
  - A2: `PARKING_FORECAST` (`model`, `baseline`, `none`) for SR-06 task 5, with a test in
    `tests/test_a2_forecast.py`.
  - `web/index.html`: the card's main figure is "About N free spaces when you arrive", then
    "Likely between L and U free (80% chance)"; the current count is a small reference line.
    Without a forecast the card shows "No forecast" and the current count for reference.
- Verification: full suite 323 passed, 5 failed (SR-01, SR-06 and the three user studies, all
  deselected in `tests.yml`). In the browser, a visitor trip to Lincoln Hall showed the new
  cards; setting R-08 to not allowed removed Peterson Lot without a restart, and the rule file
  was restored. `build_modeling_table.py` regenerated a file identical to
  `data/simulated/occupancy_15min.csv`. The SR-06 tasks have not been run by a teammate.
- Reviewed by: Xichen Wang

## 2026-12-05 to 2026-12-06 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: Chapter 13 implementation and integration, Katherine's tasks K1–K6,
  and checks of teammates' Chapter 13 drafts.
- Prompt: Katherine gave the team's task table and the V3 integration proposal,
  and asked Claude Code to do each K task on its own branch, with no push or
  merge unless she said so and no reconstructed records. She asked it to check
  Bochao Liang's B1–B5 drafts and Innoslate exports and Xichen Wang's X1 draft,
  and later to read the X2 record in the team folder.
- Output:
  - K1 (PR #22): `docs/integration/inventory.md`, the build inventory and
    INT-1 to INT-8.
  - K2 (PR #23): `.devcontainer/devcontainer.json`, and the data, model and
    Codespaces sections of `README.md`.
  - K3 (PR #25): `scripts/integration_k3.py`,
    `tests/test_integration_containment.py`, the run evidence in
    `docs/integration/evidence/2026-12-06/`, `interface-verification.md` and
    `defects.md` (D-01 to D-03). Later, at Katherine's request: the D-03 fix in
    `web_app.py` with `tests/test_web_app_api.py`, and the "times are
    required" note on the chat tab.
  - K4 (PR #24): the chapter index of this log.
  - K5: `docs/demo-script.md`, and the D-04 fix (outdated time rule on the chat
    tab), found while walking through the script.
  - K6 (PR #26): `docs/adr/0005-model-build-divergence.md`, and dated notes in
    `docs/walking-skeleton.md` and `docs/route-table.md`.
  - Review lists for Bochao Liang's drafts (the B4 list) and for X1.
- Decided by the team, not delegated:
  - INT-2 is integrated first, rather than the interface with the highest
    risk score (R-04): the K0 decision.
  - INT-8 is marked "not exercised", because no trip record is stored.
  - D-01 is accepted as a residual risk, contained by driver confirmation at
    UC.1.3.
  - D-03 and D-04 are fixed, and the D-04 fix goes on the K5 branch.
- Rejected or corrected:
  - Item 6 of the B4 list asked Bochao Liang to renumber the repeated 1.3.x
    requirements. That was wrong. The two sets belong to two requirement
    documents (SoI Requirements and the C.1 Component Specification), so the
    repeated numbers are correct. The assistant had not traced them to their
    source before advising. The item was withdrawn, and Bochao Liang had made
    no change from it.
  - Two test names in `integration_k3.py` were guessed. They were corrected
    before the run, and every selection was checked to collect.
  - The first `.devcontainer` setup chained `pip install` after an
    `apt-get update` that fails in that image. A Docker pre-check found it
    (D-02), and it was fixed before the PR.
  - The assistant's edited copies of Bochao Liang's drafts were discarded. He
    edits his own files.
- Assistant assumptions: the proposed defect classes in `defects.md` and the
  proposed model updates in ADR-0005 are for the team to confirm (X5, B4).
- Verification: full suite 339 passed and 5 failed (the five known acceptance
  gaps) on the K3, K5 and K6 branches. The K3 run used Ollama 0.40.13 and
  `qwen3:4b`. The demo script's browser paths were walked through with the
  model on 2026-12-06. X2 (Xichen Wang, Codespaces, `182e178`) passed without
  the model.
- Reviewed by: Xichen Wang approved PRs #22 (K1), #23 (K2), #24 (K4) and #25
  (K3) on 2026-12-06, and PR #27 (K5) on 2026-12-07. Bochao Liang reviewed
  PR #26 (K6) on 2026-12-07; his three corrections were applied in `e944c5d`,
  and he and Xichen Wang approved it on 2026-12-07. This entry was drafted by
  Claude Code from the session; Katherine Xing checks it before merging.

## 2026-12-07 to 2026-12-09 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: Chapter 14 verification, validation and transition, Katherine's
  tasks K0–K6, the fixes from the PR #29 review and from the X4 clean-machine
  test, and checks of teammates' Chapter 14 drafts.
- Prompt: Katherine gave the Chapter 14 Lab Manual section, the rubric and
  the team's earlier records, and asked Claude Code to draft the task sheet,
  run the verification on the product, write the handover package, answer
  the PR #29 review and the X4 findings, and check the X3, X4, X5 and B6
  drafts in the team folder. Edits were listed for her approval before they
  were made; no push or merge without her word; no reconstructed records; the
  SR-14 holdout is not rerun.
- Output:
  - K0: the task sheet `Team26_Ch14_分工表.xlsx` (team folder, not in the
    repository).
  - K2 and K3 (PR #29): `docs/verification/ch14-success-criteria.md` (Xichen
    Wang's X1 criteria, committed before any result), `scripts/ch14_verification.py`,
    `docs/verification/ch14/` (results, evidence, README, NC-1 analysis).
  - K4 (PR #29): `docs/handover.md` and the README link to it.
  - PR #29 review fixes: `.gitattributes` (LF for the LightGBM model files),
    `scripts/ch14_expected_1_4_2.py` (expected value computed without the
    product's forecast module), `scripts/ch14_nfr1_oracle.py` and
    `scripts/ch14_browser_loggers.js`, the NFR.1 and NFR.2 browser reruns,
    per-VR source commits, and the "Defects found during verification" section.
  - X3 support: a fillable Chinese questionnaire page for the two proxies
    (kept outside the repository), and a summary for Xichen Wang with
    English translations of the proxies' answers, drafted by the assistant.
  - X4 fixes: PR #30 (the baseline-mode note gave a wrong 3-hour reason; the
    handover did not say Codespaces installs the packages) and PR #31 (Python
    3.13 install hint; `brew install libomp` on macOS).
  - Review notes on the team drafts: in X3, NFR.2 maximum 30.21 s should be
    30.019 s, and the browser recheck is "not applicable", not "Not Run"; NC-1
    is "accepted" in the repository but "pending" in B6, X3 and X5.
- Decided by the team, not delegated:
  - NC-1 is the only non-conformance; the 2026-12-06 data end is a pilot
    scope note.
  - 1.4.2 is compared with a value computed in advance (option A), and NFR.1
    and NFR.2 are rerun in the same PR rather than a new one.
  - Two outside students act as proxies for SN-05 and SN-08, on Katherine's
    computer; their answers are kept verbatim. Feedback is not invented.
  - The five failing acceptance tests stay failing until their studies are
    done.
- Rejected or corrected:
  - The first NFR.2 logger paired each response with the next repaint (a
    reading about 30 s late). It was replaced with one that matches by
    observation time; the attempt is kept in `evidence.json`.
  - The second NFR.2 attempt stopped at 9 intervals because the browser pane
    was hidden; it is kept as attempt 2 and was rerun with the page in front.
  - Re-recording changed the 1.4.4 recheck age from 6.4 s to 22.4 s. It
    depends on when the recheck runs, so a note explaining this was added to
    the README and to `results.json`.
  - The English questionnaire said a stale card shows the last observed time;
    the page shows seconds since the update. The Chinese version was corrected.
    Its question 4 was rewritten twice because the proxies found it too
    abstract, and an answering assumption was added to questionnaire A.
- Assistant assumptions: the macOS libomp gap stayed hidden because the
  team's Mac uses Anaconda, which ships the library (seen in the LightGBM
  library links, not tested on a second Mac). The cause of `.venv-1` in
  Codespaces was not confirmed.
- Verification: full suite 343 passed and 5 failed (the five known
  acceptance gaps) on `80192ac`. After PR #30, the Chapter 14 replay gave the
  same result for every VR as `results.json`. X4 (Xichen Wang): round 1 in
  Codespaces on `eebb4e2`, 339 passed and 5 failed, form only; round 2 on a
  local Mac on `0ba11cc`, 343 passed and 5 failed after Python 3.13 and
  libomp, natural-language input passed with Ollama 0.40.21 and `qwen3:4b`.
- Reviewed by: Bochao Liang requested changes on PR #29 on 2026-12-08 and
  approved the reruns (`a6392e8`) the same day, including a clean Windows
  checkout. Xichen Wang approved PR #30 on 2026-12-08 and PR #31 on
  2026-12-09. This entry
  was drafted by Claude Code from the session; Katherine Xing checks it
  before merging.

---

## 2026-12-09 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: turn the four acceptance tests that needed people from placeholders
  into real checks: SR-06, SR-09, SR-11 and SR-15.
- Written 2026-12-14 from the session record, the commit `5749f14` and PR #33,
  not in the same sitting as the generation.
- Prompt: design one questionnaire each for SR-09, SR-11 and SR-15 as Word
  forms with clickable boxes, and add a note to every question that could be
  read two ways; then score the returned forms and replace the placeholder
  tests. Later: use the filled SR-06 handoff record to finish the SR-06 test,
  and fix the two README problems its runner reported.
- Output (PR #33): the questionnaires with the researcher guide and answer key,
  `docs/verification/ch14/user-studies/`, `docs/verification/ch14/sr06-handoff/`,
  four tests in `tests/test_spec_acceptance.py`, the shorter deselect list in
  `tests.yml`, and the new failure counts in the README, handover and
  traceability pages.
- Done by people, not delegated: Katherine Xing recruited the participants and
  ran the sessions; 12 participants answered; Henry Lin, who is not on the team,
  did the five handoff tasks.
- Corrected during the work: two extra SR-11 forms arrived late and were
  counted, so SR-11 has 12 participants instead of 10.
- Verification: full suite 347 passed and 1 failed (SR-01, which needs a real
  pilot).
- Reviewed by: Xichen Wang approved PR #33 on 2026-12-14.

## 2026-12-14 — Katherine Xing — Claude Code (model: Claude Opus 5.5)

- Purpose: close out the repository before the final report.
- Prompt: compare the repository with the Lab Manual, list what is missing, and
  fix the outdated pages, the README and this log, and add a user story map.
- Output: team, product and repository map in `README.md`;
  `docs/user-story-map.md`; as-built updates in `SPEC.md`, `docs/route-table.md`,
  `docs/context.md`, `docs/traceability.md`, `docs/deployment.md`,
  `docs/environment.md`, `docs/integration/inventory.md`,
  `docs/verification/ch14/README.md`, `docs/handover.md`, ADR-0004 and ADR-0005;
  the review evidence in the index below. One code comment was updated; no
  product behavior or test was changed.
- Assistant assumptions: the wording and grouping of the ten user stories are
  the assistant's draft from the UC.1 actions and `SPEC.md`. The team has to
  confirm them.
- Reviewed by: Xichen Wang, in the pull request that adds this entry.

## Chapter index (Chapter 13, task K4, 2026-12-06; updated 2026-12-14)

The entries above stay in date order. Only the reviewer line of eight entries was
completed afterwards, on 2026-12-14 (see below). This index lists them
by chapter. Each row takes its facts from the entry it points to: the date,
tool, output and reviewer are copied as recorded, not reconstructed. "Line" is
the entry's heading line in this file. New entries go above this index.

Reviewer column:
- **Self**: Katherine Xing reviewed a generation she also ran. Lab Manual p.20
  asks for a reviewer who did not run the generation, so these entries have no
  independent review.
- **Also read by Xichen Wang**: Xichen read the work at the time, next to
  Katherine Xing, and confirmed this on 2026-12-14. There is no written review.
- **PR #n**: the reviewer approved that pull request on GitHub. See "Reviews
  confirmed from GitHub" below.

Assumption column: **promoted** = an assumption or finding became a
requirement, SPEC text or model text; **rejected** = generated output was
removed or not adopted; **accepted** = kept as an assumption without changing
a requirement. "—" means the entry records none.

| # | Date | Ch | Tool and model | What was generated | Human reviewer (as recorded) | Assumptions and review outcome | Line |
|---|---|---|---|---|---|---|---|
| 1 | 2026-09-20 | 1 | Codex (model not recorded) | Repository scaffold, `README.md`, `docs/context.md` | Self | Accepted: unselected protocols and formats recorded as not yet specified. Rejected: unrequested functionality | 3 |
| 2 | 2026-09-20 | 1 | Codex (model not recorded) | ADR-0001 toolchain | Self | Accepted: LLM explains recommendations (later superseded by ADR-0002). Rejected: Docker now, hosted API, larger models | 12 |
| 3 | 2026-09-20 | 2 | Claude (model not recorded) | Walking-skeleton stubs, `app.py` | Self | Rejected: FastAPI/pydantic version, real filtering and ranking. Accepted: model as an internal component, package rename | 20 |
| 4 | 2026-10-04 | 3 | Claude Code (Opus 5.5) | Critique of `SPEC.md` (no generation apart from two doc edits) | Self | Promoted: 12 SPEC revisions. Rejected: `access_needs` default `false` | 29 |
| 5 | 2026-10-07 | 2, 3 | Claude (Opus 5.5) | Skeleton aligned to UC.1.1–UC.1.21; SPEC SR-13/SR-14 synced | Self | Accepted: driver-only actions left out of the skeleton | 51 |
| 6 | 2026-10-18 | 4 | Claude Code (Opus 5.5) | A1–A6 module signatures, `docs/traceability.md` | Self; also read by Xichen Wang | Accepted: parameter types, to be confirmed in Ch 7 | 61 |
| 7 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | One test per FR 1.4.1–1.4.6 | Self; also read by Xichen Wang | Promoted: three-role matrix (SR-03), current-time and capacity text in Innoslate. Accepted: record shapes | 70 |
| 8 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | A5 body | Self; also read by Xichen Wang | — | 80 |
| 9 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | A6 body | Self; also read by Xichen Wang | Accepted: A5 role and operation names | 88 |
| 10 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | A3 body | Self; also read by Xichen Wang | Accepted: `score`, `walking_time_minutes`, `ranking_basis` fields | 96 |
| 11 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | A3 fix for zero eligible areas | Self; also read by Xichen Wang | — (test coverage gap) | 104 |
| 12 | 2026-10-18 | 5 | Claude Code (Opus 5.5) | Fixes from PR #4 review (A5, A6, 1.4.4 test, traceability) | Self; also read by Xichen Wang | Rejected: in-memory store, identity in A5. Accepted: session scope fields, to be confirmed in Ch 7 | 112 |
| 13 | 2026-10-25 | 6 | Claude Code (Opus 5.5) | Entry-point enumeration, `docs/route-table.md` | Self; also read by Xichen Wang | Rejected: orphan `inputs` payload (team decision). Promoted: P2 decision (b) into report and route table | 130 |
| 14 | 2026-10-24 | 7 | Claude Code (Opus 5.5) | Added 1.4.1 and 1.4.3 test cases, `ch7-actual-results.md` | Self; also read by Xichen Wang | — | 121 |
| 15 | 2026-10-25 | 7 | Claude Code (Opus 5.5) | `contracts/api-v1.yaml`, stub generator, conformance test, ADR-0003 | Self; also read by Xichen Wang | Accepted: control shapes from test fixtures, to be checked against the model | 140 |
| 16 | 2026-10-28 | 8 | Claude Code (Opus 5.5) | Simulated X.C.2 feed, data access component, Qwen3 adapter, `live_model_check.py` | Xichen Wang (PR #6) | Eight assumptions listed for team confirmation; several were decided in entries 17 and 25 | 165 |
| 17 | 2026-11-01 | 8 | Claude Code (Opus 5.5) | Adapter rework from the team's Model Response Contract decisions | Xichen Wang (PR #6) | Promoted: contract decisions already in SPEC. Accepted: harder phrasings left untested | 261 |
| 18 | 2026-11-01 | 8 | Claude Code (Opus 5.5) | Draft rule table R-01–R-09, `test_rule_table.py` | Xichen Wang | Accepted and labeled: assumed permit zones, LOT-1 name, event closure | 315 |
| 19 | 2026-11-01 | 9 | Claude Code (Opus 5.5) | Lot mapping applied; C.1.4 component prompt filled | Xichen Wang | Recorded for team review: three Innoslate inconsistencies | 359 |
| 20 | 2026-11-01 | 9 | Claude Code (Opus 5.5) | C.1.4 eligibility filter and its tests (one generation) | Xichen Wang (PR #6) | Six specification defects logged in `docs/deviation-log.md` | 394 |
| 21 | 2026-11-01 | 9 | Claude Code (Opus 5.5) | C.1.4 corrections from deviation-log dispositions | Xichen Wang (PR #6) | Promoted: deviation-log rows 2, 3, 5. Accepted: rows 4, 6. Row 1 replaced by a real test | 416 |
| 22 | 2026-11-01 | 9 | Claude Code (Opus 5.5) | Check of a team member's five review points; adapter fix | Xichen Wang (PR #6) | Confirmed: process deviation (row 7), self-review, adapter defect | 440 |
| 23 | 2026-11-01 | 9 | ChatGPT web, separate session (GPT-6.1 Sol) | Independent C.1.4 tests, `test_eligibility_filter_independent.py` | Xichen Wang | — | 471 |
| 24 | 2026-11-03 | 9 | Claude Code (Opus 5.5) | A1.1–A1.3 modules, A1 body, CI split | Xichen Wang (PR #8) | Three assumptions for team confirmation (entry 25 resolves two) | 491 |
| 25 | 2026-11-03 | 9 | Claude Code (Opus 5.5) | Team decisions for the Innoslate baseline recorded in SPEC and code | Xichen Wang | Promoted: SR-07 owners, prefill result, no trip storage, C.1 2.3.1 limit | 529 |
| 26 | 2026-11-07 | 9 | ChatGPT (GPT-6.1 Sol) | Independent A1.1–A1.3 tests, `test_a1_modules_independent.py` | Xichen Wang | — | 621 |
| 27 | 2026-11-09 to 11-15 | 10 | Claude Code (Opus 5.5) | Stage timing, measurement and comparison scripts, adapter warm-up | Xichen Wang (PR #9) | Not delegated: the measured-vs-simulated explanation and decision | 638 |
| 28 | 2026-11-16 to 11-22 | 11, 12 | Claude Code (Opus 5.5) | Forecast spike and backtest, ALT-F2 in A2, ADR-0004, `docs/risks.md`, R-04 guardrail | Xichen Wang (PR #16) | Not delegated: T_c reading, weights and selection, risk ratings, Chronos license check | 667 |

Entries after Chapter 12, Chapter 13, Chapter 14 and the final report:

| # | Date | Work | Tool and model | Human reviewer (as recorded) | Line |
|---|---|---|---|---|---|
| 29 | 2026-11-03 | Browser page `web_app.py`, `web/index.html` (supplementary, PMC2 demo) | Claude Code (Opus 5.5) | Xichen Wang | 568 |
| 30 | 2026-11-07 | Walking-time table to CSV | Claude Code (Opus 5.5) | Xichen Wang | 603 |
| 31 | 2026-11-24 | A4 body | Claude Code (Opus 5.5) | Bochao Liang | 697 |
| 32 | 2026-11-26 | Acceptance tests replacing Ch 3 placeholders; SR-02, SR-05 records | Claude Code (Opus 5.5) | Xichen Wang | 716 |
| 33 | 2026-11-29 | Verification methods confirmed; README setup; SR-06 tasks | Claude Code (Opus 5.5) | Xichen Wang | 741 |
| 34 | 2026-12-05 to 12-06 | Chapter 13 K1–K6: inventory, devcontainer, integration run, this index, demo script, ADR-0005; review lists for B1–B5 and X1 | Claude Code (Opus 5.5) | Xichen Wang for K1–K4 (PRs #22–#25) and K5 (PR #27); Bochao Liang and Xichen Wang for K6 (PR #26) | 768 |
| 35 | 2026-12-07 to 12-09 | Chapter 14 K0–K6: task sheet, criteria commit, verification and NC-1 analysis, handover package, PR #29 review fixes and browser reruns, X3 questionnaire, X4 fixes (PRs #30, #31) | Claude Code (Opus 5.5) | Bochao Liang (PR #29); Xichen Wang (PRs #30, #31) | 828 |
| 36 | 2026-12-09 | User studies for SR-09, SR-11 and SR-15, the SR-06 handoff record, and their four tests (PR #33) | Claude Code (Opus 5.5) | Xichen Wang (PR #33) | 902 |
| 37 | 2026-12-14 | Repository close-out: README team and repository map, user story map, as-built updates, this index | Claude Code (Opus 5.5) | Xichen Wang (this pull request) | 927 |

### Reviews confirmed from GitHub

Eight entries did not record a completed review. On 2026-12-14 they were matched
to their pull requests by commit, and Katherine Xing confirmed that Xichen Wang
was the reviewer. Their reviewer lines were then completed. Each approval covers the
whole pull request. Only the PR #6 approval has a written comment; the other
three are approvals without one.

| Entries | Pull request | Approved by | Date (UTC) |
|---|---|---|---|
| 16, 17, 20, 21, 22 | PR #6 | Xichen Wang (`Lily03318`) | 2026-11-01 |
| 24 | PR #8 | Xichen Wang (`Lily03318`) | 2026-11-09 |
| 27 | PR #9 | Xichen Wang (`Lily03318`) | 2026-11-17 |
| 28 | PR #16 | Xichen Wang (`Lily03318`) | 2026-11-22 |

### Thin records by chapter

- **Chapters 1–3:** entries 1–5 are reviewed by Katherine Xing, who also ran the
  generations. Bochao Liang approved their pull requests (#1 to #3). The PR #3
  approval (2026-10-05) came before the commit for entry 5.
- **Chapters 4–7:** entries 6–15 are reviewed by Katherine Xing, who also ran the
  generations, and were read by Xichen Wang at the time. This corrects entries
  8–10, which say that no other team member reviewed them. Katherine Xing
  approved PRs #4 and #5 from a second account (`KKKathyXing`), so those two
  approvals are not independent reviews.
- **Chapters 1–2:** entries 1–3 do not record the model version.
- **Chapter 6:** one entry. `docs/route-table.md` was brought up to date with the
  final build on 2026-12-14.
- **Chapter 12:** no entry of its own; it shares entry 28 with Chapter 11.
