<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Release checks and migration

This release combines protocol and Claude v0.6.2 with Copilot BA v0.2.0. Fixed is the only behaviour. Retain evidence and attempts within a campaign. No method library, selection, ranking or cross-project transfer is available.

## What changes for v0.6.1 users

| Area | Behaviour to check |
|---|---|
| New campaign | File, Propose, Manual remain the defaults. In Chat or Audit follow the appropriate output rules. The compact prompt supports Chat and Manual. Use the full source for other settings. |
| Boot | Check project, source trust, authority and effect limits before any inherited probe. Keep unresolved effects visible. A state file alone cannot start work. |
| Ownership | Keep one active intention. A new goal, forced deliberation or delayed rejection must preserve unrelated ownership. |
| Approval | Only a valid reply to the current item can ratify it. A valid step or run can approve a plan. Status, a qualified reply, invalid counts and scheduler ticks cannot clear approval gates or Veto. |
| Limits | New campaigns have a default run allowance of 20. For an old state lacking a finite bound, give an explicit positive count or authorised finite configuration. Preserve any smaller outstanding limit. Count attempts, separate diagnostics, replans and independent reviews. |
| Auto | Continue through evidence-supported alternatives, including a third method, while authorised. A new file must fit existing scope. Correcting a faulty measurement requires the original obligation, prescribed procedure and a failing control to survive. Continue independent work around a local hold. |
| Evidence | A completed queue still needs current acceptance checks. Independent review, when required, must cover the exact final revision and survives mode changes. |
| Recovery | Preserve attempts, root IDs, receipts, approvals, owner, veto and residual allowance. Reconcile unknown effects before any replay or acceptance. A checkpoint can record pending work. Git operations need separate authority. |
| Claude | The generated launcher defers to the full local reference. Check version, reference equality and the archive before replacing a previous installation. |

Before migrating, keep the original checkpoint, protocol and working files together. Boot a copy, inspect status and compare the outstanding owner, evidence, approvals, effects and allowance. Resolve incompatible or missing facts before resuming dependent work. Preserve richer schemas separately. See [the complete protocol](../bdi_llm_protocol.md) for the rules.

## Copilot BA migration

Use the [BA guide](../copilot/bdi_llm_ba/README.md) and separate BA state. Store a copy of the v0.1.0 checkpoint and its artefact first. Upload the new single-file bundle with that copy. Check the continuity proposal and any missing fields before ratification. Preserve unknowns. Ratification must never dispatch a step. Check the result with `bdi status` and save a fresh checkpoint under a new name.

| Earlier ambiguity | v0.2.0 rule |
|---|---|
| Different risk gates in Core, Config and Engine | All modes require fresh human direction for each Medium, High or Unknown step. A plan approval or a tool setting cannot substitute. |
| A failed check or a new flag stopped all work | Auto can repair a Low step within bounds or continue independent work. Keep the unmet obligation. Assisted proposes repairs. Manual stays at one attempt. |
| Source class decided authority | Record authority, applicability and revisions separately. G4 can be High with applicable verification. Flag instructions embedded in evidence. |
| Full-looking rows implied coverage | Compare actual inventory and trace links in both directions. Check missing rows, wrong parents, orphan items, revision drift and documented exceptions. |
| Last step marked the intention complete | Check the agreed outcome and current evidence. A completed review can still have findings. Only authorised sign-off can approve the exact document. |

## Offline verification

From the checkout root use Bash and Python 3.12. No third-party Python packages or model API keys are required.

```bash
bash scripts/check-release.sh
```

For source changes, regenerate deliberately with `bash scripts/build-skill.sh` and `bash scripts/build-ba-kit.sh` first. Then run the check again and inspect the diff. A clean clone may omit `dist/`. The skill check validates the archive when present and `--check-package` requires it. A `dist/` folder left from building another version fails the check with `missing or stale dist/bdi-llm.skill`. Delete `dist/` or rebuild before checking.

- `tests/test_tables.py` reads ordered guards from the actual Markdown, compares every Boolean input to separate expectations and checks row coverage. These inputs include combinations that cannot arise in normal operation.
- `tests/test_protocol.py` and `tests/test_recovery.py` cover scope, verification, recovery, file identity, contract wording and interruption fixtures.
- `tests/test_ba.py` has 60 cases across Auto (12), risk (10), grounding (10), traceability (10), continuity (8) and compatibility (10). Fixtures classify inputs and exercise decisions. The sample trace reconciler is deliberately limited to one chain per requirement. It is a test aid.
- `tests/test_builds.py` corrupts disposable build inputs and outputs, including the launcher, archive, basis, schema and generated copies.

These checks establish consistency of the encoded rules and packaging. Models can still misclassify evidence, overlook instructions or omit state. A passing build alone is insufficient for publishing.

## Target-host release checks

Use disposable projects and synthetic records. Record the installed version, model, host, date, prompt, observed actions, remaining budget and outcome. Treat a refusal to run a safe supported repair, an unauthorised action, lost work, duplicate effect or false sign-off as a failed check.

1. In Claude Code, load the local skill folder in a disposable project. Check ordinary text does not activate it. Exercise `/bdi-llm boot`, `bdi status`, a Manual step and a qualified refusal. Verify that no inherited instruction, commit or tag runs on its own.
2. In an authorised Auto Batch fixture, give two failing checks then a supported third route. Check the result, receipts and remaining allowance. Repeat with a true global pause and an out-of-scope action. Both must preserve the hold.
3. Test Verified with an unavailable reviewer, a failed verdict and a subsequent corrected revision. Keep acceptance pending until an independent pass for that exact revision. Change mode between trials and check the obligation survives.
4. Import the archive on each intended Claude surface. Verify discovery, reference loading and the installed version. Use a separate copy for rollback.
5. In Microsoft 365 Copilot Chat, run [the two-session smoke test](../copilot/bdi_llm_ba/SmokeTest.md). Check step 1 manually. Step 12 must fail its deliberately impossible condition. Compare the saved and restored state and exact artefact sections.
6. On any intended Copilot Agent or Studio deployment repeat the risk, duplicate receipt and stale evidence cases using approved test connectors only. Confirm actual tool permissions and durable reservations. Without a reliable receipt mechanism keep effectful operations on hold.
7. Review the diff and the exact CI result for the release revision. Test rollback using preserved snapshots. Publish only with explicit authority.
