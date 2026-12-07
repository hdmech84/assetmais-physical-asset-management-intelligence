# AssetMAIS — Physical Asset Management Intelligence

A Claude plugin for physical asset management consulting and analysis: asset data quality, reliability and failure investigation, lifecycle economics, engineering decisions, asset risk, strategic asset management and AI in asset management. It is industry-independent and evidence-led, and does not demonstrate ISO 55001 compliance or replace professional engineering verification.

Created by AssetMAIS (Asset Management AI Solutions). Licence: CC BY 4.0 — attribution to AssetMAIS (www.assetmais.com) required. Version 2.2.0.

**[⬇ Download the latest release](https://github.com/hdmech84/assetmais-plugin/releases/latest)** · [Install](#install) · [How to use it](#how-to-use-it)

## Install

### Claude apps (claude.ai, desktop)

1. Make sure code execution is enabled for your account.
2. Download **`assetmais.zip`** from the [latest release](https://github.com/hdmech84/assetmais-plugin/releases/latest). Don't use GitHub's green "Code → Download ZIP" button: that ZIP has the wrong folder layout and won't install as a skill.
3. In Claude, go to **Customize → Skills** (claude.ai/customize/skills), upload `assetmais.zip` and switch **assetmais** on.
4. Start a new chat and try one of the example prompts below.

If you installed an earlier version (named `assetmais-asset-management-intelligence`), remove it first so only one copy is active.

### Claude Code

Run these two commands inside Claude Code:

```
/plugin marketplace add hdmech84/assetmais-plugin
/plugin install assetmais@assetmais
```

Restart Claude Code, or run `/reload-plugins`. The skill is then available as `/assetmais:assetmais`, and Claude also uses it automatically for asset management questions. To update later, run `/plugin marketplace update assetmais`.

### Claude API

Upload the `skills/assetmais/` folder with the Skills API and attach it to a container with code execution. `scipy` must already be available in the container, because API skills cannot install packages at runtime. See [Using Agent Skills with the API](https://docs.claude.com/en/docs/build-with-claude/skills-guide).

## How to use it

> **Tip:** start your prompt with ***"Use the AssetMAIS skill to…"***. Claude decides for itself when to load a skill, and it may answer a simple calculation directly without it. Naming the skill makes sure its method, checks and calculation library are applied.

Example prompts:

- *Use the AssetMAIS skill to compare retaining vs replacing a pump over 15 years at a 7% discount rate. Retain: $65,000/yr. Replace: $85,000 capex, $38,000/yr, $10,000 residual.*
- *Use the AssetMAIS skill to assess the data quality of this asset register.* (attach a CSV or Excel file)
- *Use the AssetMAIS skill to investigate repeat bearing failures on these three conveyors.* (attach work order history)
- *Use the AssetMAIS skill to identify where AI could add value in our maintenance planning.*

What the skill adds compared with a general answer:

- Every input and result tagged as [FACT], [CALC], [ASSUMPTION], [ESTIMATE], [JUDGEMENT] or [UNKNOWN]
- Calculations run in tested code and reconciled by two independent methods
- Consistency checks, such as real vs nominal discount rate against the cost basis
- Safety, regulatory and compatibility requirements applied as pass/fail gates before any scoring
- A decision class (A / B / C) with separate confidence levels, owned actions and review triggers
- Missing information listed with its effect on the answer, rather than filled with invented data

## What it runs and accesses

The skill runs only its own bundled Python calculation library (`skills/assetmais/scripts/assetmais_calc.py`) in Claude's code execution environment, on data you provide in the conversation. It has no hooks, no MCP servers and no network access, and it does not send data anywhere.

## What is in the repository

| Path | Purpose |
|---|---|
| `.claude-plugin/plugin.json` | Plugin manifest (name `assetmais`, shown as AssetMAIS) |
| `.claude-plugin/marketplace.json` | Lets Claude Code install the plugin straight from this repository |
| `skills/assetmais/SKILL.md` | Entry point: operating method, non-negotiable rules, decision classification, final quality control |
| `skills/assetmais/references/` | Capability references (data, reliability, lifecycle economics, decisions, risk, strategy, AI, reporting, QA, standards register), loaded only when needed |
| `skills/assetmais/examples/` | Six worked examples; every figure in them is reproduced by the test suite |
| `skills/assetmais/scripts/assetmais_calc.py` | Tested calculation library (data quality, reliability, lifecycle, decision, strategy and QC functions) |
| `skills/assetmais/tests/` | Automated suite (`run_all.py`), the register dataset, and the live-response test protocol |
| `CHANGELOG.md` | Version history |
| `QA-REPORT-v2.1.md`, `CORRECTION-REPORT-v2.1.1.md` | What changed in v2.1 and v2.1.1, and how it was checked |

Requirements: Python 3.9+ with `scipy` (used for confidence bounds and root finding). `pandas` is optional (reading registers from Excel/CSV). The skill needs code execution to run the library.

## Verifying an installation

From `skills/assetmais/`:

```bash
python tests/run_all.py
```

All 87 tests should pass (static checks, library unit tests, regression scenarios, worked examples, edge cases). This verifies the package and library only. To test Claude's live behaviour with the skill, follow `tests/live/live-test-protocol.md`.

## Using the library directly

```python
import sys; sys.path.insert(0, "skills/assetmais/scripts")
import assetmais_calc as am

am.reconcile_lifecycle({"Retain": dict(capex=0, annual=65000, residual=0),
                        "Replace": dict(capex=85000, annual=38000, residual=10000)}, r=0.07, years=15)
```

## Limitations

- Outputs are decision support. They do not replace engineering verification, site procedures, statutory duties or the organisation's approval processes.
- Standards are cited by principle and edition; check applicability and the current edition for your jurisdiction and sector.
- Thresholds, weights and example values in the references are illustrative unless sourced from the OEM, an applicable standard, site procedures or measured baselines.
- Automated tests cover the library and examples, not live responses.
- Claude may not load the skill automatically for short or simple questions; name it in the prompt to be sure.
