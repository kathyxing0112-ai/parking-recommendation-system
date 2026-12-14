# ADR-0005: Divergence Between the Innoslate Model and the Integrated Build

## Status

Accepted (PR #26, merged 2026-12-07). Bochao Liang updated the model on
2026-12-07 for items 1–4, 6, 7 and 10. See "Current status" below.

Revised 2026-12-07 after Bochao Liang's review in PR #26, checked against the
2026-12-07 export: item 6 now names the INT-8 action CH13.B3.6b, item 8 cites
PR #20, and item 9 is reconciled.

## Context

Chapter 13 integrated UC.1 end to end (`docs/integration/`). Some decisions made
while building it changed the system, and the model was not always updated
afterwards. This record lists every known place where the model and the
build disagree, so that a reader can tell which one to trust.

- **Model baseline:** Innoslate export `5151 Team Project (9).xml`, saved
  2026-12-05 23:50. Entity IDs below are from that export. Items 6, 8 and 9
  were rechecked against `5151 Team Project (10).xml`, created 2026-12-07
  20:21 UTC. The other entities cited keep their IDs and names there, except
  that CH13.B3.6 (325140) is renamed "CLI selection and recheck". 326067,
  326068 and 326074 appear only in the 2026-12-07 export.
- **Build baseline:** branch `ch13-k3-integration` at `6fa0b7e` (main
  `4be1cda` plus the K3 integration commits, PR #25).
- **Sources:** ADR-0002 to ADR-0004, `docs/deviation-log.md`, `docs/risks.md`,
  `docs/trip-record-data.md`, `docs/integration/defects.md`, and column K of
  the B2 consolidated traceability draft.

## Decision

For each item below, the build is the reference, and the model is updated to
match. The exceptions are item 5 (I-05) and item 8 (DEC.1), which stay open
by team decision and are recorded here rather than resolved.

A change to a flow's fields still starts in the model and then in
`contracts/api-v1.yaml` (ADR-0003). This ADR does not edit the contract.

## Current status

Checked against the final Innoslate export of 2026-12-14
(`5151 Team Project (11).xml`).

| Item | Status | Where the model now says it |
|---|---|---|
| 1. A2 direct reads | Reconciled | A2 (264229) |
| 2. DEC.2 decided | Reconciled | DEC.2 (319067), ALT-F2 (319072), ALT-F2.1 (319077) |
| 3. Forecast guard | Reconciled | C.0 (183860) |
| 4. Recommendation fields | Model reconciled. `ParkingRecommendation` in `contracts/api-v1.yaml` still lists only the four required fields: **open** | E-21 (222138) |
| 5. SR-15 eligibility basis | **Open** by team decision | I-05 (264257) states the missing field |
| 6. A5 and A6 without a caller | Reconciled | A6 (264237) |
| 7. Driver REST interface | Model reconciled. The REST API has no separate contract: **open** | Driver Interaction (183884) |
| 8. Hosting | **Open** by team decision. The ALT.1 text is refreshed when DEC.1 is decided | DEC.1 (289322), ALT.1 (289324) |
| 9. INT-2 conduit | Reconciled | 326067 |
| 10. Value the driver did not state | Reconciled, accepted residual risk | C.1.1 (281092) |

## Divergences found in Chapter 13

The tables below are the Chapter 13 record. "Stale entities" describes the
model before the 2026-12-07 update.

### 1. A2 reads history and context directly (ADR-0004)

| | |
|---|---|
| Changed | A2 reads occupancy history through `parking_data_access` and calendar, event and weather data through `contextual_information_sources`. It does not take them only from A1's validated outputs. The A2 signature is unchanged. |
| Why | The forecast model needs features for each grid lead time, not only for the arrival time (ADR-0004, "Deviation from the Chapter 4 ICOMs"). |
| Stale entities | A2 Estimate Arrival Time Availability (264229): no description. Validated Context Information (264255) and Validated Parking Data (264253) are the model's only data inputs to A2. Conduit Parking Information Subsystem / Availability Forecasting Subsystem (280645). |
| Proposed model update | Add an A2 description stating the direct reads and naming ADR-0004. No new I/O. |

### 2. DEC.2 has been decided and implemented

| | |
|---|---|
| Changed | ALT-F2 with T_c = 180 min was accepted, merged in PR #16 (`9bc07c3`), and verified once on the Weeks 13–15 holdout (ADR-0004). Between 120 and 180 min the build interpolates from the model toward the baseline. |
| Why | Ch 11 trade study and team decision of 2026-11-22. |
| Stale entities | DEC.2 C.2 Availability Forecasting Architecture Selection (319067) still says ALT-F2 is preferred "pending team confirmation". ALT-F2 (319072) says the holdout "is reserved". ALT-F2.1 Lead-Time Router (319077) does not mention the 120–180 min interpolation. |
| Proposed model update | Mark DEC.2 as decided (ALT-F2, T_c 180 min), and link ADR-0004 and the holdout results. Add the interpolation to ALT-F2.1. |

### 3. The R-04 forecast guard has no function entity

| | |
|---|---|
| Changed | `smart_parking_service.guard_forecasts` (stage `C.0.forecast_guard`) runs between A2 and A3 and withholds any estimate that does not match the lot, the trip, the observation and the 0–72 h window (`docs/risks.md`). |
| Why | R-04 guardrail, added 2026-11-22. |
| Stale entities | R-04 (319088) describes the guard, and CH13.B3.3 (325137) uses it. No action and no asset represents it: C.0 (183860) has no description, and the A2 → A3/A4 flows show no check between them. |
| Proposed model update | Add a C.0 description naming the guard and R-04. A new action is not proposed, because the guard adds no flow; it only withholds part of Arrival-Time Availability Estimates (264258). |

### 4. Recommendations carry more fields than E-21 lists

| | |
|---|---|
| Changed | Each recommendation the build returns has `rank`, `role`, `available_spaces`, `walking_time_minutes`, `ranking_basis` and `forecast` (estimate, 80% interval, lead time, method, `long_range`), as well as the four fields in the model. |
| Why | The arrival card shows the forecast and its interval (PR #21, SR-14), and the explanation needs the ranking basis (SR-15). |
| Stale entities | Ranked Parking Recommendations E-21 (222138) lists `lot_id`, `explanation`, a stale flag and `last_observed_at`, plus `trip_summary` and `advisory_notice`. `ParkingRecommendation` in `contracts/api-v1.yaml` requires the same four item fields and does not forbid others. |
| Proposed model update | Add the per-option fields to the E-21 description. Then update `ParkingRecommendation` in the contract, in that order (ADR-0003). |

### 5. SR-15 eligibility basis has no field (open, unchanged)

| | |
|---|---|
| Changed | Nothing since ADR-0003. I-05 still carries only `lot_id`. The A4 explanation states the trip's declared eligibility ("LOT-1 is eligible for permit_O"), not which rule matched. |
| Why | No field was defined in the model, and the contract does not invent one. |
| Stale entities | Eligible Parking Areas I-05 (264257), which already says it has no eligibility-basis field. SR-15 Recommendation Explanation (227511). |
| Proposed model update | None this round. Kept open. Whether the declared class is enough for SR-15 is a team decision. |

### 6. No trip record is stored, so A5 and A6 have no caller

| | |
|---|---|
| Changed | The pilot stores no trip records (team decision 2026-11-03). A6 lists records authorized for deletion and deletes nothing itself. Nothing in the product calls A5 or A6. INT-8 was checked at contract level only and is marked not exercised (`docs/integration/interface-verification.md`). |
| Why | `docs/trip-record-data.md`; SR-04. |
| Stale entities | A6 Apply Personal Data Retention Rules (264237): its description is the A1.3 text ("Data freshness is calculated relative to the request submission time…"), copied by mistake. INT-8 is already marked in the model: CH13.B3.6b INT-8 not exercised, contract-level only (326068), performed by C.5 and C.6, generates CH13.B3.IO.8 INT-8 scope record (326074). CH13.B3.6 (325140) is the CLI selection and recheck action and needs no change. SYS.2 (230526) and Personal Record Disposition Result (264274) already describe the no-storage pilot and need no change. |
| Proposed model update | Replace the A6 description with what A6 does. |

### 7. The Driver Interaction is a loopback REST API and a browser page

| | |
|---|---|
| Changed | `web_app.py` serves `/api/interpret`, `/api/confirm`, `/api/options` and `/api/live` on 127.0.0.1, and `web/index.html` is the driver page. Since `a511544`, a body without `message` or `trip_request`, or with the wrong type, gets HTTP 400 (D-03). The live status page (`/api/live`) is supplementary and outside UC.1. |
| Why | Browser front end added after Chapter 9 (`docs/route-table.md`, E6 and E7). The REST API has no contract, so its error responses were defined in code during K3. |
| Stale entities | Driver Interaction conduit (183884) and 1.3.2 Driver Interaction (264641) have no description of how the interface is realized. CH13.B3.5 (325139) names the routes but is a working-draft action, not the interface. |
| Proposed model update | Add a Driver Interaction description: loopback REST API and browser page, the four routes, 400 for a malformed request, and the live status view marked supplementary. |

### 8. DEC.1 is still open, and ALT.1 describes an older build (open)

| | |
|---|---|
| Changed | The build is the local single-machine form (ALT.1). Since 2026-11-29 (A4, PR #20, which closed issue #14), `smart_parking_service` calls A1 to A4 in order. X.C.5 Cloud and Network Infrastructure is a placeholder package with no caller. |
| Why | Hosting beyond the local pilot was not in the Chapter 13 scope. |
| Stale entities | DEC.1 Pilot Physical Architecture Selection (289322): Open, which is still correct. ALT.1 Local Single-Machine Architecture (289324) says the walking-skeleton service "is not fully wired through the contract functions", which is no longer true. X.C.5 (183864): no description. |
| Proposed model update | Keep DEC.1 open. Update the ALT.1 sentence on wiring. |

### 9. INT-2 conduit (reconciled 2026-12-07)

Moved to "Already reconciled" below. The number is kept so that references to
items 6, 8 and 10 stay valid.

### 10. The model may fill in a value the driver did not state (D-01)

| | |
|---|---|
| Changed | Not a code change. In K3, Qwen3 filled in an arrival time for "I need parking near Gates Hall soon". The value was valid, so the adapter accepted it. The team accepted this as a residual risk, contained by the driver confirmation at UC.1.3, and the chat page now asks for both times (`a511544`). |
| Why | `docs/integration/defects.md`, D-01. |
| Stale entities | C.1.1 Trip Request Interpretation Module (281092): no description of the two containment layers (adapter value checks, then driver confirmation). The Model Response Contract is in `SPEC.md`, not in the model. |
| Proposed model update | Add a C.1.1 description naming both layers and D-01 as an accepted residual risk. |

## Already reconciled (no action)

These decisions changed the build earlier, and the model was updated at the time.
Listed so that the record is complete.

| Decision | Model entity (2026-12-05 export unless stated) |
|---|---|
| ADR-0002: Qwen3 only interprets the trip request | C.1.1.1 Local Language Model Runtime (311212) |
| ADR-0003: E-01 is an object with `message` and `submitted_at` | Trip Information and Parking Request (222121) |
| ADR-0003: E-21 carries `trip_summary` and `advisory_notice` | Ranked Parking Recommendations (222138) |
| Deviation log rows 2 and 3: invalid interval or non-Boolean `access_needs` → no areas | DO-04 Eligible Parking Area Output (287347) |
| Deviation log row 5: equal start and end time is an invalid rule window | Parking Policy Constraints (222137) |
| Item 9, K0 decision: INT-2 (C.1.1 adapter ↔ Qwen3) integrated first. Added after the 2026-12-05 export, present in the 2026-12-07 export | INT-2 Local Model Inference Interface conduit (326067): connects C.1.1 (281092) and C.1.1.1 (311212), transfers Model inference request (308673) and response (308674) |

## Repository documents that describe an older build

These files are kept as the record of their chapter. A dated note at the top of
each now points to this ADR. They were not rewritten.

- `docs/walking-skeleton.md` says UC.1.12 has no forecast and A4 has no body.
  Both have since been implemented (A2 in PR #16, A4 in PR #20).
- `docs/route-table.md` lists E6 (the browser page) as reaching A1 and A3. It
  reaches A1 to A4 through E3. Its "As-built status" section, added
  2026-12-14, lists every row that changed.

## Consequences

- The model and the build agree on items 1–3, 6, 9 and 10. For items 4, 5, 7
  and 8, use "Current status" above.
- B2 column K should cite this ADR for the C.0 row (items 3 and 7) and the A6
  row (item 6), as its draft notes already ask.
- Items 5 and 8, the contract schema in item 4 and the REST contract in item 7
  remain open for a later version.

## What Would Change This Decision

A team review that keeps the model as the reference for any item. That item
then becomes a code change, and its tests have to pass again before merging.
