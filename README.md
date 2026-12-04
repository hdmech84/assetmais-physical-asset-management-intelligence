# AssetMAIS Physical Asset Management Intelligence — v2.1.1

A Claude Skill for physical asset management consulting and analysis: asset data quality, reliability and failure investigation, lifecycle economics, engineering decisions, asset risk, strategic asset management and AI in asset management. It is industry-independent and evidence-led, and does not demonstrate ISO 55001 compliance or replace professional engineering verification.

Created by AssetMAIS (Asset Management AI Solutions). Licence: CC BY 4.0 — attribution to AssetMAIS (www.assetmais.com) required.

**[⬇ Download the latest release](https://github.com/hdmech84/assetmais-physical-asset-management-intelligence/releases/latest)** · [Installation](#installation) · [How to use it](#how-to-use-it)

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

## What is in the package

| Path | Purpose |
|---|---|
| `SKILL.md` | Entry point: operating method, non-negotiable rules, decision classification, final quality control |
| `references/` | Capability references (data, reliability, lifecycle economics, decisions, risk, strategy, AI, reporting, QA, standards register) — loaded only when needed |
| `examples/` | Six worked examples; every figure in them is reproduced by the test suite |
| `scripts/assetmais_calc.py` | Tested calculation library (data quality, reliability, lifecycle, decision, strategy and QC functions) |
| `tests/` | Automated suite (`run_all.py`), the register dataset, and the live-response test protocol |
| `CHANGELOG.md` | Version history |
| `QA-REPORT-v2.1.md` | What changed in v2.1, why, and how it was checked |
| `CORRECTION-REPORT-v2.1.1.md` | Targeted v2.1.1 corrections from the independent review |

Requirements: Python 3.9+ with `scipy` (used for confidence bounds and root finding). `pandas` is optional (reading registers from Excel/CSV). The skill needs code execution to run the library.

## Installation

### Claude apps (claude.ai, desktop)

1. Code execution must be enabled for your account.
2. Download `assetmais-asset-management-intelligence.zip` from the [latest Release](https://github.com/hdmech84/assetmais-physical-asset-management-intelligence/releases/latest) and upload it (not GitHub's "Code → Download ZIP", which has the wrong folder name). The ZIP must contain the folder `assetmais-asset-management-intelligence/` at its root, with `SKILL.md` directly inside that folder — this is how the supplied ZIP is built.
3. Enable the skill under Customize → Skills (claude.ai/customize/skills). Team and Enterprise owners can provision skills for their organisation.
4. If upgrading from v2.0.0: replace the old skill rather than adding a second copy, so only one version triggers.

Official guidance: [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).

### Claude Code

Clone into a folder named after the skill (the folder name must match the `name` in `SKILL.md`):

```bash
git clone https://github.com/hdmech84/assetmais-physical-asset-management-intelligence.git \
  ~/.claude/skills/assetmais-asset-management-intelligence
```

For a project install, use `.claude/skills/assetmais-asset-management-intelligence/` in the repository instead. See [Extend Claude with skills](https://code.claude.com/docs/en/skills).

### Claude API

Upload with the Skills API and attach it to a container with code execution; `scipy` must already be available in the container, because API skills cannot install packages at runtime. See [Using Agent Skills with the API](https://docs.claude.com/en/docs/build-with-claude/skills-guide).

## Verifying an installation

From the skill folder:

```bash
python tests/run_all.py
```

All 87 tests should pass (static checks, library unit tests, regression scenarios from the five v2.0 validation tests, worked examples, edge cases). This verifies the package and library only. To test Claude's live behaviour with the skill, follow `tests/live/live-test-protocol.md` and record the results there.

## Using the library directly

```python
import sys; sys.path.insert(0, "<skill folder>/scripts")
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
