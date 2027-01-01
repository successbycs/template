# Build a portable development standard and Delano pilot

This ExecPlan is a living document and must be maintained under `.agent/PLANS.md`.

## Purpose / Big Picture

Provide a small, versioned development standard that can be previewed and installed into a fresh or populated repository without replacing local instructions. Prove the installer on isolated fixtures and prepare a reviewable handoff for the Delano Astro pilot. Preserve the Python template and its existing bootstrap. The pilot is not proven until Delano applies and verifies the pinned revision.

## Progress

- [x] (2026-12-31) Confirmed Template target and clean checkout, inspected issue #49 and existing bootstrap; no open Template PR or issue handoff was found.
- [x] (2026-12-31) Built the portable standard, pinned-source installer and isolated CLI fixture tests; further review may identify needed changes.
- [x] (2027-01-01) Verified the Python template and installer locally and in Linux CI; configured different-model reviewer approved candidate `4fba8d6ffdf4381882bb178659ef2f11a4676f41` including the prior reviewed delta.
- [x] (2027-01-01) Previewed in a disposable Delano checkout and posted the pinned handoff with commands, conflict results and rollback to Template issue #49.
- [x] (2027-01-01) Integrated the corrected candidate in Delano PR #7; the repeat preview showed no changes, and local and CI checks passed.
- [ ] Complete remaining issue #49 proof examples and human review. Delano PR #7 is awaiting GitHub approval; no merge has occurred.

## Surprises & Discoveries

- Observation: `scripts/bootstrap_template.py` personalizes a Python template copy and rejects a populated non-template project; it does not implement portable standard adoption.
  Evidence: inspected `_build_plan` and its required paths.
- Observation: `uv` is not currently on the Windows PATH.
  Evidence: `Get-Command python, uv`; Python 3.12 was found. An isolated environment was subsequently installed as recorded below.
- Observation: After installing locked dependencies in an isolated virtual environment, full verification found three existing Windows failures in `tests/unit/test_check_markdown_links.py`: diagnostics used backslashes while tests require forward slashes. The installer tests passed except the Windows symlink test, which was skipped because symlink creation is unavailable.
  Evidence: `python scripts/verify.py`: Ruff passed; pytest reported 3 failed, 43 passed, 1 skipped. Normalizing the diagnostic path with `Path.as_posix()` addressed the cross-platform mismatch; the later rerun passed as recorded below.
- Observation: `python -m venv .venv`, installing `uv` into that isolated environment, and `uv sync --locked` succeeded. Full verification then passed on Windows after normalizing diagnostics.
  Evidence: `.venv/Scripts/python.exe scripts/verify.py`: Ruff lint and format passed; pytest 48 passed and 1 skipped; Markdown links passed. The symlink test skipped because Windows denied symlink creation; Linux/CI proof remains pending.
- Observation: The initial candidate `34bbde1ac186f3acecf32db75e3e58d7fc31e55f` passed GitHub Linux CI with 49 tests, including the symlink test. Its disposable Delano preview made eight additions and one marked `AGENTS.md` change; apply and a repeat preview reported no subsequent changes. That preview does not cover later changes.
  Evidence: Template CI run 53113880411 and local installer output; Delano base `56198aea417bb2c11c52e106de24daad432cdc3c`.
- Observation: Preliminary review requested GitHub template examples and visibility of mandatory local-rule conflicts. Windows checkout line-ending conversion also needed handling. Added portable templates, an explicit local-rule reconciliation acknowledgement, grouped managed-file conflicts, and line-ending-insensitive comparisons.
  Evidence: `.venv/Scripts/python.exe scripts/verify.py` after fixes: 50 tests passed, 1 Windows symlink test skipped, lint/format and Markdown links passed. A final different-model review and refreshed pilot preview remain pending; the preliminary reviewer could not attest model independence.
- Observation: Actual Delano adoption exposed a formatting interaction not caught by the installer fixtures: Prettier requires a blank line following the managed HTML comment. The initial adopted candidate failed Delano's format check.
  Evidence: On Delano bootstrap worktree, `npm ci --offline` using the normal cache completed in 16.50 seconds with zero reported vulnerabilities and `npm test` passed 8/8; `npm run verify` stopped at `AGENTS.md` formatting. Updated the managed section to match Prettier; the candidate and Delano application must be refreshed and verified again.
- Observation: Corrected candidate `4fba8d6ffdf4381882bb178659ef2f11a4676f41` passed Template Linux CI run 53114724593. Delano adopted it and the repeat preview had no changes. Its final reviewed head `f1f4f3b6829ee44e99f5216444e2c363f0b79ec2` passed local full verification and CI run 53115235588. Independent review initially requested exact Node and npm pins; the fix was reviewed and approved.
  Evidence: Template PR #50 and Delano PR #7. Configured reviewer models were `gpt-5.6-luna` for Template and `gpt-6.1-terra` for Delano; serving identities were not independently verified. Neither agent report is a submitted GitHub approval. Automatic review rejected the Delano merge because the required GitHub approval was absent.

## Decision Log

- Decision: Keep the portable standard and its installer separate from the existing Python bootstrap.
  Rationale: A populated Astro repository must not receive or rename Python template files.
  Date/Author: 2026-12-31 / Codex.
- Decision: Make managed changes explicit and fail closed on existing or edited managed content; preserve local repository rules.
  Rationale: Adoption and upgrades must not silently overwrite local work.
  Date/Author: 2026-12-31 / Codex.
- Decision: Read the approved standard files from the specified full Git commit, not from the source working tree.
  Rationale: The pilot must be reproducible from a pinned revision even if that checkout later contains edits. Require a locally available commit and Git; never fetch implicitly.
  Date/Author: 2026-12-31 / Codex.
- Decision: On first adoption into a repository with existing instructions, report that mandatory rules require human or builder reconciliation and require `--confirm-local-rules` on apply after that review. Supply GitHub template examples for manual adaptation rather than overwriting local templates.
  Rationale: A text parser cannot reliably decide whether natural-language rules conflict; local ownership must remain intact.
  Date/Author: 2027-01-01 / Codex.

## Outcomes & Retrospective

The standard is implemented and pinned in the reviewed Delano bootstrap branch. Local and CI checks passed, and adoption was demonstrated with an idempotent repeat preview. Delano is not merged because its required GitHub approval is absent. Template #49 retains proof-example and human-review work; customer product outcomes are not yet proven.

## Context and Orientation

The target is `successbycs/template` at base `a9b79055a882b7b7332c988581e9167b180066d1`, on branch `issue/49-portable-development-standard`. The companion pilot is `successbycs/delano`, PR #7 at `56198aea417bb2c11c52e106de24daad432cdc3c`. Template owns the portable files and installer; Delano owns its own integration. `AGENTS.md`, `.agent/PLANS.md`, `docs/harness/GITHUB_ISSUE_WORKFLOW.md`, `docs/harness/DEFINITION_OF_DONE.md` and `docs/architecture/DEPENDENCY_POLICY.md` govern this work. Existing Python verification is `scripts/verify.py` after locked dependency installation; `scripts/bootstrap_template.py` remains untouched. Do not use credentials, paid services, production deployments, external sends, or automatic runners.

## Plan of Work

First create `development-standard/v1/` with portable delivery principles, concise planning and review guidance, and an Astro/npm/Cloudflare dry-run profile. Retain local commands, protections and instructions. Then add a standard-library Python installer under `scripts/` with explicit target and local source, preview by default and intentional apply. The installer owns only a dedicated managed directory and a bounded marked section in `AGENTS.md`; track the source version and content hashes to detect local edits. Reject symlinks and paths escaping target. Do not modify unmarked local instructions or workflow files.

The installer will copy only a fixed allowlist from `development-standard/v1/` into `.development-standard/`. A state file at `.development-standard-state.json` records the pinned commit, managed file hashes, and managed `AGENTS.md` section hash. It will calculate the complete proposed result and reject conflicts before writes: an unmanaged destination file, an edited or missing managed file, invalid or duplicate markers, an altered managed section, or a symbolic link in a managed target path. Unmarked `AGENTS.md` text remains byte-for-byte content apart from the added separator and marked section. A changed revision with identical content changes only recorded revision; reapplying the same revision creates no diff. State loss is a conflict, not permission to take over existing files. Apply writes temporary sibling files and replaces destinations only after preflight; an I/O failure can still leave a partial application and must be reported for manual reconciliation.

Next, add disposable fixtures in `tests/unit/` for fresh and populated targets, preview, repeat apply, edited content conflicts, version changes and rollback. Use real CLI invocation for operational proof. Add guidance for Windows and Linux commands, exact upgrade and rollback procedure, and the Delano pilot without hardcoded machine paths. Review the outcome against the original issue, then preview in a disposable Delano checkout. Treat the Template revision and Delano base as immutable inputs; record actual results, limitations, timing and proposed diff before any integration.

Reference audit: ShortList's `AGENTS.md` uses issue/branch/proof and different-model review; adapt those while leaving its product, release and label rules out. Shipright's `AGENTS.md` uses a short issue plan and SHA-bound material review; adapt those while leaving model defaults, API-based review, publication machinery and home-directory paths out. Template's `AGENTS.md` retains its own target, ExecPlan and quality rules. Local reference folders were unavailable; GitHub files were read directly. Operational CI and additional reference evidence remain to be checked.

## Concrete Steps

From the Template checkout, run `python -m pytest tests/unit/test_development_standard.py` for fixtures and CLI tests, then the repository's full `python scripts/verify.py` in its locked Python environment. A successful preview reports changes without modifying the target; apply creates only approved managed paths; repeat reports no changes; edited managed content is reported as a conflict. Record actual command outputs and timings here. If the locked environment cannot be obtained, record the failed prerequisite and do not claim full verification.

For the pilot, clone or copy Delano PR #7 into a disposable directory; run the installer with explicit source and target and no apply flag, inspect the diff and conflicts, then test apply and a second preview on that disposable checkout. Actual Delano branch integration occurs only after the candidate is pinned and independently reviewed.

## Validation and Acceptance

Fixtures must cover fresh install, populated existing instructions, read-only preview, idempotent reapply, modified managed content, path escape, version upgrade and rollback. Existing Python tests and full verification must still pass. An independent reviewer examines the final Template SHA. The CLI is exercised as a real process against isolated directories. Delano adoption additionally requires actual quick and full checks and a different-model review on its final head. Neither fixtures nor a preview prove adoption. Customer ownership, live delivery and production launch remain out of scope.

## Idempotence and Recovery

Preview makes no writes. Apply refuses conflicts before writing; a repeat with identical source produces no changes. Version upgrades require an unchanged managed baseline. Back up target changes using Git before applying; revert the commit or restore the recorded pre-install state to roll back. Do not overwrite unrelated or private files. A failed or partially written operation must be reported and reconciled before retry.

## Artifacts and Notes

Template #49 specifies the shared standard and handoff; Delano #1 and PR #7 specify the pilot. No handoff or Template PR existed when this plan began. Evidence, timings and exact commit identifiers will be recorded here as they become available.

## Interfaces and Dependencies

The installer accepts an explicit existing target directory, an explicit local standard source, preview or `--apply`, and an immutable source revision recorded in state. It uses only Python's standard library. Managed state lists paths and hashes; repository-owned files remain outside that list except for a bounded marked section in `AGENTS.md`. No network access is needed for adoption or everyday builds.
