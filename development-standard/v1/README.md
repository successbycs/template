# Portable development standard v1

These files are managed by the Template installer. Local instructions and stronger repository rules take precedence. The installer is a deliberate, local operation: it uses a full Git commit ID in a local Template checkout, previews by default and never fetches a network dependency. Review a preview and resolve conflicts before applying.

From a shell with Python and Git installed, replace the example paths and revision with real values:

```text
python <template>/scripts/install_development_standard.py --source <template> --revision <40-character-commit> --target <project>
python <template>/scripts/install_development_standard.py --source <template> --revision <40-character-commit> --target <project> --apply
```

The same commands work on Windows PowerShell and Linux; quote paths containing spaces. The revision must exist as a commit in the source checkout. Files are read from that commit, not its working tree. The installer manages `.development-standard/`, `.development-standard-state.json`, and a marked section in `AGENTS.md`. It reports additions, modifications and skips, and refuses existing unmanaged files, modified managed files or changed managed markers. When existing local instructions are present, reconcile any conflicting mandatory rules, then add `--confirm-local-rules` to the apply command. Its on-demand bootstrap and review briefs are in `skills/`; use an equivalent local skill when one already exists. Portable GitHub template examples and adaptation guidance are in `github/`. Keep product files, secrets and workflow settings under local ownership. A repeat application of the same revision makes no changes.

For an upgrade use a reviewed newer full commit ID and preview again. Commit the original adoption before upgrading, then use Git to revert the upgrade commit for rollback. Do not reset unrelated work. The command needs no private repository access once the pinned commit is available locally.

New-project goal: “Deliver the authorised outcome using the pinned local development standard, existing repository rules, scoped checks and one independent review.” Existing project: preview the installer against a clean checkout, review conflicts and the diff, apply intentionally, and verify again. For the Delano pilot, retain artist isolation, customer ownership, mock-only enquiries and dry-run-only deployment. A preview is not adoption.
