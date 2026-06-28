# India Portfolio Evaluator (Claude Code plugin)

A **transferable** Indian multi-asset portfolio evaluator. It ingests the user's **current holdings**,
values them, assesses allocation / concentration / health, and produces the structured
**`portfolio_baseline`** the rest of the investment system runs against — including the **<1% per-thesis
experimental budget** (in rupees) that the orchestrator uses to size and gate every new thesis.

It is a **context provider, not an idea generator** — its baseline is **not** red-teamed.

## Why it exists

The whole investment system tests **new theses on less than 1% of the current portfolio** (a satellite /
experimentation sleeve; the core is untouched). This agent turns "1% of the portfolio" into a concrete
rupee cap, and gives the orchestrator the allocation + existing-exposure context to judge fit.

## What it produces — `portfolio_baseline`

- `total_value_inr`, `allocation_by_class`, `top_holdings`
- `concentration` (top-5 weight, HHI, single-name/sector flags)
- `existing_exposure` (so the orchestrator can detect overlap with incoming theses)
- **`experimental_budget`** — `per_thesis_cap_inr = cap_pct × total_value_inr` (default 1%), plus any
  aggregate experimental cap and remaining budget
- `health` — over/under-weights (vs targets if given), at-risk holdings

## Sources

- **Free valuation backbone (no login):** NSE/BSE (equity/REIT), AMFI (fund NAVs), IBJA (metals), RBI/CCIL (debt/SGB).
- **Optional paid:** Value Research (fund credit/duration, ratings), Trendlyne (signals).

## What's inside

| Path | Purpose |
|---|---|
| `agents/india-portfolio-evaluator.md` | The evaluator (valuation method, baseline schema, memory rules). |
| `commands/portfolio-eval.md` | `/portfolio-eval` — evaluate and produce the baseline. |
| `scripts/ipe-store-credential.ps1` | **You** run this to store a paid-platform password (DPAPI, interactive). |
| `scripts/ipe-login.ps1` | Decrypts in-process, logs in, returns data only. The agent calls this. |
| `scripts/ipe_fetch.py` | Playwright login + scrape (Value Research / Trendlyne). Selectors marked `# VERIFY`. |

## Security model (only relevant if you add paid platforms)

- Passwords are **never** stored in agent memory or pasted into chat — only a non-secret pointer is kept.
  Your **holdings** are personal too: keep them out of any repo (the `.gitignore` blocks common holdings files).
- Passwords are encrypted with **Windows DPAPI** (`ipe-store-credential.ps1`), under
  `%USERPROFILE%\.claude\agent-memory\india-portfolio-evaluator\secrets\`.
- At login, `ipe-login.ps1` decrypts in-process and passes the secret to Python via an **environment variable**
  (not argv), so it never appears in stdout, the process list, or the agent's context. The agent sees only data.

## Use it

- Run `/portfolio-eval`, provide your holdings, and it returns the `portfolio_baseline` — feed that to the
  `investment-orchestrator` at the start of an investment cycle.
