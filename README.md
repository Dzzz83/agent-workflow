# Agent workflow

Personal engineering instructions, nine reusable skills, instruction-based
self-review, global handoff-size enforcement, and concise check-output filtering. This repository keeps their
source and setup procedures together so they can be reviewed, versioned, and
restored.

The executable installer targets **Linux Codex**. Claude Code, Gemini CLI, and
other harnesses have an [adaptation guide](docs/PORTING.md); native runtime
compatibility is not implied.

## Start here

1. Clone the repository over HTTPS; GitHub sign-in is not required.
2. Read [the setup guide](docs/SETUP.md), including prerequisites and conflicts.
3. Preview the installation from the checkout root:

   ```bash
   python3 scripts/install-codex.py install --dry-run
   ```

4. Install after reviewing the preview:

   ```bash
   python3 scripts/install-codex.py install
   ```

5. Review/trust the local hook definitions in Codex, reload when needed, and
   perform the guide's discovery and smoke checks.

For another agent, a useful setup request is:

> Read this repository's AGENTS.md, docs/SETUP.md, and docs/PORTING.md. Set up my
> workflow for the harness I am using. Inspect my existing configuration first,
> preserve unrelated settings, test the supported behavior, and report anything
> that cannot be made equivalent. Do not install a Codex hook unchanged into a
> different harness.

## Contents

| Path | Purpose |
| --- | --- |
| `instructions/AGENTS.md` | Canonical global engineering preferences |
| `instructions/git-workflow.md` | Commit, PR-description, and PR-monitoring preferences |
| `skills/` | Nine custom skills, including supporting references and invocation policy |
| `hooks/self-review/` | Optional legacy project change detection and review continuation; disabled by the bundle installer |
| `hooks/check-output/` | Command wrapper, adapters, installer, runtime utility, and existing tests |
| `integrations/codex/config.example.toml` | Optional settings to select and merge locally |
| `scripts/install-codex.py` | Bundle installation, status, and reversible removal |
| `docs/` | [Setup](docs/SETUP.md), [porting](docs/PORTING.md), [maintenance](docs/MAINTENANCE.md), [origins](docs/ORIGINS.md), and [validation](docs/VALIDATION.md) |

The installer does not change `config.toml`, install third-party skills or SDKs,
authenticate services, or transfer hook trust. Keep credentials and machine state
outside this repository. See [maintenance](docs/MAINTENANCE.md) for updates and rollback.

## Skills and triggers

| Skill | Purpose |
| --- | --- |
| [readable-code](skills/readable-code/SKILL.md) | Human-readable implementation, fixes, and refactoring |
| [planning](skills/planning/SKILL.md) | Inline plans for small tasks; `docs/PLAN.md` for complex or continuing work, or explicit requests |
| [handoff-docs](skills/handoff-docs/SKILL.md) | Scoped preparation and documentation updates, then continuation context in `docs/HANDOFF.md` |
| [architecture-docs](skills/architecture-docs/SKILL.md) | Implemented-system overview in `docs/ARCHITECTURE.md` or an existing equivalent |
| [project-refactoring](skills/project-refactoring/SKILL.md) | Justified code and architecture restructuring with behavior preservation |
| [debugging](skills/debugging/SKILL.md) | Evidence-based diagnosis and authorized repair; `docs/DEBUG.md` for substantial or continuing investigations, or explicit requests |
| [project-cleanup](skills/project-cleanup/SKILL.md) | Explicitly requested cleanup using concrete evidence |
| [research](skills/research/SKILL.md) | Explicitly requested research saved under `docs/research/` |
| [testing-and-validation](skills/testing-and-validation/SKILL.md) | Focused checks with accurate interpretation of actual results |

Skills load when relevant to the task. Natural-language cleanup requests can
select `project-cleanup` automatically; cleanup still requires a user request
and follows its stated scope. An ordinary handoff includes bounded preparation
and affected documentation updates; request a handoff only to skip preparation.
Research requires an explicit research request, while ordinary factual lookups
do not activate it. Plans, diagnosis, and documentation requests retain their
own authorization scope. Global instructions route code review and verification
to their owning skills instead of repeating those workflows. Long-running training,
demos and benchmarks use the testing skill's startup-and-handback policy. The
mechanical review continuation is disabled to avoid an extra model turn.

For assessment and implementation examples, see
[using project refactoring](docs/SETUP.md#use-project-refactoring).
