# Chapter 14 success criteria (committed before any new result)

Lab Manual §14.2: a success criterion states, in advance, the conditions,
trials, statistic and threshold. This file holds the criteria for the eight
verification requirements (VRs) the team selected. It is committed **before**
any Chapter 14 verification run, so the commit time of this file is the
evidence that the criteria came first. Results go in
`docs/verification/ch14/`, in later commits.

Sources:

- Needs and VRs: B1 (Bochao Liang), "Task 9 – Candidate Needs and Verification
  Requirements (Draft)", based on the 2026-12-07 11:25 a.m. Innoslate export and
  `SPEC.md` at a48aeb6.
- Criteria and method rationale: X1 (Xichen Wang), "Team26_Ch14_X1_Updated",
  2026-12-07. Transcribed here without changing thresholds.
- Thresholds come from the acceptance criteria in `SPEC.md` (Week 4). Where
  X1 added trial counts or statistics that SPEC did not state, they are marked
  "added in X1".

## Selected needs and VRs

| Need | VR | Innoslate ID | Type | Method |
|---|---|---|---|---|
| SN-05 Reliable and Current Parking Information (250076) | SR-08 Parking Information Freshness | 227504 | Stakeholder requirement | Test + Analysis |
| SN-05 | 1.4.4 Present Parking Recommendations and Status | 264292 | System functional requirement | Test |
| SN-05 | NFR.2 Parking Display Freshness | 267041 | System non-functional requirement | Test |
| SN-05 | DO-07 Recommendation Display with Stale Flags | 287350 | System specification (design output) | Test |
| SN-08 Suitable Parking Recommendations (250080) | SR-14 Arrival-Time Availability Support | 227510 | Stakeholder requirement | Test + Analysis |
| SN-08 | 1.4.2 Estimate Arrival Time Availability | 264294 | System functional requirement | Test |
| SN-08 | NFR.1 Recommendation Response Suitability | 267040 | System non-functional requirement | Test with latency analysis |
| SN-08 | DO-05 Supported Arrival-Time Estimates | 287348 | System specification (design output) | Test + Analysis |

Statistical analyses: SR-08 (operating product, simulated feed) and SR-14
(modeling and simulation, registered holdout). NFR.1 adds a latency analysis
on the operating product.

## Common execution and evidence rules

Record the release commit, test script or fixture version, operating system,
Python and browser versions, model availability, simulated source and clock
configuration, request IDs, expected and observed results, and evidence paths.
Use confirmed structured inputs with Ollama offline for deterministic checks
unless stated otherwise; record any online-path checks separately. Use a local
single-user release build with no competing intentional load. Report all
attempted applicable cases; do not discard failures or substitute missing
trials. Mark unexecuted checks Not Run, and deviations Fail or partial
evidence as appropriate; never infer a full pass from an upstream test alone.

## SR-08 Parking Information Freshness (227504), SN-05, Test + Analysis

- **Conditions:** simulated nominal feed every 30 s, plus separate delayed and
  interrupted feed scenarios. Use source observation timestamps, not ingestion
  timestamps. Exercise the actual display refresh under qualifying feed
  conditions.
- **Trials:** the 250 agreed nominal-feed decisions; at least one delayed and
  one interrupted scenario; reuse the NFR.2 browser interval evidence.
- **Statistics:** fresh decisions / 250; one-sided exact 95% binomial lower
  bound (descriptive, assuming independent Bernoulli trials; added in X1);
  maximum display interval; count of stale observations shown as current.
- **Success criterion:** at least 238/250 decisions (≥ 95%) supported by
  observations aged ≤ 120 s; all qualifying display intervals ≤ 60 s; zero
  observations older than 120 s shown as current, including the delayed and
  interrupted cases. The confidence bound is not an additional pass threshold.

## 1.4.4 Present Parking Recommendations and Status (264292), SN-05, Test

- **Conditions:** presentation fixture with ranked options, one option, and no
  eligible option; a valid status-only recheck of an already selected lot.
  Compare against fixture output and the approved ranking and presentation
  rules; instrument forecast and ranking calls.
- **Trials:** one run per recommendation case (three) and one status-only
  recheck (four minimum); current and stale display evidence from DO-07.
- **Statistics:** count of cases matching the expected presentation; selected
  lot match; forecast and ranking call counts during the recheck.
- **Success criterion:** all cases show the correct ranked options, selected
  information, restrictions and availability status as applicable; the
  recheck returns validated updated status for the same selected lot with zero
  new forecast and ranking calls. Missing browser evidence is not a browser
  pass.

## NFR.2 Parking Display Freshness (267041), SN-05, Test

- **Conditions:** qualifying simulated feed updates every 30 s; active
  foreground browser current-status display on the frozen local build. Record
  source and visible display timestamps separately; a manual reload does not
  count as an automatic refresh.
- **Trials:** one continuous observation covering at least 10 consecutive
  scheduled refresh intervals (added in X1).
- **Statistics:** each interval, maximum interval, count within the limit;
  source interval recorded separately.
- **Success criterion:** every qualifying display refresh interval ≤ 60 s.
  Missing refresh events or too few observations cannot establish a pass;
  record observed failures or Not Run.

## DO-07 Recommendation Display with Stale Flags (287350), SN-05, Test

- **Conditions:** controlled clock; observations aged 119, 120 and 121 s;
  interrupted feed; missing or invalid timestamp, or unsupported data. Capture
  the actual driver-visible output.
- **Trials:** one case per age, plus one interruption and one unsupported or
  missing-timestamp case (five minimum).
- **Statistics:** count of correctly flagged options, last-observed and
  explanation fields, and unsupported availability claims.
- **Success criterion:** every recommended option shows an explanation, its
  stale status and its last-observed time (explicitly unavailable if absent).
  Age > 120 s must be stale; 119 and 120 s must not be flagged stale because
  of age alone. Invalid timestamps are never shown as current. Zero
  "reserved", "guaranteed" or unsupported availability claims.

## SR-14 Arrival-Time Availability Support (227510), SN-08, Test + Analysis

- **Conditions:** validity tests on the frozen build: eligible area, valid
  timestamp and age ≤ 120 s, positive capacity, confirmed rules, required
  features; reject future observed inputs and recheck freshness at display.
  Use the frozen ALT-F2 approach, T_c, and the original weeks 13–15 holdout
  artifacts only.
- **Trials:** at least one supported case and one per invalidity category;
  include 0 h, interpolation, cutoff and 72 h cases. The registered 61,740
  paired forecasts; the separate 100 preselected trips, 20 per lead-time band.
  **No new holdout execution.**
- **Statistics:** unsupported forecast count; lead-time and routing matches;
  registered all-day weighted MAE and coverage; suitability count; registered
  secondary coverage reported separately.
- **Success criterion:** no unsupported forecasts; the approved interpolation
  and baseline behavior and the SR-13 fallback; no future leakage. Registered
  primary MAE ≤ baseline MAE on identical cases; coverage 75–85% inclusive for
  the nominal 80% interval. Suitability ≥ 85/100 permitted primary options
  with a space at arrival. Secondary coverage shortfalls are reported without
  changing scope or thresholds.
- **Registration record:** the SR-14 criteria were written into `SPEC.md` at
  dfc3b76 (2026-11-22 01:20:58 −05:00). The holdout forecasts were frozen at
  92303d0 (01:22:59), and the evaluation scope and metrics at d0dbe52
  (18:36:23), both before the single holdout result at dc69b21 (18:36:57).
  92303d0 freezes *what* was predicted; d0dbe52 fixes *how* it is scored.
  Both precede the result.

## 1.4.2 Estimate Arrival Time Availability (264294), SN-08, Test

- **Conditions:** two-lot fixture at the forecast module boundary, with one
  eligible supported lot and one unsupported lot; vary the invalidity and
  check the output validity status.
- **Trials:** one two-lot run, plus one run per unsupported-input category
  shared with SR-14 (record the actual total).
- **Statistics:** count of supported estimates correctly generated,
  unsupported lots correctly identified, and unsupported numerical outputs.
- **Success criterion:** every supported eligible fixture lot receives its
  expected estimate; every invalid or unsupported lot is identified and
  receives no numerical forecast. Compare against predetermined fixture
  values, not observed results.

## NFR.1 Recommendation Response Suitability (267040), SN-08, Test with latency analysis

- **Conditions:** 30 valid local browser requests, each with at least two
  eligible areas. Start when the complete confirmed request is received; stop
  when the primary and backup are both visible. Record warm-up, model state,
  browser and machine. Natural-language capture before confirmation is not
  included.
- **Trials:** 30 applicable timed requests; keep every timing and timeout.
- **Statistics:** median, nearest-rank p95 (29th of 30 sorted values),
  maximum, count ≤ 5 s; one-sided exact 95% binomial lower bound (descriptive
  only; added in X1).
- **Success criterion:** 30/30 applicable requests display both correct
  recommendations within 5 s; maximum ≤ 5 s. A missing result or timeout is a
  failure, not an excluded request. Service timing alone is not enough.

## DO-05 Supported Arrival-Time Estimates (287348), SN-08, Test + Analysis

- **Conditions:** supported and unsupported eligible lots; stale observation,
  invalid timestamp, non-positive capacity, missing features and invalid
  interval cases. Check the module output and the delivered display; reuse the
  registered SR-14 coverage analysis.
- **Trials:** at least one supported case and one per listed invalidity
  category; the shared SR-14 / 1.4.2 fixtures and the existing 61,740 paired
  holdout forecasts.
- **Statistics:** count of invalid intervals, unsupported numerical
  estimates and display inconsistencies; nominal interval level and registered
  primary coverage.
- **Success criterion:** every supported estimate has a nominal 80% interval
  and 0 ≤ lower ≤ estimate ≤ upper ≤ capacity. Zero numerical estimates for
  unsupported areas; the displayed output agrees with the validity status.
  The registered 75–85% coverage criterion is reported under SR-14 with its
  secondary gaps; empirical coverage does not replace the structural interval
  checks.

## Non-conformance rule

A VR that misses its criterion is recorded as a non-conformance with a
disposition (accept, fix, or defer). Neither the requirement nor the
criterion is changed after a result is known (Lab Manual p.196 FAQ).
