# Maintain and recover the workflow

## Source control and deployment are separate

Edit this checkout first. Review the diff and run affected checks, then commit and
push changes. A Git push does not modify installed agent files; the bundle
installer deploys copies. Editing installed files does not update this checkout.

Use the small repository `AGENTS.md` for contributor/setup behavior. The global
file to install is `instructions/AGENTS.md`; do not confuse the two. Skill bodies
and references remain under `skills/`. Keep optional settings as examples.

## Check drift and deploy an update

After fetching and reviewing a desired Git revision, run from the checkout root:

```bash
python3 scripts/install-codex.py status
python3 scripts/install-codex.py install --dry-run
python3 scripts/install-codex.py install
```

Use the original custom destination flags if applicable. Status reports local
edits, missing managed files, source changes, and hook-registration drift. Exit
status 1 means differences or no recorded installation, not a successful check.

Installation refuses conflicting local edits by default. Copy valuable local
changes back into the checkout and review them, or explicitly choose replacement
with `--replace`. Local hook modifications and duplicates require manual
reconciliation. Keep personal overrides in the existing configuration; the
installer never writes `config.toml`.

The bundle keeps self-review in global instructions and disables recognized
mechanical review registrations on install/update. It preserves their original
registrations for reversible uninstall. If a managed registration was locally
edited or removed, reconcile the reported conflict before updating; do not use
`--replace` to bypass hook ownership checks.

The verification skill is now `testing-and-validation`. Recorded installations
retire owned files from `project-verification` during update. Pre-bundle originals
are restored rather than deleted; inspect those and any unmanaged legacy copy for
unique edits before removing the obsolete skill from discovery.

The documentation skills have also been renamed: `implementation-planning` →
`planning`, `project-handoff` → `handoff-docs`, and `project-architecture` →
`architecture-docs`. The current checkout is authoritative for names and contents.
The installer discovers its skill directories rather than a fixed list. Recorded
updates retire owned old paths; pre-bundle originals may be restored. Inspect
unmanaged copies of the old names before removing them, and confirm that only
the intended current skills remain discoverable. Do not copy a whole Codex home
to migrate credentials, profiles or hook trust.

An output-filter source change creates a new content-addressed runtime directory
and updates only the owned hook group. Files owned solely by the previous bundle
deployment are restored/removed according to their recorded originals. Unrelated
or older pre-bundle installations are not bulk-deleted. Recheck local hook trust
and reload/discovery after updates.

## Backups and partial failure

Installation state lives under the selected Codex home's `agent-workflow/` folder,
which is private to the user. It records managed file hashes, original contents,
and owned hook registrations. Recovery snapshots in `backups/` contain the bytes
present before a transaction, encoded as base64 in JSON and keyed by absolute
local path. These snapshots may include private local configuration; never push
them or the installation state.

Ordinary write failures restore already-applied writes. A killed process, disk
failure, or concurrent manual edits can require recovery. Stop other installation
attempts and inspect the recorded state and latest snapshot. Restore only affected
files and merge hook registrations with any newer unrelated changes. A backup's
`null` value means the path did not exist before that transaction. An agent can
decode a selected entry with Python's `json` and `base64` modules; do not execute
backup content as code or restore all old configuration indiscriminately.

The installer deliberately has no silent force-removal of locally edited files.
If rollback itself fails, preserve the snapshot and report the affected paths.
Do not describe a failed or interrupted installation as verified.

## Roll back a source change

Check out the previous reviewed commit in this repository, inspect the diff, and
run the installer with the same destinations. Source rollback does not reverse
later external changes or authorize overwriting local edits. Use status/dry-run
and reconcile conflicts. Rerun checks affected by the rollback.

To remove the bundle instead, use `uninstall --dry-run`, then `uninstall`. It
restores files and owned hook registrations that existed before the first bundle
installation while preserving unrelated hooks. Therefore previously installed
copies may remain active. Inspect the native hook UI and skill locations after
removal. Keep recovery snapshots until no longer needed; remove them manually
when confirmed disposable.

## Adding a harness or dependency

Follow `PORTING.md`, keep shared content authoritative, and add only the adapter
required by a real target. Record support in `VALIDATION.md` with versions and
actual results. Do not promote a documentation mapping to tested support.

For a third-party skill, inspect upstream content and its license. Pin a reviewed
revision and verify content before installing; metadata in `optional-skills.json`
identifies the originally installed file but is not an upstream commit pin.
Bundled provider plugins should be reinstalled through their supported mechanisms,
not copied from app caches into source control.

## Global handoff limit

The installer owns a global Stop handler at `hooks/handoff-limit/hook.py`.
Review/trust new definitions locally. Remove duplicate project handoff handlers
before activation. Existing legacy self-review Stop registrations are replaced
by the size guard; instruction-based self-review remains separate. The hook skips
projects without `docs/HANDOFF.md`. Run its focused tests from
`hooks/handoff-limit/` with `python3 -B -m unittest -b test_hook`.
