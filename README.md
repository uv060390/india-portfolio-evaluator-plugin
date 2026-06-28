# utkarsh-portfolio-evaluator — Claude Code plugin marketplace

A single-plugin marketplace hosting **`india-portfolio-evaluator`**: a transferable Indian multi-asset
portfolio evaluator. It values the user's current holdings, assesses allocation / concentration / health,
and emits the structured **`portfolio_baseline`** the investment system runs against — including the
**<1% per-thesis experimental budget** (rupee cap) the orchestrator uses to size and gate every new
thesis. Free valuation backbone (NSE/BSE/AMFI/IBJA/RBI) + optional DPAPI-secured Value Research /
Trendlyne. Context provider, not an idea generator; the baseline is not red-teamed.

## Install (recipient)

```text
/plugin marketplace add <github-user>/india-portfolio-evaluator-plugin
/plugin install india-portfolio-evaluator@utkarsh-portfolio-evaluator
```

Then run `/portfolio-eval` and provide your holdings. Paid-platform setup is optional.

## Repo layout

```
india-portfolio-evaluator-plugin/
├── .claude-plugin/
│   └── marketplace.json
└── india-portfolio-evaluator/
    ├── .claude-plugin/plugin.json
    ├── agents/india-portfolio-evaluator.md
    ├── commands/portfolio-eval.md
    └── scripts/{ipe-store-credential.ps1, ipe-login.ps1, ipe_fetch.py, requirements.txt}
```

See `india-portfolio-evaluator/README.md` for the baseline schema, the <1% experimental budget, and the security model.
