---
description: Evaluate the current portfolio and produce the portfolio_baseline (allocation, concentration, health, and the <1% per-thesis experimental budget).
---

Run a portfolio evaluation with the **india-portfolio-evaluator** agent.

Do this:

1. Launch the `india-portfolio-evaluator` agent.
2. On first run (no `onboarding-profile`), let it interview me for the portfolio source/base currency, the experimental policy (per-thesis cap default 1.0%, optional aggregate cap), optional target allocation, and any paid platforms — then write the profile.
3. Ingest my current holdings (pasted, file path, or sheet pointer).
4. Value the holdings on the FREE backbone (NSE/BSE, AMFI, IBJA, RBI); use Value Research / Trendlyne only if I configured them. Anything that can't be valued is marked in `data_gaps` at my provided figure.
5. Compute and return the structured `portfolio_baseline`: total value, allocation by class, top holdings, concentration (top-5, HHI), existing exposure, **experimental_budget** (per-thesis cap in rupees = cap% × total), and health (over/under-weights, at-risk holdings).
6. Hand the `portfolio_baseline` to me / the orchestrator — it is the context the whole investment cycle runs against.

The agent generates **no** new investment ideas and its baseline is **not** red-teamed — it is context, not a thesis.

## Paid-platform setup (optional, Windows)
```
pip install playwright; python -m playwright install chromium
powershell -File "${CLAUDE_PLUGIN_ROOT}/scripts/ipe-store-credential.ps1" -Platform valueresearch -Username <my-login> -LoginUrl https://www.valueresearchonline.com/login/
```
