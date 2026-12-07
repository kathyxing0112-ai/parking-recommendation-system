# UC.1 Scenario 2: 30 runs through HTTP

Measured 2026-12-06T05:59:49+00:00 on Apple M4 (macOS-26.7.3-arm64-arm-64bit-Mach-O), commit 1ebfdc5.

Paths taken: form 30

### All runs

| Stage | Participant | n | min ms | median ms | mean ms | p95 ms | max ms | std ms |
|---|---|---|---|---|---|---|---|---|
| UC1.find_parking | X.C.1 -> C.0 | 30 | 9.60 | 9.85 | 49.73 | 10.55 | 1204.83 | 218.16 |
| X.C.2.availability | C.0 -> X.C.2 (SQLite data store) | 30 | 8.07 | 8.20 | 8.87 | 8.47 | 27.64 | 3.55 |
| X.C.3.context | C.0 -> X.C.3 | 30 | 0.12 | 0.14 | 0.14 | 0.16 | 0.23 | 0.02 |
| X.C.4.rules | C.0 -> X.C.4 | 30 | 0.04 | 0.04 | 0.05 | 0.06 | 0.08 | 0.01 |
| C.1.prepare | C.1 | 30 | 0.52 | 0.55 | 0.56 | 0.59 | 0.78 | 0.05 |
| C.1.1.confirm | C.1.1 | 30 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | 0.00 |
| C.1.2.requests | C.1.2 | 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C.1.3.validate | C.1.3 | 30 | 0.45 | 0.47 | 0.47 | 0.49 | 0.67 | 0.04 |
| C.1.4.eligibility | C.1.4 | 30 | 0.06 | 0.07 | 0.07 | 0.08 | 0.09 | 0.01 |
| C.2.estimate | C.2 | 30 | 0.72 | 0.85 | 40.03 | 1.10 | 1176.02 | 214.55 |
| C.0.forecast_guard | C.0 | 30 | 0.01 | 0.01 | 0.02 | 0.02 | 0.04 | 0.00 |
| C.3.rank | C.3 | 30 | 0.01 | 0.01 | 0.01 | 0.02 | 0.04 | 0.01 |
| C.4.present | C.0 -> C.4 | 30 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | 0.00 |
| HTTP.confirm_round_trip | X.C.1 browser -> web_app (loopback HTTP) | 30 | 9.95 | 10.21 | 50.71 | 10.98 | 1223.83 | 221.57 |
| UC1.system_total | sum of the top-level stages | 30 | 9.95 | 10.21 | 50.71 | 10.98 | 1223.83 | 221.57 |
