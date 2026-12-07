# Public Release Checklist

- [ ] Raise `version` in `.claude-plugin/plugin.json`, `skills/assetmais/SKILL.md` and `assetmais_calc.__version__` together.
- [ ] Verify `SKILL.md` metadata, version and referenced paths.
- [ ] Verify references, examples and calculation resources are present.
- [ ] Run `claude plugin validate --profile directory .` and install the ZIP in Claude to confirm activation.
- [ ] Run regression tests and retain unedited outputs.
- [ ] Resolve or document known defects.
- [ ] Confirm CC BY 4.0 attribution and third-party rights.
- [ ] Remove credentials, private data and client-identifying information.
- [ ] Update CHANGELOG with actual release date and verified changes.
- [ ] Build and inspect the release ZIP.
- [ ] Create a GitHub Release and attach the Skill ZIP.
- [ ] Verify public download and installation instructions.
- [ ] Ensure repository source and release ZIP are the same version.
