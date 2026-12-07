# UC.1 Scenario 1: 30 runs through HTTP

Measured 2026-12-06T05:58:37+00:00 on Apple M4 (macOS-26.7.3-arm64-arm-64bit-Mach-O), commit 1ebfdc5.

Paths taken: form_fallback 9, model_confirmed 21

### All runs

| Stage | Participant | n | min ms | median ms | mean ms | p95 ms | max ms | std ms |
|---|---|---|---|---|---|---|---|---|
| UC1.interpret_request | X.C.1 -> C.0 | 30 | 2041.46 | 2229.04 | 2243.32 | 2414.93 | 2728.38 | 128.96 |
| C.1.1.model_call | C.1.1 -> Ollama qwen3:4b | 30 | 2041.26 | 2228.95 | 2243.16 | 2414.73 | 2728.26 | 128.96 |
| C.1.1.contract_check | C.1.1 | 30 | 0.06 | 0.11 | 0.11 | 0.15 | 0.22 | 0.04 |
| UC1.find_parking | X.C.1 -> C.0 | 30 | 22.76 | 24.76 | 57.43 | 26.64 | 1006.82 | 179.31 |
| X.C.2.availability | C.0 -> X.C.2 (SQLite data store) | 30 | 17.05 | 19.63 | 20.58 | 20.45 | 51.42 | 5.86 |
| X.C.3.context | C.0 -> X.C.3 | 30 | 0.22 | 0.52 | 0.53 | 0.63 | 1.28 | 0.16 |
| X.C.4.rules | C.0 -> X.C.4 | 30 | 0.08 | 0.15 | 0.18 | 0.18 | 0.98 | 0.15 |
| C.1.prepare | C.1 | 30 | 1.01 | 1.32 | 1.32 | 1.43 | 1.46 | 0.09 |
| C.1.1.confirm | C.1.1 | 30 | 0.01 | 0.03 | 0.03 | 0.03 | 0.04 | 0.00 |
| C.1.2.requests | C.1.2 | 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C.1.3.validate | C.1.3 | 30 | 0.82 | 1.09 | 1.08 | 1.16 | 1.18 | 0.07 |
| C.1.4.eligibility | C.1.4 | 30 | 0.12 | 0.19 | 0.19 | 0.22 | 0.29 | 0.03 |
| C.2.estimate | C.2 | 30 | 2.35 | 2.75 | 34.49 | 3.91 | 953.82 | 173.63 |
| C.0.forecast_guard | C.0 | 30 | 0.04 | 0.05 | 0.06 | 0.09 | 0.11 | 0.01 |
| C.3.rank | C.3 | 30 | 0.04 | 0.05 | 0.05 | 0.07 | 0.07 | 0.01 |
| C.4.present | C.0 -> C.4 | 30 | 0.01 | 0.02 | 0.02 | 0.02 | 0.02 | 0.00 |
| HTTP.interpret_round_trip | X.C.1 browser -> web_app (loopback HTTP) | 30 | 2042.58 | 2229.78 | 2244.27 | 2415.94 | 2729.12 | 128.92 |
| HTTP.confirm_round_trip | X.C.1 browser -> web_app (loopback HTTP) | 30 | 23.59 | 26.21 | 58.86 | 28.28 | 1008.26 | 179.32 |
| UC1.system_total | sum of the top-level stages | 30 | 2068.10 | 2257.98 | 2303.13 | 2754.83 | 3221.30 | 216.13 |

### Warm model only (excluding run 1)

| Stage | Participant | n | min ms | median ms | mean ms | p95 ms | max ms | std ms |
|---|---|---|---|---|---|---|---|---|
| UC1.interpret_request | X.C.1 -> C.0 | 29 | 2041.46 | 2230.21 | 2244.42 | 2414.93 | 2728.38 | 131.09 |
| C.1.1.model_call | C.1.1 -> Ollama qwen3:4b | 29 | 2041.26 | 2230.12 | 2244.27 | 2414.73 | 2728.26 | 131.10 |
| C.1.1.contract_check | C.1.1 | 29 | 0.06 | 0.11 | 0.11 | 0.15 | 0.22 | 0.04 |
| UC1.find_parking | X.C.1 -> C.0 | 29 | 22.76 | 24.76 | 24.70 | 25.73 | 26.64 | 0.72 |
| X.C.2.availability | C.0 -> X.C.2 (SQLite data store) | 29 | 17.05 | 19.63 | 19.52 | 20.44 | 20.45 | 0.65 |
| X.C.3.context | C.0 -> X.C.3 | 29 | 0.41 | 0.52 | 0.54 | 0.63 | 1.28 | 0.15 |
| X.C.4.rules | C.0 -> X.C.4 | 29 | 0.12 | 0.15 | 0.18 | 0.18 | 0.98 | 0.15 |
| C.1.prepare | C.1 | 29 | 1.01 | 1.32 | 1.33 | 1.43 | 1.46 | 0.08 |
| C.1.1.confirm | C.1.1 | 29 | 0.02 | 0.03 | 0.03 | 0.03 | 0.04 | 0.00 |
| C.1.2.requests | C.1.2 | 29 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C.1.3.validate | C.1.3 | 29 | 0.82 | 1.09 | 1.08 | 1.16 | 1.18 | 0.06 |
| C.1.4.eligibility | C.1.4 | 29 | 0.15 | 0.19 | 0.20 | 0.22 | 0.29 | 0.02 |
| C.2.estimate | C.2 | 29 | 2.35 | 2.75 | 2.79 | 3.90 | 3.91 | 0.38 |
| C.0.forecast_guard | C.0 | 29 | 0.04 | 0.05 | 0.06 | 0.09 | 0.11 | 0.01 |
| C.3.rank | C.3 | 29 | 0.04 | 0.05 | 0.05 | 0.07 | 0.07 | 0.01 |
| C.4.present | C.0 -> C.4 | 29 | 0.02 | 0.02 | 0.02 | 0.02 | 0.02 | 0.00 |
| HTTP.interpret_round_trip | X.C.1 browser -> web_app (loopback HTTP) | 29 | 2042.58 | 2231.04 | 2245.35 | 2415.94 | 2729.12 | 131.07 |
| HTTP.confirm_round_trip | X.C.1 browser -> web_app (loopback HTTP) | 29 | 23.59 | 26.17 | 26.12 | 27.38 | 28.28 | 0.84 |
| UC1.system_total | sum of the top-level stages | 29 | 2068.10 | 2257.58 | 2271.47 | 2442.21 | 2754.83 | 131.28 |
