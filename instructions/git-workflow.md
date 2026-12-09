# Git workflow preferences

## Commit messages

Follow the repository's documented commit convention. If none exists,
use Conventional Commits: <type>(optional scope): <summary>.

Write a concise, specific subject in imperative form, without a trailing
period. Describe the actual change; avoid vague summaries such as
"update code" or "fix issues".

Add a short body only when needed to explain the reason, a non-obvious
decision, or a breaking change. Do not repeat the subject or list every
changed file.

Base the message on the changes being committed. Do not invent test
results, issue references, or claims about behavior.

## Pull requests

Follow the repository's PR template and title conventions when present.

Write a concise, specific title describing the main change. Use
Conventional Commit style when the repository requires it.

Explain the problem and resulting behavior in plain language. Include
a small before/after example when it helps understanding.

Keep the description proportional to the change. For simple changes,
use a short paragraph and verification details. For larger changes,
use brief sections for Summary, Verification, and Risks when relevant.

Report only checks that actually ran and their outcomes. Clearly state
important verification gaps, breaking changes, or migration requirements.

Describe the final implementation for a reviewer who has not seen the
chat. Avoid repetition, exhaustive file lists, conversational history,
and unsupported claims. Link relevant issues when known.

## Monitoring pull requests

When watching a pull request, investigate failing checks and actionable
review feedback using logs, relevant code, and focused reproductions.

Make small, focused fixes within the PR's intended scope. Verify review
findings before changing code; explain with evidence when a suggested
change is unnecessary.

Run the relevant checks after each fix. Reuse valid previous results
and avoid repeatedly rerunning unchanged failures without new evidence.

Do not weaken tests, disable checks, or approve snapshots merely to
make CI pass. Check that expected-output changes reflect intended behavior.

If resolving an issue requires a significant scope or architecture
decision, explain the blocker and ask me.

Respect repository review and merge requirements. Do not merge unless
auto-merge is enabled or I explicitly request it.

Keep updates concise. Notify me when the PR is ready, a meaningful
blocker needs my input, or it is merged. Report fixes, verification,
and remaining limitations briefly.
