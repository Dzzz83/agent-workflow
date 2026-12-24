# Set up the workflow

## Scope and prerequisites

The bundle installer targets Linux with Git, `/usr/bin/python3`, and Python 3.11
or newer. The existing hook code has its own compatibility limits; this bundle
does not claim Windows or macOS runtime support. A Codex CLI or desktop engine
with the documented hook and skill interfaces must already be installed.

Runtime setup uses the Python standard library. Development checks additionally
need pytest; optional integration checks need their actual tools, SDKs, licenses,
or containers. Installing this repository does not install those dependencies.
The exact environment and check results are recorded in [VALIDATION.md](VALIDATION.md).

For another harness, start with [PORTING.md](PORTING.md). Do not execute the Codex
installer to configure a Claude Code or Gemini CLI profile.

## Clone the repository

Clone over HTTPS without a GitHub account or authentication:

```bash
git clone https://github.com/Dzzz83/agent-workflow.git
cd agent-workflow
```

Read the root `AGENTS.md` if an agent is performing setup for you.

## What setup changes

| Component | Destination and behavior |
| --- | --- |
| Global rules | `~/.codex/AGENTS.md`, from `instructions/AGENTS.md` |
| Nine skills | Fresh profiles use `~/.agents/skills/<name>/`. Existing profiles with these skills in `~/.codex/skills/` retain that working location. |
| Self-review | Standing global instruction; legacy hook files are retained but not registered |
| Output filter | Content-addressed `hooks/pytest-output-filter-<hash>/` directory |
| Hook registrations | Output filtering at `PreToolUse`, global handoff limit at `Stop`; retire legacy review registrations while preserving unrelated entries |
| Local installation records | `agent-workflow/install-state.json` and private recovery backups under the Codex home |

The script never changes `config.toml`, automatically trusts hooks, installs
third-party skills, configures logins, or rewrites project-level instructions.
It installs copies, not symlinks: edits to the checkout are deployed separately.

Modern Codex documentation lists `~/.agents/skills` as its user skill location.
The original machine also discovers the legacy `~/.codex/skills` location. Verify
your actual surface's discovery after setup. If both locations contain a managed
skill name, the default installer stops; reconcile them before proceeding instead
of letting two same-name skills compete. Do not delete a copy with unique edits.

## Preview, resolve conflicts, then install

From the repository root:

```bash
python3 scripts/install-codex.py install --dry-run
python3 scripts/install-codex.py install
python3 scripts/install-codex.py status
```

A dry run creates no destination files. The first installation refuses existing
instruction, skill, or runtime files whose content differs. Compare and merge
deliberately. If you intend to replace those files with this checkout, preview the
explicit replacement first:

```bash
python3 scripts/install-codex.py install --replace --dry-run
python3 scripts/install-codex.py install --replace
```

Replaced originals are retained locally for uninstall, and a recovery snapshot is
written before each transaction. `--replace` does not override edited hook
registrations, duplicate hooks, or symlink conflicts. Reconcile those explicitly.
Do not run concurrent installations, or edit destination files during deployment.

Custom targets require both paths, preventing an isolated Codex test profile
from accidentally receiving skills in the real user's home:

```bash
python3 scripts/install-codex.py install --codex-home /path/to/profile/.codex --skills-home /path/to/profile/.agents/skills --dry-run
```

Remove `--dry-run` to install. Use exactly the same paths for status and uninstall.
`CODEX_HOME` is honored; if it selects a nondefault home, provide `--skills-home`.
Paths may contain spaces when shell-quoted. No executable Python code or trust
records need to be copied from the original workstation.

## Update an existing installation

Review and preserve local checkout changes before pulling. From the repository
root, update the source and preview deployment:

```bash
git pull --ff-only
python3 scripts/install-codex.py install --dry-run
```

Resolve any reported conflicts, then deploy and check the installed files:

```bash
python3 scripts/install-codex.py install
python3 scripts/install-codex.py status
```

For a custom profile, supply the same `--codex-home` and `--skills-home` paths used
for its original installation on every installer command. A Git pull updates
the checkout; the installer updates the deployed copies, including newly added
skills. Managed upgrades retire the old `project-verification` files and install
`testing-and-validation`, disable the mechanical review hooks, and retain the
global self-review instruction. If an old skill existed before bundle installation,
its original files are restored rather than deleted; preserve unique edits and
remove the obsolete discovered copy after confirming the replacement. Uninstall
can restore hook registrations that predated the original bundle installation.

For an older installation without bundle state, compare any
`project-verification` copy with `testing-and-validation`, preserve unique edits,
and remove the obsolete discovered skill only after confirming the replacement.
If hook registrations were manually changed or removed, reconcile the reported
state conflict before updating; `--replace` does not override hook conflicts.
Follow the activation checks below and the recovery guidance in
[MAINTENANCE.md](MAINTENANCE.md). Do not discard local edits or use `--replace`
merely to make an update succeed.

## Activate and verify in Codex

Installation is not proof of discovery or behavior. Use a fresh chat or restart
the appropriate Codex surface if it does not reload the installed files.

1. Inspect the global instruction file selected by that surface. Confirm the
   skill list includes the nine names once, with the intended paths.
2. Open the local `/hooks` interface, or the desktop hook review interface.
   Inspect and trust the generated definitions there. Never copy old trusted
   hashes or bypass trust as part of ordinary setup.
3. Confirm output filtering is enabled at `PreToolUse`. The bundle should not
   register the legacy self-review baseline or continuation hooks. Confirm the
   global handoff-limit hook is enabled at `Stop`. Unrelated hooks may remain.
4. Confirm the global instructions route implementation/self-review to
   `readable-code` and checks/long-running execution to `testing-and-validation`. Small tasks use inline plans and chat diagnoses; complex or
   continuing work, or explicit requests, use saved plans/investigations. In a
   real coding task, inspect whether the agent follows those instructions;
   absence of a mechanical hook does not prove review completion.
5. In a disposable test project, run one passing and one failing supported direct
   check through the agent. Confirm summaries, exit status, useful diagnostics,
   and saved log access. The check must execute once; unsupported shell forms
   should pass through. Follow the filter README's capture/runner exclusions.

The legacy self-review hook is optional and disabled by bundle installation,
including updates. Its source and standalone installer remain under
`hooks/self-review/` for deliberate opt-in; read that README before enabling it.
It can add a model continuation after file changes. A subsequent bundle update
may require reconciling that local override and will disable recognized review
registrations. The standing instruction remains the default review mechanism.

For no-model discovery diagnostics, the existing utility accepts your actual
Codex engine binary and a workspace path:

```bash
python3 hooks/check-output/runtime_status.py /absolute/path/to/codex /absolute/path/to/project
```

CLI wrappers and desktop engines can differ. Inspect the binary actually used
by your surface. This command queries the app-server hook interface; it does not
establish model compliance. See the filter's README for its deterministic runtime
smoke utility and optional integration flags.

## Use cleanup and handoff

Cleanup allows automatic skill selection from a natural-language request; an
explicit `$project-cleanup` invocation also works. Selection does not expand
the cleanup scope or turn an audit into permission to delete files.

| Request | Intended workflow |
| --- | --- |
| "Make a handoff" | Scoped cleanup of current work, affected documentation updates, then the handoff |
| "Do a full project cleanup" | Use project-cleanup across the project, with evidence and appropriate verification |
| "Do a full project cleanup and make a handoff" | Full cleanup, affected documentation updates, then the handoff |
| "Create the handoff only" | Inspect relevant state and write the handoff without preparation changes |

The [handoff skill](../skills/handoff-docs/SKILL.md) preserves essential
context before preparation and writes the final state afterward. Its default
cleanup stays within the current work and affected areas. Uncertain material
is retained, and substantial or blocked follow-up work is recorded rather than
preventing the handoff. The [cleanup skill](../skills/project-cleanup/SKILL.md)
provides the full procedure when cleanup is requested explicitly.

After updating, confirm both skills are enabled and cleanup permits automatic
selection. Discovery and metadata checks establish availability and policy;
they do not prove that an agent follows the workflow in a real task.

## Use project refactoring

After confirming discovery, invoke `$project-refactoring` for substantive code
or architecture restructuring. It prioritizes understandability and ease of
change, using clear responsibilities, testability, and simplicity where they
address an observed maintenance problem. Required behavior and compatibility
remain constraints. Read the [skill](../skills/project-refactoring/SKILL.md) for
its complete workflow.

For an assessment before deciding what to change:

```text
Use $project-refactoring to assess this project. Identify the most significant
difficulties in understanding, changing, and testing it. Recommend a focused
refactoring scope with concrete evidence and acceptance criteria. Do not change
code yet.
```

For implementation with a selected scope:

```text
Use $project-refactoring to refactor <component> so that <specific maintenance
task> is easier. Preserve its required behavior and public contracts. Inspect
the affected callers and tests, present a proportionate plan, then implement
and verify the change.
```

Discovery confirms availability; it does not establish that an agent follows the
workflow or that a particular refactor improves the project. Check the resulting
changes and the task's actual verification evidence.

## Optional settings and integrations

Review `integrations/codex/config.example.toml`, compare it with your installed
version's settings reference, and merge only selected fields into your existing
configuration. Retain your own model, permission, sandbox, and service choices.
Local project trust and hook trust must be established on each machine.

`instructions/git-workflow.md` preserves the original custom commit, PR, and
PR-monitoring preferences. In the inspected Codex app, the corresponding desktop
keys are `git-commit-instructions`, `git-pr-instructions`, and
`git-pr-watch-instructions`. Copy each section's text into its matching app field
when wanted. Other harnesses should load this guidance for Git tasks through an
appropriate native mechanism. Avoid injecting the same full text twice.

Linux completion notifications are optional and need a desktop notification
service plus `notify-send`; they are not part of the two hook systems. The settings
example describes an optional top-level notification command. Do not assume it
works in a remote or headless session.

Unity MCP requires a separately installed and running server and a local endpoint.
Browser/Node REPL wiring, bundled OpenAI plugins, app connectors, and their logins
belong to the chosen application's installation. Reinstall/configure those through
their supported mechanisms; do not copy original app binary paths or runtime env.
The optional `find-skills` origin and installed-content checksum are in
`integrations/optional-skills.json`; it is not installed by the bundle script.

## Development verification

Use your existing configured Python environment, or create a local development
environment and install `requirements-dev.txt`. It contains pytest only; the
runtime installer itself has no pip dependencies. Run each command separately
from the indicated working directory:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

Use that environment's interpreter (or activate it) for the commands below:

| Working directory | Command |
| --- | --- |
| Repository root | `python3 -B -m unittest discover -b -s tests` |
| `hooks/self-review/` | `python3 -B -m unittest -b test_hook` |
| `hooks/check-output/` | `python3 -B -m pytest -q tests` |

The existing filter README explains optional Ruff/mypy/Pyright, JVM, .NET, Unity,
Distrobox, and actual harness smoke checks. Record which checks executed and which
were skipped. Do not install every SDK or change a project's runner just to obtain
filtered output. Installed component READMEs may describe earlier upstream
verification; [VALIDATION.md](VALIDATION.md) records this repository's own results.

## Troubleshooting and removal

- **Conflict before install:** inspect the named file or registration. Preserve
  unique edits and resolve ownership; do not repeatedly force installation.
- **Skill missing or doubled:** inspect actual discovery paths and restart when
  needed. Keep one discovered version of each custom skill.
- **Hook listed but not running:** inspect enablement, trust, surface/version,
  absolute paths, interpreter access, and `/hooks` warnings.
- **No filtered output:** inspect the command's eligibility and tool identity.
  Shell pipelines, expansions, custom launchers, and some report/debug flags
  deliberately bypass filtering. Required unsupported commands remain valid.
- **No mechanical self-review prompt:** expected with the default bundle. Check
  the agent's review evidence against the global instruction. For a deliberately
  enabled legacy hook, consult its README for baseline and detection diagnostics.
- **Interrupted install:** ordinary write errors roll back applied writes.
  A killed process or machine failure may need the printed recovery backup;
  inspect local state before retrying. See [MAINTENANCE.md](MAINTENANCE.md).

Preview removal, then restore the bundle-managed files to their pre-install state:

```bash
python3 scripts/install-codex.py uninstall --dry-run
python3 scripts/install-codex.py uninstall
```

Removal preserves unrelated hooks/settings and refuses changed managed files or
registrations. Originals that existed before installation are restored; a
previously configured hook may therefore remain. Inspect `/hooks` afterward.
Empty directories and private recovery backups can remain. Keep backups until
recovery is no longer needed; do not commit them.

## Global handoff guard and project instructions

The installer registers `hooks/handoff-limit/hook.py` at global `Stop`. Review
and trust this definition locally in `/hooks`; existing output-filter trust does
not activate the new handler. The guard resolves the Git root from the session
working directory (or uses that directory outside Git) and checks
`docs/HANDOFF.md` when present. Projects without that file are skipped. Alternate
handoff paths are not automatically discovered.

Above 600 whitespace-separated words, the guard requests one correction. If the
continued turn still fails, it stops with a warning rather than looping. It
checks length, not relevance, and does not undo oversized writes. Remove old
project registrations that call `scripts/check_handoff.py --hook` to avoid double
execution; the script can remain available for manual checks. Hooks require local
trust and can be disabled, so installation is not proof of enforcement.

The global installer does not overwrite repository AGENTS.md files. Pull each
project separately for its tailored instructions and documents. DroneSortingProject
uses `feat/milestone2`; its [setup guide](https://github.com/Dzzz83/DroneSortingProject/blob/feat/milestone2/docs/setup-and-troubleshooting.md#handoff-word-limit)
explains the manual checker. There is no handoff CI workflow or DEBUG size checker.

Provider plugins, authentication, app preferences and machine-specific toolchains
still require their supported setup on the destination machine.
