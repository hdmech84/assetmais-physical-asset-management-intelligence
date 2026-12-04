# Installation

## Claude apps (claude.ai, desktop)

1. Download `assetmais-asset-management-intelligence.zip` from the [latest Release](https://github.com/hdmech84/assetmais-physical-asset-management-intelligence/releases/latest). Do not use GitHub's green "Code → Download ZIP" button: that ZIP has the wrong root folder name and extra repository files.
2. Make sure code execution is enabled for your account.
3. Go to Customize → Skills (claude.ai/customize/skills), upload the ZIP and switch the skill on.
4. Start a new conversation and ask an asset management question (for example, "Assess this asset register for data quality"). The skill should load automatically.
5. Upgrading from an earlier version: remove the old skill first so only one version triggers.

Official guidance: [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).

## Claude Code

Clone into a folder named after the skill (the folder name must match the `name` in `SKILL.md`):

```bash
git clone https://github.com/hdmech84/assetmais-physical-asset-management-intelligence.git \
  ~/.claude/skills/assetmais-asset-management-intelligence
```

Or unzip the Release ZIP into `~/.claude/skills/`. See [Extend Claude with skills](https://code.claude.com/docs/en/skills).

## Verify

From the skill folder (Python 3.9+ with `scipy`):

```bash
python tests/run_all.py
```

All 87 tests should pass. This checks the package and calculation library, not Claude's live behaviour; for that, follow `tests/live/live-test-protocol.md`.

## Troubleshooting

If the skill does not appear, check that the ZIP's top-level entry is the folder `assetmais-asset-management-intelligence/` with `SKILL.md` directly inside it.
