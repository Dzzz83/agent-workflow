# Validation and support

## Current support boundary

The packaged source targets Linux Codex. Installer behavior, source integrity,
skill metadata, disposable-profile discovery, and existing output-filter behavior
were checked. The existing working user configuration was not redeployed.

Claude Code, Gemini CLI, other harnesses, and other operating systems have not
been runtime-tested. Their porting instructions describe adaptations to verify,
not a promise that the current hook scripts run unchanged.

## Checks performed

| Check | Observed result |
| --- | --- |
| Bundle installer lifecycle suite | 17 tests passed |
| Existing self-review hook suite | 21 tests passed |
| Existing check-output filter suite | 195 passed, 24 optional cases skipped |
| Existing deterministic Codex runtime smoke | Four tool calls verified: passing/failing pytest and unittest; no language model or external API used |
| Fresh disposable-profile discovery | Codex found all eight custom skills and all three hook registrations; no discovery errors or hook warnings |
| Trust isolation | The three fresh-profile hooks were untrusted; no trust grants were exported or automatically created |
| Existing skill structural validator | All eight skill directories passed |
| Original export integrity | 46 exported files match the original recorded SHA-256 checksums |
| Bundle structural checks | Configuration examples parsed, Python syntax parsed, and local Markdown links resolved |

The installer suite covers dry-run isolation, repeated installation, original
restoration, unrelated settings/hooks, later unrelated hook additions, conflict
protection, local drift, source changes and new files, custom paths with spaces,
modified/combined/duplicate hook registrations, invalid hook structure, rollback
after a simulated write failure, symlink conflicts, and global-rule resolution
from a custom destination.

The deterministic runtime smoke used the **existing trusted installation** whose
filter source matches the export. A local stub supplied fixed tool calls to the
real Codex engine and inspected the actual tool results. This confirms that
interception worked for those four commands; it does not establish fresh-profile
activation before local trust or the quality of a model's review.

The fresh-profile discovery check used only local app-server initialization,
`hooks/list`, and `skills/list`. The disposable profile was not granted hook trust
or used for a real model task. Actual skill selection and instruction adherence
still depend on the harness and model.

The filter's mandatory tests exercise additional command recognition, summaries,
report handling, and failure cases. Optional real SDK/tool/container cases were
not all run. No fresh claim is made here about real Maven/Gradle, Ruff/mypy/Pyright,
.NET, Unity, Android, device, IDE, or Distrobox compatibility. Earlier component
README claims remain historical evidence separate from this packaging run.

## Reproduce the core suites

Use the working directories and standalone commands in `SETUP.md`. The exact
recorded counts describe this revision's tests, not a permanent minimum or an
instruction to preserve tests that become obsolete for a justified change.
Record future outcomes honestly and rerun checks affected by modifications.

Environment: Linux; Python 3.14.10; pytest 9.2.0; desktop engine
`codex-cli 0.174.0-alpha.17`. The installer declares Python 3.11+ but that minimum
interpreter version was not separately exercised during packaging.

Validation date: 2026-12-09.
