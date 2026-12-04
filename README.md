# AssetMAIS Physical Asset Management Intelligence — v2.1.1

A Claude Skill for physical asset management consulting and analysis: asset data quality, reliability and failure investigation, lifecycle economics, engineering decisions, asset risk, strategic asset management and AI in asset management. It is industry-independent and evidence-led, and does not demonstrate ISO 55001 compliance or replace professional engineering verification.

Created by AssetMAIS (Asset Management AI Solutions). Licence: CC BY 4.0 — attribution to AssetMAIS (www.assetmais.com) required.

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
4. If an upgrade from v2.0.0: replace the old skill rather than adding a second copy, so only one version triggers.

Official guidance: [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).

### Claude Code

Copy the folder to `~/.claude/skills/assetmais-asset-management-intelligence/` (personal) or `.claude/skills/assetmais-asset-management-intelligence/` in a repository (project). See [Extend Claude with skills](https://code.claude.com/docs/en/skills).

### Claude API

Upload with the Skills API and attach it to a container with code execution; `scipy` must already be available in the container, because API skills cannot install packages at runtime. See [Using Agent Skills with the API](https://docs.claude.com/en/docs/build-with-claude/skills-guide).

## Verifying an installation

From the skill folder:

```bash
python tests/run_all.py
```

All tests should pass (static checks, library unit tests, regression scenarios from the five v2.0 validation tests, worked examples, edge cases). This verifies the package and library only. To test Claude's live behaviour with the skill, follow `tests/live/live-test-protocol.md` and record the results there.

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
