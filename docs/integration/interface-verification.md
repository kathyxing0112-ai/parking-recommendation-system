# Chapter 13 Interface Verification Record (K3)

Raw results of integrating UC.1 in the order of the integration sequence (B3,
V3 proposal) and verifying each interface INT-1 to INT-8
(`docs/integration/inventory.md`). The report table (X4) is built from this
record.

## Run

| Item | Value |
|---|---|
| Date | 2026-12-06 (05:58 UTC) |
| Build revision | `1ebfdc5`, no uncommitted changes |
| Machine | Apple M4, macOS, Python 3.13.9 |
| Model | Ollama 0.40.13, `qwen3:4b`, ID `359d7dd4bcda`, Q4_K_M, `127.0.0.1:11434` |
| Data | Simulated (seed 5151); no real data |
| Command | `python scripts/integration_k3.py --runs 30` |
| Raw output | `docs/integration/evidence/2026-12-06/`: `k3-results.json`, plus `s1-http/` and `s2-http/` (30 runs each: `runs.csv`, `stages.csv`, `summary.md`, `environment.json`) |

After this run, D-03 was fixed in `a511544` (`web_app.py`, the chat-tab
note and `tests/test_web_app_api.py`). The timings below are from `1ebfdc5`.
The fix only adds a field check before the existing call, so the request path
is otherwise unchanged.

Model output is not written to disk (SR-04). For the live model cases the
record keeps the adapter status, missing fields and verdict only.

## Results by integration step

| Step | Added boundary | Tests run | Live checks | Result |
|---|---|---|---|---|
| 0 | Stub baseline | 15 passed (`test_interface_contract.py`) | — | Pass |
| 1 | INT-2 C.1.1 adapter ↔ Qwen3 | 64 passed (`test_model_adapter.py`, `test_integration_containment.py`) | 6 live model cases: 5 as expected, 1 not (D-01). Model made unreachable: six-field form, all six fields requested | Pass, with D-01 contained by driver confirmation |
| 2 | INT-3, INT-4 data, X.C.2–X.C.4, A1 | 176 passed (data access, context, rule table, A1 modules, both C.1.4 suites, FR 1.4.1) | — | Pass |
| 3 | INT-5, INT-6 A2, forecast guard | 49 passed (A2, arrival window, R-04 guard, FR 1.4.2) | — | Pass |
| 4 | INT-7 A3 → A4 → driver interface | 3 passed (FR 1.4.3 ×2, FR 1.4.4) | `python app.py` with the live model reached UC.1.2, UC.1.14, UC.1.17 and UC.1.21, exit 0, 4.0 s | Pass |
| 5 | INT-1 REST API and front end | 9 passed (stage timing, HTTP harness) | 30 HTTP runs per scenario (below). Malformed request bodies: D-03 | Pass; D-03 found here and fixed in `a511544` |
| 6 | Seq #11–#16; INT-8 A5/A6 | 4 passed (FR 1.4.5, FR 1.4.6, SR-03, SR-04) | Seq #11–#16 ran in Step 4's CLI run | Pass at contract level; INT-8 not exercised |
| 7 | Clean machine | — | Codespaces run by a teammate (X2) | Not run here |

### Timing and volume (Step 5)

30 sequential requests per scenario through `POST /api/interpret` and
`POST /api/confirm` on loopback HTTP (`scripts/measure_uc1.py --http`).
Scenario 1 sends a driver message to the model; Scenario 2 uses the six-field
form. Medians and maxima in ms; "warm" leaves out run 1.

| Stage (interface) | S1 median | S1 p95 | S1 max | S2 median | S2 max |
|---|---|---|---|---|---|
| `C.1.1.model_call` (INT-2) | 2229.0 | 2414.7 | 2728.3 | — | — |
| `C.1.1.contract_check` (INT-2) | 0.11 | 0.15 | 0.22 | — | — |
| `X.C.2.availability` (INT-3) | 19.6 | 20.5 | 51.4 | 8.2 | 27.6 |
| `X.C.3.context` (INT-4) | 0.52 | 0.63 | 1.28 | 0.14 | 0.23 |
| `X.C.4.rules` (INT-4) | 0.15 | 0.18 | 0.98 | 0.04 | 0.08 |
| `C.2.estimate` (INT-5), warm | 2.75 | 3.90 | 3.91 | 0.85 | — |
| `C.0.forecast_guard` (INT-6) | 0.05 | 0.09 | 0.11 | 0.01 | 0.04 |
| `C.3.rank`, `C.4.present` (INT-7) | 0.05, 0.02 | 0.07, 0.02 | 0.07, 0.02 | 0.01, 0.01 | 0.04, 0.01 |
| `HTTP.interpret_round_trip` (INT-1) | 2229.8 | 2415.9 | 2729.1 | — | — |
| `HTTP.confirm_round_trip` (INT-1), warm | 26.2 | 27.4 | 28.3 | — | — |
| `HTTP.confirm_round_trip` (INT-1), all runs | 26.2 | 28.3 | 1008.3 | 10.2 | 1223.8 |

- In Scenario 1, 21 of 30 runs were confirmed as the model returned them. 9
  came back `incomplete` and went to the form, as the adapter requires. The
  Chapter 10 rates were 13 of 50 and 20 of 50 on the same request set.
- The run-1 maximum (about 1 s) is the forecast model loading on the first
  confirm. `web_app.py` loads it at startup, but the measurement harness does
  not, so this is a harness effect, not what a driver meets. Even so, it is
  under the SR-13 limit of 5 s.
- Volume means 30 sequential requests. Concurrent requests were not tested:
  `web_app.py` lets one request at a time reach the data store
  (`STORE_LOCK`).
- These are service and HTTP times. Browser display time on this build was
  not measured (open for K7).

## Verification by interface

① format, type and unit against the contract · ② behavior on errors and
missing data · ③ timing and volume · ④ who validates, retries and reports.
No component retries; every failure is reported to the next layer or to the
driver.

| ID | Contract / I² location | ① Format | ② Errors and missing data | ③ Timing | ④ Ownership | Result |
|---|---|---|---|---|---|---|
| INT-1 | No REST contract. Payloads follow `api-v1.yaml` E-01 and SPEC Data Contract §5. I²: *Driver Interaction* | Front end sends the six fields; A1.1 re-validates them on confirm | Invalid JSON → 400. Invalid confirmed values → `invalid_trip_request`, no options. Valid JSON missing `message` / `trip_request`, or of the wrong type → connection closed with no response (D-03) | Confirm 26.2 ms median warm (S1), 30 runs | `web_app.py` checks the body (JSON, and since `a511544` the field and its type); A1.1 validates the trip; the page shows the error | Pass; D-03 fixed after the run |
| INT-2 ★ | SPEC Model Response Contract, `docs/model-adapter.md`. I/O 308673 / 308674; no I² conduit | Adapter checks the six fields, types, supported values and times (55 cases in `test_model_adapter.py`) | Unreachable model → six-field form (live). Malformed, truncated, slow → form (tests). Well-formed but wrong → see next section | Model call 2229 ms median, 2728 ms max (30 runs, warm) | C.1.1 adapter validates; no retry; failure → six-field form; driver confirms at UC.1.3 | Pass; D-01 contained by layer 2 |
| INT-3 | `api-v1.yaml` E-03 `SensorEvent`, E-07; SPEC §1, §3. I²: *Parking Availability Data Interface* | Data access and schema tests | Stale at > 120 s (119/120/121 s cases), bad records rejected, interrupted feed (tests) | 19.6 ms median (S1), 30 runs | C.1.2 reads; C.1.3 marks stale and rejects; A4 labels stale | Pass |
| INT-4 | `api-v1.yaml` E-04, E-12; SPEC §4. I²: *Context Data Interface*, *Parking Policy Interface* | Rule-table shape test; walking times only indirectly | No confirmed rule → lot excluded; unsupported destination → missing / invalid | Context 0.52 ms, rules 0.15 ms median | X.C.3 / X.C.4 tables are read as is; C.1.4 applies rules | Pass |
| INT-5 | `api-v1.yaml` I-01–I-05 | Contract conformance test | A2 receives no stale input (tests) | Estimate 2.75 ms median warm | A1 hands validated data to A2 | Pass |
| INT-6 | `api-v1.yaml` I-06, I-07; guard has no contract entry (stage `C.0.forecast_guard`). I²: C.2 ↔ C.3, C.2 ↔ C.4 | R-04 guard tests | Unsupported or stale forecast withheld; A3 ranks by walking time; A4 shows "No forecast" (22 tests, 2 on the assembled flow) | Guard 0.05 ms median | C.0 guard checks; A3 falls back; A4 labels | Pass |
| INT-7 | `api-v1.yaml` I-08. I²: C.3 ↔ C.4, *Driver Interaction* | FR 1.4.3, 1.4.4 | No eligible option → no-option message; one option → one card (tests) | Rank 0.05 ms, present 0.02 ms median | A3 orders; A4 presents with explanation and advisory notice | Pass |
| INT-8 | `api-v1.yaml` I-09–I-12. I²: C.1/C.4/C.6 ↔ C.5, C.1/C.4 ↔ C.6 | Contract conformance test | Role matrix and expiry checks on synthetic records (FR 1.4.5, 1.4.6, SR-03, SR-04) | Not measured | A5 authorizes, A6 selects for disposition | Contract level only; **not exercised**: no product code calls A5 or A6, because no trip record is stored |

## Well-formed but wrong model output

`tests/test_integration_containment.py` (9 tests) sends replies that are valid
JSON with all six fields but the wrong content. Everything after the fake
transport is the real assembled product. All 9 pass.

| Wrong reply | Caught by | What the driver gets |
|---|---|---|
| Destination not in the pilot table (Bailey Hall) | Layer 1: adapter value check | `incomplete`, `destination` missing; driver fills it in |
| Arrival more than 72 h ahead | Layer 1 | `incomplete`, `arrival_time` missing |
| `access_needs` "yes" or 1 | Layer 1 | `incomplete`, `access_needs` missing |
| Another supported building (Upson Hall for Duffield Hall) | Layer 2: driver confirmation at UC.1.3 | The values to confirm, no recommendation. After correction, the recommendation uses Duffield Hall walking times |
| `access_needs` false when the driver asked for an accessible space | Layer 2 | The values to confirm, no recommendation. After correction, the trip uses `access_needs` true |
| The driver edits the form to an invalid value (unsupported destination, `access_needs` "yes", departure not after arrival) | Re-validation in A1.1 on confirm | `invalid_trip_request`, no options |

In the live run, the model did produce a well-formed but wrong reply on its
own (D-01): it filled in an arrival time for "I need parking near Gates Hall
soon". Code cannot catch this, because the value is valid. It reaches the
driver as a value to confirm (layer 2).

Containment path: Chapter 3 SPEC (Model Response Contract, Data Contract §5)
→ Chapter 8 adapter value checks → UC.1.3 driver confirmation → A1.1
re-validation → Chapter 12 forecast guard for A2 output. C.1.4's two Chapter 9
guards (non-Boolean `access_needs`, departure not after arrival) also return
an empty set if such a trip ever reaches it. In this build, A1.1 stops it
first.

## Not covered by this record

- INT-8 timing and volume: A5 and A6 have no caller (see above).
- Browser display timing on this build (SR-13 display evidence): open for K7.
  The last measurement was at `e89e9e1`.
- Concurrent requests.
- The clean-machine run (Step 7, X2).
- The deployment architecture of Codespaces (amd64). The Docker pre-check of
  `.devcontainer` ran on arm64 (PR #23).
