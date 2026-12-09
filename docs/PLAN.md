# Portable agent workflow repository

## Goal and scope

Create a private GitHub repository that versions the user's personal agent
instructions, custom skills, self-review hook, check-output filter, and selected
settings. Provide enough setup context for a fresh agent to install the supported
configuration and adapt it deliberately to another harness.

This document records the approved implementation plan. Packaging and verification
results are recorded separately in `VALIDATION.md`. The repository is independent
of the project in which the original inventory was prepared.

Success means:

- The private remote contains the complete, maintainable source of the selected
  components, including existing tests, references, and installation utilities.
- A fresh Linux Codex installation can be configured from the checkout without
  copying credentials, runtime state, old installations, or existing trust grants.
- Existing unrelated configuration survives installation and updates. Repeating
  an installation does not duplicate hook registrations or skill discoveries.
- The setup guide explains prerequisites, installation, activation, verification,
  updates, disabling components, and recovery after a partial installation.
- Another agent can determine what transfers directly to its harness, what needs
  adaptation, and what is unsupported or not yet tested.
- Documentation distinguishes file installation, harness discovery, actual hook
  interception, and model compliance; one does not establish the others.

## Inspected inventory and export decisions

### Include the user's maintained workflow

| Component | Current source | Planned treatment |
| --- | --- | --- |
| Global instructions | `~/.codex/AGENTS.md` | Preserve the approved content as `instructions/AGENTS.md`. Keep repository contributor/setup guidance separate at the repository root. |
| Eight custom skills | `~/.codex/skills/` | Copy only `readable-code`, `implementation-planning`, `project-handoff`, `project-architecture`, `debugging`, `project-cleanup`, `research`, and `project-verification`. Preserve all supporting files. |
| Explicit cleanup policy | `project-cleanup/agents/openai.yaml` | Preserve Codex's explicit-invocation setting. Document equivalent controls or limitations for another harness. |
| Verification references | `project-verification/references/` | Include Python, Maven/Gradle, .NET, and Unity guidance with the parent skill. |
| Self-review hook | `~/.codex/hooks/self-review/` | Include `hook.py`, `install.py`, `test_hook.py`, and `README.md`, including the latest skill-aware prompt. |
| Active output filter source | `~/Documents/ChatGPT/Configuring ChatGPT and Codex/pytest-output-filter/` | Include source modules, installer, runtime status utility, README, and the complete existing test/fixture suite. This source matches every file in the active installation. |
| Hook registrations | `~/.codex/hooks.json` | Generate local registrations during setup. Document the three current event registrations rather than committing this user's absolute command paths as a reusable configuration. |
| Git-writing preferences | `desktop.git-commit-instructions`, `desktop.git-pr-instructions`, and `desktop.git-pr-watch-instructions` in Codex configuration | Preserve their text as a portable instruction document, with Codex setup instructions for the corresponding app settings. Avoid maintaining divergent copies. |
| Selected Codex preferences | `~/.codex/config.toml` | Create a reviewed example containing intentionally selected settings. Separate optional model, reasoning, presentation, permission, and notification preferences; do not install all settings blindly. |

The active output filter is installed at
`~/.codex/hooks/pytest-output-filter-028c36ce83ed244b/`. Its name understates its
scope: the code handles Python tests and static checks, JVM checks, .NET, and Unity.
The source directory includes utilities and tests omitted by its installer, so
export the source, not just the installed runtime directory. The source is
currently untracked in an initialized Git repository with no commits; preserve
that source folder while preparing the new repository.

The existing `find-skills` skill in `~/.agents/skills/` is third-party code, tracked
by a local skill-manager lock file as originating from `vercel-labs/skills`.
Record its upstream location and reproducible version/content information as an
optional dependency. Do not treat it as one of the eight authored skills or copy
the entire local skill-manager state. Any vendoring would also need attribution
and an inspected upstream license.

### Exclude local and generated state

Do not export authentication files, API keys, OAuth data, sessions/transcripts,
chat history, attachments, memories, databases, logs, caches, worktrees, generated
assets, application binaries, plugin caches, or temporary artifacts. Exclude
backups such as `AGENTS.md.before-*` and `hooks.json.before-*`, and inactive filter
installation directories.

Exclude existing project trust entries, hook trust hashes, absolute workstation
paths, and the app-managed Node REPL runtime configuration. These are not portable
setup inputs. Record optional Unity MCP, plugin dependencies, and Linux desktop
notifications in the guide when useful; do not copy app-owned runtime wiring or
assume another machine has those services. Use placeholders for local endpoints
or paths in examples.

## Proposed repository layout

Working name: `agent-workflow`. Proposed checkout:
`~/Documents/ChatGPT/agent-workflow`. Confirm the final name and GitHub
owner before remote creation; these choices do not affect the source inventory.

```text
agent-workflow/
  README.md
  AGENTS.md                       # instructions for agents working in this repo
  .gitignore
  instructions/
    AGENTS.md                     # canonical personal/global rules to install
    git-workflow.md               # existing commit, PR, and PR-watch preferences
  skills/
    readable-code/
    implementation-planning/
    project-handoff/
    project-architecture/
    debugging/
    project-cleanup/
    research/
    project-verification/
  hooks/
    self-review/                  # complete source, installer, and existing tests
    check-output/                 # complete filter source, utilities, and tests
  integrations/
    codex/
      config.example.toml         # selected preferences, without local state
  scripts/
    install-codex.py              # small orchestration utility if needed
  docs/
    SETUP.md
    PORTING.md
    MAINTENANCE.md
    PLAN.md
```

Keep this layout proportional: preserve the existing component installers and
tests where practical. Add orchestration only for the real gap of installing the
bundle consistently. Avoid a general configuration framework or a separate copy
of every skill for each harness.

## Portability approach

Keep the approved instructions and skill bodies as the source of truth. Install
or render harness-specific placement and metadata without changing their meaning.
Preserve progressive loading; do not concatenate all skill bodies into global
instructions. Keep research and cleanup limited to their intended explicit
requests, and retain the existing documentation destinations and authorization
boundaries.

The initial executable integration will target the current Linux Codex workflow.
The hooks use POSIX features such as `fcntl` and `os.getuid`, and their installers
currently assume `/usr/bin/python3`. Other operating systems require specific
validation or adaptation rather than an implied support claim.

For Claude Code and Gemini CLI, provide a concrete porting guide based on current
official documentation: instruction locations, skill discovery, invocation policy,
settings, lifecycle events, tool input/output, stop/retry behavior, timeout units,
permissions, and activation. A change of event name alone is insufficient. Neither
CLI is installed here, so mark these integrations as documented adaptation paths,
not installed or runtime-tested implementations. Add native adapters when a target
harness is selected and its behavior can be validated.

A model choice such as DeepSeek does not by itself identify the application that
loads instructions and executes tools. The setup agent must identify that harness
and version before deciding how to install hooks, skills, or settings. If required
capabilities are absent, report the missing automatic behavior and available
manual workflow explicitly. Do not silently claim an equivalent setup.

Official references inspected for this plan:

- [Codex skill authoring and discovery](https://learn.chatgpt.com/docs/build-skills):
  local skill directories, metadata, progressive loading, and invocation policy.
- [Codex hooks](https://learn.chatgpt.com/docs/hooks): configuration sources,
  local review/trust, hook schemas, and stop continuations.
- [Claude Code skills](https://code.claude.com/docs/en/skills): personal skill
  installation and `disable-model-invocation` for explicit-only workflows.
- [Claude Code instruction files](https://code.claude.com/docs/en/memory): user
  guidance and version-dependent instruction loading.
- [Claude Code hooks](https://code.claude.com/docs/en/hooks): lifecycle and
  tool-input rewriting contracts to inspect before adapting existing scripts.
- [Gemini CLI skills](https://geminicli.com/docs/cli/skills/): personal skill
  locations and the `.agents/skills` alias.
- [Gemini CLI hooks](https://geminicli.com/docs/hooks/): different lifecycle names,
  tool rewrite contracts, and timeout units.

Current Codex documentation identifies `~/.agents/skills` as the personal skill
location, while these eight skills are currently exposed from `~/.codex/skills`.
Before choosing installation destinations, check the actual installed Codex
surface/version and discovery. Preserve the working setup and prevent duplicate
same-name skills; do not perform an unexplained directory migration.

## Implementation steps and validation

1. **Prepare the independent checkout and source inventory.**
   Choose the final repository identity, create the checkout, and copy only the
   selected sources. Record source origins, active filter identity, and optional
   upstream dependencies. Keep existing source and installed files intact.
   Compare copied content against the inspected originals before portability
   edits. Inspect the staged file list and tracked content for credentials,
   local runtime state, and unwanted generated files. Add ignore rules as a
   backstop; use explicit selection rather than a whole-directory upload.

2. **Make Codex setup reproducible and reversible.**
   Install instructions, skills, and both hooks from the checkout. Generate
   command paths for the selected destination rather than reusing this account's
   home path. Support explicit target directories and a dry run for isolated
   testing. Preserve unrelated hooks/settings and stop on ambiguous conflicts.
   Back up files actually changed and record enough ownership information for
   safe updates and removal. Do not silently reset model or permission choices.
   Separate installing the canonical AGENTS.md from registering the self-review
   hook; its current standalone installer can insert an instruction rule.
   Keep a single owner for that rule and avoid duplicate instruction content.
   Confirm custom destinations resolve the global rules path correctly: the
   current hook derives it from its installed file location.

   Verify fresh installation, repeated installation, upgrades, preservation of
   unrelated settings, paths containing spaces, recovery from partial failure,
   and disable/uninstall behavior in disposable homes. Keep the active filter's
   installed naming convention where its existing ownership detection needs it.
   Preserve the self-review hook's project-only scope and loop guard; do not add
   monitoring of global skill files.

3. **Write the complete setup and adaptation guides.**
   README gives a short purpose, contents, and supported setup path. SETUP covers
   private-repository cloning/authentication prerequisites, required interpreter
   and Git versions, runtime versus development dependencies, each component's
   destination, configuration merging, dry run, install, local hook trust,
   reloading, discovery, and passing/failing smoke checks. Explain what optional
   toolchains, MCP services, and desktop notifications require separately.

   PORTING gives another agent an ordered procedure: identify harness/version and
   OS; inspect existing configuration; map global instructions and skill policy;
   adapt event schemas and command rewriting; preserve authorization and one-pass
   review semantics; verify supported behavior; report gaps. Include Claude Code
   and Gemini CLI mappings with official links and explicit testing status.
   Native hook trust and approvals remain local setup steps, not exported grants.

   MAINTENANCE explains editing the repository first, reviewing changes, deploying
   updates to installed copies, checking drift, preserving local overrides, and
   rolling back a Git revision plus affected local installation files. Explain
   which operations update source control and which affect live agents. Avoid
   duplicate policy text and unnecessary timestamps; accuracy takes priority over
   cache stability.

4. **Validate the assembled bundle.**
   Run existing checks from their component working directories using the
   project's Python environment:

   - In `hooks/self-review/`: `/usr/bin/python3 -B -m unittest -b test_hook`.
     Expect the existing behavioral tests to execute successfully. Their previous
     result is not a new execution result for this repository.
   - In `hooks/check-output/`: `python3 -m pytest -q tests` in an environment with
     pytest. Expect mandatory cases to pass; report actual optional skips. Use
     existing documented flags for real toolchain/container checks only when
     their prerequisites are present. Do not install every SDK merely to export
     a configuration repository.
   - Check skill metadata and reference resolution using an available appropriate
     validator. Validate config examples with TOML/JSON parsers. Report structural
     validity separately from correct skill activation.
   - Exercise the integrated install/update/removal cases from step 2. Verify
     supported passing and failing filter commands preserve exit status, run the
     original check once, retain diagnostics, and expose saved logs as documented.
     Reuse existing fixture/runtime utilities where possible.
   - Use a fresh disposable Codex workspace to verify hook discovery and actual
     interception where possible. Distinguish deterministic/runtime protocol
     checks from a real model following the review instruction. Do not infer
     Claude Code or Gemini CLI compatibility from Codex success.

   Perform the existing single focused self-review of task changes. Fix concrete
   issues and rerun only invalidated checks. No separate reviewer is required.

5. **Create and populate the private remote.**
   Inspect the final diff and exact tracked file set. Use an authenticated GitHub
   capability to create the repository with private visibility explicitly set.
   The installed `gh` CLI is a fallback because the currently exposed GitHub
   connector does not offer repository creation. Check authentication without
   exposing credentials. Create a conventional initial commit, push the reviewed
   source, and verify both private visibility and the remote commit/file listing.
   Never fall back to a public repository or push to an existing unrelated remote.
   Report the private URL, commit, verification outcomes, and remaining setup gaps.

## Execution decisions

- Repository identity: `Dzzz83/agent-workflow`, private.
- Checkout: `~/Documents/ChatGPT/agent-workflow`.
- Initial executable integration: Linux Codex; other harnesses have documented
  adaptation paths and require native validation before being called supported.
- The existing installations and original source folder are preserved. Publishing
  the repository does not deploy the bundle into the user's live agent profile.
- See `VALIDATION.md` for actual checks and remaining integration limits.

Original inventory date: 2026-12-09.
