# Source origins

The initial export contains the user's locally maintained global instructions,
eight custom skills, self-review hook, and check-output filter. Packaging adds
the bundle installer, its tests, selected configuration examples, and setup,
porting, maintenance, and validation documentation.

| Export | Original location |
| --- | --- |
| Global rules | `~/.codex/AGENTS.md` |
| Eight custom skills | `~/.codex/skills/<name>/` |
| Self-review source, installer, tests, README | `~/.codex/hooks/self-review/` |
| Complete check-output source and tests | `~/Documents/ChatGPT/Configuring ChatGPT and Codex/pytest-output-filter/` |
| Git-writing preferences | Three custom desktop instruction fields in `~/.codex/config.toml` |

`source-checksums.json` records SHA-256 hashes of the original exported files,
including the extracted Git preference document. Those files were preserved
byte-for-byte during initial packaging. It is a provenance snapshot, not a rule
that future reviewed changes must preserve those hashes.

Every file in the active filter installation matched the complete source at
export. The active filter fingerprint was `028c36ce83ed244b`. Only that complete
source is included; older installed versions and local backups are not exported.

Component READMEs retain their original descriptions and historical verification
notes. Use this repository's `VALIDATION.md` to distinguish checks run during
packaging from those earlier claims. The legacy standalone self-review installer
can add its global review rule; the bundle installer deliberately does not call
that installer or duplicate its policy insertion.

`find-skills` is third-party content from `vercel-labs/skills`, not one of the
eight custom skills. `integrations/optional-skills.json` records its source and
original installed-file checksum. It is not vendored, automatically installed, or
claimed to be pinned to an upstream revision. Inspect its upstream license and a
reviewed revision before installing it.

Bundled system skills, provider plugins, credentials, hook trust, project trust,
sessions, app runtime state, and test logs are intentionally absent. This private
repository does not grant or invent redistribution rights for external components.

Export date: 2026-12-09.
