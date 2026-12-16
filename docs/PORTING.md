# Adapt the workflow to another harness

The canonical policy and nine skill bodies are portable workflow content. Hook
protocols, registration, loading rules, permissions, and app settings are harness
features. The executable integration in this repository is Linux Codex. The
Claude Code and Gemini CLI mappings below are documentation-based starting points;
neither native integration has been installed or runtime-tested here.

## Identify the actual target

Record the harness/application, version, operating system, execution surface
(local CLI, desktop, IDE, or hosted), configuration precedence, and existing local
customizations. A model/provider name such as DeepSeek does not identify these
interfaces. Use that model's actual harness documentation and tool behavior.

Read existing instructions before writing anything. Back up files being changed,
preserve unrelated settings, and create a mapping from every bundle component to
its destination or a clearly stated gap. Verify current official documentation;
the mappings below can become stale.

## Instruction and skill mapping

| Concern | Codex | Claude Code | Gemini CLI |
| --- | --- | --- | --- |
| Global instructions | Default `~/.codex/AGENTS.md` | Personal `~/.claude/CLAUDE.md`; check current loading/import rules | Personal `~/.gemini/GEMINI.md`; verify current context configuration |
| Personal skills | Documented `~/.agents/skills`; this bundle preserves an existing working legacy Codex location | `~/.claude/skills/<name>/SKILL.md` | `~/.gemini/skills` or documented `~/.agents/skills` alias |
| Hook configuration | Codex home's `hooks.json` | Native `settings.json` hook configuration | Native `settings.json` hook configuration |
| Cleanup selection | `agents/openai.yaml`: `allow_implicit_invocation: true`; a cleanup request is still required | Preserve natural-language selection and the requested cleanup scope using native controls | Verify native selection controls; do not assume Codex metadata is enforced |

Use generated installation copies or native imports to keep a single maintained
policy source. Do not maintain manually divergent skill forks. Ensure the
new harness can discover supporting references at their relative paths.

Keep `research` limited to explicit research requests. Allow natural-language
cleanup requests to select project-cleanup while retaining its requested scope
and audit-only boundaries. An ordinary handoff includes bounded preparation and
affected documentation updates; full-project cleanup requires its own request,
and handoff-only requests skip preparation. Planning should preserve plan-only
requests; debugging must preserve diagnosis-only scope and the explicit
authorization requirement for workarounds. Do not turn skill installation into
permission to execute those workflows.

If native skill loading is absent, explain the limitation and provide explicit
on-demand loading of the requested skill's file. Do not concatenate all skills
into the global prompt or claim equivalent automatic discovery. Translate tool
names and invocation syntax only where necessary; preserve policy meaning.

The Git instruction document is supplementary guidance for Git workflows, not an
invitation to monitor a PR, merge, or publish without a user request. Map it to
the harness's relevant settings/rules rather than copying Codex desktop keys.

## Adapt the self-review hook

The default bundle uses the standing self-review instruction and disables this
mechanical hook. Port the hook only if the user explicitly wants the optional
continuation mechanism. Preserve these outcomes when doing so:

1. Record a project baseline for the real user turn.
2. Detect changes in that project without claiming authorship for every file.
3. Request one same-agent review against global/project rules and applicable
   original-task skills. Reuse an existing completed review.
4. Preserve scope, user changes, honest verification, and the loop guard.
5. Skip no-change discussion turns. Report missing baselines or detection errors
   honestly. Do not add global skill monitoring.

Claude Code documents `UserPromptSubmit` and `Stop`, but inspect their exact event
payload, session identity, synthetic continuation, output decision, and
`stop_hook_active` semantics before reusing code. Configure native registration
and resolve the correct global instruction path; the current script derives a
Codex `AGENTS.md` path from its own installed location.

Gemini CLI uses `BeforeAgent` and `AfterAgent` for related lifecycle points.
Translate baseline/session identity and continuation/retry semantics deliberately;
do not merely rename the events in JSON. Its documented hook timeouts are in
milliseconds, while the inspected Codex configuration uses seconds.

The baseline engine also uses Linux/POSIX filesystem, Git, and locking behavior.
An adapter for another OS must preserve those guarantees or describe its limits.

## Adapt the output filter

The current entry point understands Codex-style events and rewrites supported
commands to the shared runner. Another adapter must establish:

- The real shell tool name, command field, working-directory field, environment,
  and native pre-execution input-rewrite mechanism.
- Whether permissions are evaluated before or after rewriting. A filtering
  adapter must not silently expand tool authorization or bypass native controls.
- One execution of the original command with preserved arguments, environment,
  working directory, exit code, and failure diagnostics.
- Correct runner/script visibility, including shared-home containers where used.
- Intentional pass-through for unsupported shell syntax and runner options.

Claude Code documents `PreToolUse` with `updatedInput`; inspect permission-mode
interactions for the deployed version. Gemini CLI documents `BeforeTool` with a
tool rewrite contract; inspect its reference and actual shell tool schema.
The runner's adapters can remain shared where behavior matches. Introduce only
the entry-point translation required by an actual target; avoid inventing an
all-harness abstraction before verifying those interfaces.

If the harness cannot rewrite commands automatically, offer explicit use of
`runner.py -- <supported command>` and explain that this is manual filtering.
If it cannot resume on stop, retain the standing review instruction and report
the absence of the automatic reminder. Do not label either fallback equivalent.

## Verify before claiming support

Use disposable profiles and projects. Check skill discovery and invocation
boundaries, passing/failing commands, unsupported-command pass-through, original
exit status and one execution. For the optional review hook, also check no-change
turns, changed-file review, user-edited files, missing baselines, and one-pass loop
prevention. Exercise installation, updates, disabling, and removal without
changing unrelated settings. Retest the changed adapter,
not every unrelated SDK.

Record evidence in the validation document: structural checks, fixture-based
protocol checks, real harness interception, and actual model compliance are
different levels. State versions and skipped checks. Native trust or consent
must be established locally through the supported interface.

## Official references

- [Codex skills](https://learn.chatgpt.com/docs/build-skills) and
  [hooks](https://learn.chatgpt.com/docs/hooks).
- [Claude Code instruction files](https://code.claude.com/docs/en/memory),
  [skills](https://code.claude.com/docs/en/skills), and
  [hook protocol](https://code.claude.com/docs/en/hooks).
- [Gemini CLI skills](https://geminicli.com/docs/cli/skills/),
  [hooks](https://geminicli.com/docs/hooks/),
  [hook reference](https://geminicli.com/docs/hooks/reference/), and
  [GEMINI.md context](https://geminicli.com/docs/cli/gemini-md/).

Documentation mappings checked: 2026-12-09. Recheck consequential interfaces before
implementing a native adapter; this date does not establish runtime compatibility.
