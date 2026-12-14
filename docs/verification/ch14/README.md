# Chapter 14 verification results (K2, K3)

Criteria: [`../ch14-success-criteria.md`](../ch14-success-criteria.md),
committed at 5f6fc78 (2026-12-07 18:36:52 −05:00), before any run below.

| Item | Value |
|---|---|
| Release commit under test | 5f6fc78 (main at 7d93bee + the criteria file; no product code changed) |
| Run | 2026-12-07, 18:37–18:44 −05:00 (first run); browser reruns 22:38–22:45 −05:00 after the PR #29 review |
| Machine | Apple M4, 16 GB, macOS 26.7.3 |
| Python | 3.13.9 |
| Browser | Chromium 156 (Claude desktop app browser pane), page `http://localhost:8000` |
| Model | Ollama with `qwen3:4b` loaded (100% GPU). The checks below use confirmed structured input, so the model is not on their path. |
| Data | Simulated only (seed 5151). Holdout weeks 13–15 **not rerun**. |

Files in this folder:

| File | What it holds |
|---|---|
| `results.json` | Counts per VR from `scripts/ch14_verification.py` (SR-08, DO-07, 1.4.4, 1.4.2/DO-05 cases, SR-14 registered record, NFR.1, NFR.2) |
| `results-replay.json` | Output of a replay run of the same script; it never overwrites `results.json`. Each VR entry names its source commit and collection time |
| `expected/1_4_2_expected.json` | Predetermined 1.4.2 estimate for the supported fixture lot, from `scripts/ch14_expected_1_4_2.py` (committed at c76b415, before the comparison) |
| `evidence.json` | Source commit and collection time of each browser evidence file |
| `nfr1_display_attempt1.csv` | First NFR.1 attempt, 30 browser runs. Insufficient evidence: the expected and shown primary and backup lots were not recorded, and the browser pane was not on screen |
| `nfr1_display.csv` | NFR.1 rerun used for the verdict: 30 browser runs with the expected and shown primary and backup lots |
| `nfr2_refresh.csv` | NFR.2 rerun used for the verdict: response time and display time of each automatic refresh |
| `nfr2_refresh_attempt2.csv` | Second NFR.2 attempt, interrupted. Insufficient evidence: 9 intervals before the page was hidden |
| `nfr2_refresh_attempt1.csv` | First NFR.2 attempt. Insufficient evidence: only `/api/live` response times were logged, not the time the page showed the new status |
| `../../../scripts/ch14_nfr1_oracle.py`, `../../../scripts/ch14_browser_loggers.js` | Expected-pair process for NFR.1 and the browser loggers for NFR.1 and NFR.2 (committed at 532f12e, before the rerun; logger fix with the rerun) |
| `pytest-summary.txt`, `pytest-junit.xml` | Full test suite on the release commit |

Reproduce: `python -m pytest tests/ -q`, then `python scripts/ch14_verification.py`.
It writes `results-replay.json` and reads the browser CSV files; the browser
timings come from `scripts/measure_display.js` and a logger on the live page.
For the browser checks, run `scripts/ch14_nfr1_oracle.py` next to `web_app.py`
and paste `scripts/ch14_browser_loggers.js` into the page console.
`--record` writes the verification record `results.json` instead.

## Test suite

`python -m pytest tests/`: **339 passed, 5 failed.** The five failures are the
placeholders SR-01, SR-06, SR-09 (user part), SR-11 and SR-15 (user part).
None of them is one of the eight VRs.

**Since then:** the SR-06 handoff and the SR-09, SR-11 and SR-15 user studies
were run on 2026-12-09 and merged in PR #33. On main at `591c095` the suite
gives **347 passed, 1 failed**. Only SR-01 is left, because it needs a real
pilot. Records: [`user-studies/`](user-studies/README.md) and
[`sr06-handoff/`](sr06-handoff/README.md).

## Defects found during verification

| Found by | Defect | Fix | Check |
|---|---|---|---|
| B. Liang, independent Windows run (PR #29 review) | On a clean Windows checkout with `core.autocrlf=true`, Git converts the LightGBM model files to CRLF line endings, and LightGBM 4.7.0 fails with `Model format error`. Reproduced on macOS by converting `short_q10.txt` to CRLF. | `.gitattributes` keeps `estimate_arrival_time_availability/model/*.txt` unconverted (c76b415). | Clean Windows checkout to be repeated by B. Liang. |

## Results against the criteria

| VR | Method | Activity | Result | Criterion | Verdict |
|---|---|---|---|---|---|
| SR-08 | Test + Analysis (operating product, simulated feed) | 250 nominal decisions; 60 s and 150 s delayed feeds (20 each); interrupted feed (4 decisions); NFR.2 display refresh intervals (rerun) | **250/250** fresh (1.000); one-sided 95% lower bound 0.988 (descriptive). Oldest nominal observation 29 s. 60 s delay: all current. 150 s delay: all stale. Interruption: current, current, stale, stale (0, 90, 121, 600 s). **0** stale observations shown as current. Display intervals (NFR.2 rerun): 10, max 30.02 s. | ≥ 238/250; all display intervals ≤ 60 s; 0 stale shown as current | **Pass** |
| 1.4.4 | Test | Presentation fixture: 2 options, 1 option, 0 options; status-only recheck through the service with forecast and ranking calls counted | 3/3 presentation cases match the expected order, with status, last-observed time, explanation and advisory. Recheck: same lot (LOT-1), 200 observations all from LOT-1, newest 22.4 s old (within the 120 s limit; see the note below the table), **0** forecast calls, **0** ranking calls. | All cases correct; recheck same lot, validated, 0 forecast/ranking calls; no browser pass without browser evidence | **Pass (service / CLI).** Browser recheck: **Not Run**, because the page has no recheck control. |
| NFR.2 | Test | Live page in front 22:38–22:43, no manual reload. For each automatic refresh, the time the response arrived and the time the new status was painted were logged separately (`scripts/ch14_browser_loggers.js`) | 11 refreshes, **10 display intervals**, 29.99–30.02 s, max **30.02 s**; 10/10 ≤ 60 s. Each new status painted within 20 ms of its response. Earlier attempts: see "Browser attempts". | Every interval ≤ 60 s, ≥ 10 intervals | **Pass** |
| DO-07 | Test | Observation ages 119, 120, 121 s; interrupted feed (121 s); invalid timestamp on LOT-1; page template inspected | 119 s and 120 s: 2/2 options current. 121 s and interrupted: 2/2 stale. Every option has an explanation and a last-observed time. Invalid timestamp: LOT-1 marked stale and not returned. **0** "reserved"/"guaranteed" claims in explanations. The advisory says spaces are *not* reserved or guaranteed. Page template puts "Data is out of date." next to the update time. | All five cases flagged correctly; 0 claims; driver-visible output captured | **Pass on module output and page template.** A browser capture of a stale card was **Not Run**: the live feed is always fresh, so no stale card appears on the page. |
| SR-14 | Test + Analysis (modeling and simulation) | Validity tests (`test_SN08_SR14`, R-04 guard tests); registered single holdout (dc69b21) | Validity tests pass. Holdout, weighted all day: MAE **6.26** vs baseline **9.95**; 80% interval coverage **0.776**; suitability **100/100** (lower bound 0.970). Secondary: unweighted all-day coverage 0.714, daytime weighted 0.714, Thanksgiving break 0.181, leads 6–24 h 0.703 and 24–72 h 0.692. | MAE ≤ baseline; coverage 0.75–0.85; ≥ 85/100 | **Pass** on the registered primary checks. Secondary shortfalls recorded as **NC-1**. |
| 1.4.2 | Test | `test_FR_1_4_2` (two-lot fixture) plus invalid-timestamp, zero-capacity and not-eligible cases | Supported LOT-1 gets an estimate; stale LOT-3 is "unsupported" with no number. Invalid timestamp and zero capacity: "unsupported", no number. Not eligible: no estimate. **0** unsupported numerical outputs. Supported LOT-1: 25 spaces, interval [19, 27], level 0.8, equal to the predetermined value in `expected/1_4_2_expected.json` (committed at c76b415, before the comparison). | Every supported lot gets its predetermined estimate; every unsupported lot identified, no number | **Pass** |
| NFR.1 | Test with latency analysis (operating product) | 30 browser requests R01–R30, 2 s apart, page in front, confirmed form input. Expected primary and backup from a separate process just before each request (`scripts/ch14_nfr1_oracle.py`) | **30/30** showed the expected primary and backup, results visible. Median **0.09 s**, p95 **0.09 s**, max **0.47 s**; **30/30 ≤ 5 s** (lower bound 0.905, descriptive). | 30/30 display both correct recommendations within 5 s; max ≤ 5 s | **Pass** |
| DO-05 | Test + Analysis | Forecast cases above; R-04 guard tests; SR-14 registered coverage | Every supported estimate has interval level 0.8 and 0 ≤ lower ≤ estimate ≤ upper ≤ capacity. 0 numbers for unsupported lots. Coverage as under SR-14. | Structural checks all hold; 0 unsupported numbers | **Pass** on structure. Coverage gaps are under NC-1. |

**Statistical analyses (Manual: at least two):** SR-08 freshness proportion
with an exact binomial bound (operating product on the simulated feed), and
SR-14 holdout MAE and coverage (modeling and simulation). NFR.1 adds a latency
analysis on the operating product.

**Note on the 1.4.4 recheck age.** The age is how long before the recheck
the simulated feed last reported. The feed reports every 30 s, so the value
falls between 0 and 30 s depending on the moment the recheck runs: 6.4 s in
the first run, 22.4 s in the recorded run. The difference comes from timing,
not from the product, and both are well within the 120 s limit. The same
explanation is stored with the value in `results.json`.

## Browser attempts

Every browser attempt is kept (criteria: report all attempted cases).

| When (2026-12-07) | Attempt | Outcome | Used for the verdict |
|---|---|---|---|
| 18:37–18:44 | NFR.1 and NFR.2, first attempt (`*_attempt1.csv`) | NFR.1 did not record which lots were shown; NFR.2 logged only API response times; browser pane not on screen. Insufficient evidence (PR #29 review) | No |
| 22:13 | NFR.2 logger | The logger paired each response with the next repaint. Stopped after one row; logger fixed to match by observation time | No |
| 22:14–22:19 | NFR.2, second attempt (`nfr2_refresh_attempt2.csv`) | Page hidden after 10 refreshes (9 intervals); criterion needs at least 10 | No |
| 22:38–22:45 | NFR.2 and NFR.1 rerun (`nfr2_refresh.csv`, `nfr1_display.csv`) | Page in front throughout | Yes |

## Non-conformances

The team approved the NC-1 disposition on 2026-12-09: accepted for the
simulated pilot only. No requirement or criterion was changed.

| ID | VR | Finding | Disposition |
|---|---|---|---|
| NC-1 | SR-14, DO-05 | The registered primary check passes (weighted all-day coverage 0.776). Under the unweighted reading of SR-14 ("75%–85% of cases"), coverage is 0.714, below 0.75. The shortfall comes from the historical-baseline part of ALT-F2, used beyond T_c = 3 h (coverage 0.69–0.71), and from break and event days. The LightGBM part (0–3 h) is within 0.75–0.85. See "NC-1 analysis". | **Accepted for the simulated pilot only (2026-12-09).** The scoring scope was registered before the run (d0dbe52) and is not changed. Future version: calibrate the baseline interval as the LightGBM interval already is, and make the baseline aware of breaks and events. |

## NC-1 analysis

Coverage of the 80% interval on the registered holdout, by lead time (`docs/measurements/ch11/holdout/results.json`):

| Lead time | Forecast comes from | Coverage | Within 0.75–0.85 |
|---|---|---|---|
| 0–1 h | LightGBM | 0.820 | yes |
| 1–3 h | LightGBM | 0.761 | yes |
| 3–6 h | historical baseline | 0.708 | no |
| 6–24 h | historical baseline | 0.703 | no |
| 24–72 h | historical baseline | 0.692 | no |

Ordinary days, weighted: 0.833. Thanksgiving break days: 0.181. In the 3–72 h bands the model and baseline MAE are identical, which confirms that these forecasts are the baseline.

Why the baseline interval is narrow:

1. **Ten values per cell.** The baseline is the 10th–90th percentile of occupancy per lot × weekday × 15-minute slot over weeks 1–10, so each cell holds ten values. Percentiles from ten values tend to give an interval narrower than the true spread.
2. **No calibration.** The LightGBM interval was widened by split conformal calibration on week 11 (1.235 spaces for 0–1 h, 1.86 for 1–6 h). The baseline interval was not.
3. **Likely cause: no break or event input.** The baseline knows only weekday and time slot. The holdout (weeks 13–15) contains Thanksgiving break and late-term patterns that weeks 1–10 do not.

The weighted check passes because the team assumed that 75% of requests are made within 3 h of arrival (shares decided 2026-11-21). If requests come earlier than assumed, weighted coverage falls toward the baseline's 0.69–0.71.

## Scope note (not a non-conformance)

The pilot covers the fall 2026 instruction period, weeks 1–15 (2026-08-24 to 2026-12-06), and the simulated data cover that period. None of the eight VRs is affected. SR-14 was evaluated on the registered holdout (weeks 13–15) and allows the historical baseline when model inputs are missing. Run after 2026-12-06, the live product has no look-back inputs, so its forecasts come from the historical baseline (`"method": "historical_baseline"`). Extending the pilot to later terms (new simulated data and retraining) is a direction for a future version.

## SR-14 registration record

SR-14 criteria in `SPEC.md` at dfc3b76 (2026-11-22 01:20:58). Holdout
forecasts frozen at 92303d0 (01:22:59). Evaluation scope and metrics at
d0dbe52 (18:36:23). Single result at dc69b21 (18:36:57). Both 92303d0 (what
was predicted) and d0dbe52 (how it is scored) precede the result. Nothing was
rerun for Chapter 14.
