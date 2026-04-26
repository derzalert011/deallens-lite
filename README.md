# DealLens Lite — Claude Skill

Free, open-source Claude Skill for screening small-business acquisitions. Calculates SDE multiple, DSCR, cash-on-cash, and payback period; surfaces red flags; produces a PE-style screening memo.

This is the lite version of [DealLens](https://deallens.fyi) — the full SaaS adds saved-deal dashboard, AI Research Assistant chat with web access for industry comps, PDF exports, benchmark data, an interactive scenario modeler, and dual-mode (Expert + Learner) rendering.

## Install

Copy the `deallens-lite/` directory into your Claude skills location:

- **Claude Code:** `~/.claude/skills/deallens-lite/`
- **Claude.ai (desktop):** Settings → Skills → Add skill → point to this directory
- **Project-scoped:** put it under `<your-project>/.claude/skills/deallens-lite/` and Claude Code loads it for that project

Then invoke by asking Claude something like:

- *"Screen this BizBuySell listing for me — [paste]"*
- *"What's the SDE multiple if asking is $450K and SDE is $155K?"*
- *"Run a deal screening on this acquisition target"*

The skill auto-triggers on small-business-acquisition questions.

## What it does

1. Gathers the inputs it needs (asking price, revenue, SDE; optionally industry, location, lease, etc.)
2. Runs deterministic financial calculations via `scripts/calculations.py` — no LLM math
3. Screens for ~20 common red flags across financials / operations / legal / market / seller categories
4. Produces a screening memo (Learner version by default, Expert on request)

## What it does NOT do

These are paid features at [deallens.fyi](https://deallens.fyi):

- Saved analysis dashboard
- AI Research Assistant chat with web access for industry comps and benchmarks
- PDF deal-memo export
- Industry benchmark data (multiples / margins / growth by industry)
- Interactive scenario modeler with debt/down-payment sliders

## Important

DealLens is an **educational analysis tool**, not investment, legal, tax, or financial advice. Output is screening analysis based on the data you provide — not a recommendation to buy or pass. Always consult a licensed CPA, attorney, and business broker before any acquisition decision. See [`references/language-rules.md`](references/language-rules.md) for the full posture.

## Files

```
deallens-lite/
├── SKILL.md                          # main instructions (loaded by Claude)
├── README.md                         # this file
├── LICENSE                           # MIT
├── scripts/
│   └── calculations.py               # pure financial math (CLI + library)
└── references/
    ├── red-flags.md                  # screening checklist
    ├── memo-template.md              # Expert + Learner memo structures
    └── language-rules.md             # critical language posture
```

## Standalone use of `calculations.py`

You can use the calculations module independently of Claude:

```bash
python scripts/calculations.py --asking 450000 --revenue 620000 --sde 155000
```

Output is JSON with SDE multiple, DSCR, cash-on-cash, payback period, and the loan terms used.

## License

MIT — see [`LICENSE`](LICENSE). Adapt freely; attribution to DealLens appreciated.

## Contributing

Issues and PRs welcome at https://github.com/derzalert011/deallens-lite. The full DealLens SaaS is a separate (private) repo — this skill is the open-source extract.
