# Working in this repository

This repository stores personal agent instructions and the source needed to
install them. `instructions/AGENTS.md` is the installable global policy; this
root file describes the repository itself.

- For setup requests, read `docs/SETUP.md` and the target-specific parts of
  `docs/PORTING.md`. Identify the actual harness, version, OS, and destinations.
- Preserve approved instruction and skill content unless asked to revise it.
  Keep one source of truth; do not concatenate all skill bodies into global rules.
- Keep configuration examples separate from credentials, local trust, and
  app-generated state. Do not export an entire agent home directory.
- Use disposable destinations for installer tests. Publishing this repository
  does not require installing it into the current user's live configuration.
- Use the existing tests listed in `docs/SETUP.md`. Report optional skips and
  distinguish protocol tests, real harness interception, and model compliance.
- Native setup is currently Linux Codex. Other harnesses require explicit
  adaptation and verification; do not claim universal hook compatibility.
- Use Conventional Commits when this repository has no more specific convention.
