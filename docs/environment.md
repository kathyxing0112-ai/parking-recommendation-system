# Development Environment

- Language / Version: Python 3.13
- Runtime: Local virtual environment
- Model Runner: Ollama
- Model: Qwen3 4B as the initial baseline (interprets chatbot messages into the six-field trip request; see the SPEC.md Model Response Contract)
- Forecasting model: LightGBM 4.7.0 quantile models below T_c and the lot/day/time-slot baseline after it (ALT-F2, ADR-0004), trained by `scripts/train_forecast.py`; model files in `estimate_arrival_time_availability/model/`
- Editor: Visual Studio Code, Pycharm(Katherine Xing)

## Coding Assistants

- Katherine Xing: Claude, Codex, ChatGPT
- Bochao Liang: Claude, Codex
- Xichen Wang: Claude, Codex

Versions changed during the semester, so no single version is listed here. The
tool and model behind each generation are recorded with it in
`docs/prompt-log.md`.
