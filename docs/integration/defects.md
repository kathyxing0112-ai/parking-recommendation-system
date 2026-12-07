# Chapter 13 Integration Defects (K3)

Defects found while integrating and verifying UC.1. The class column is the
author's proposal for the X5 root-cause analysis (code / interface
specification / requirements); the team confirms it there.

| ID | Found | Interface / step | What happened | Proposed class | Status |
|---|---|---|---|---|---|
| D-01 | 2026-12-06, K3 run at `1ebfdc5` | INT-2, Step 1 | Live `qwen3:4b` filled in an `arrival_time` for "I need parking near Gates Hall soon". The Model Response Contract says a value the driver did not state is `null`. The adapter accepted the value because it is valid. The same case gave the expected result on 2026-11-01 (6 of 6), so the model's behavior varies between runs. | Interface specification: the contract depends on the model obeying "null when not stated", and no check can confirm that | Accepted by the team as a residual risk, contained at UC.1.3: the driver sees the invented time on the confirmation step and can correct it. The chat tab now says that arrival and departure times are required and asks the driver to check every value before confirming (`a511544`) |
| D-02 | 2026-12-06, Docker pre-check of `.devcontainer` | Build (Step 7 preparation) | `apt-get update` fails in `devcontainers/python:1-3.13-bookworm` (expired Yarn repository key). The setup command chained `pip install` after it, so no dependency was installed. | Code (build configuration) | Fixed in PR #23: setup is now `pip install` only. libgomp1 is already in the image |
| D-03 | 2026-12-06, K3 Step 5 | INT-1 | `POST /api/interpret` without `message`, or `POST /api/confirm` without `trip_request` or with a non-object `trip_request`, raises an unhandled exception in `web_app.py`. The connection closes with no response. Invalid JSON correctly gets 400. The product's own page always sends the right shape, so a driver does not meet this. | Interface specification: the REST API has no contract, so its error responses were never specified (INT-1 is outside `api-v1.yaml`) | Fixed in `a511544`: a missing or wrong-type field gets 400 with an error message. Covered by `tests/test_web_app_api.py` (7 tests) |
| D-04 | 2026-12-06, K5 demo walkthrough | INT-1 (front end) | When the chat reply leaves out a time, the page said "Arrival must be within the next 60 minutes, and both times on the same day." The rule since 2026-11-17 is an arrival no more than 72 hours ahead and a departure after the arrival, with no same-day limit (SPEC Data Contract §5). The backend applied the right rule; only the page text was out of date. | Code: the page text was not updated when the arrival window changed | Fixed on the K5 branch: the page now says "Arrival must be no more than 72 hours from now, and departure must be after arrival." Text only |

Not defects, recorded for context:

- 9 of 30 Scenario 1 requests came back `incomplete` and went to the form.
  This is the adapter working as specified, at a rate similar to Chapter 10.
- The roughly 1 s first confirm in the HTTP runs is the measurement harness
  not loading the forecast model at startup, which `web_app.py` does.
