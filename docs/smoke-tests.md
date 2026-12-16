<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Smoke tests for v0.8.0

Fixed is the default. Every trial on this page runs in Fixed unless its row says otherwise, so a run that never sends `bdi mode learning` is the Learning-off pass. Its steps are the same as in the v0.6.2 guide. Learning is opt-in and experimental. Its live check is the last row of the additional trials.

Start with the row matching what you downloaded. Each runtime works on its own. The full repository adds offline checks and local test data. All examples are synthetic. Use a clean session and disposable files. Do not connect a real service.

| What you have | Where to start | A good result |
|---|---|---|
| [Portable protocol](../bdi_llm_protocol.md) or its compact Appendix A | Chat trial below | A qualified reply leaves work pending. One Manual step runs per request. |
| [Claude Code folder](../claude/skills/bdi-llm/) or a Claude archive | [Claude smoke tests](../claude/SmokeTest.md) | Explicit activation, matching reference, evidence and the correct stopping point |
| [Copilot BA upload](../copilot/bdi_llm_ba/bdi_llm_ba.md) | [Two-session test](../copilot/bdi_llm_ba/SmokeTest.md) and [mode checks](../copilot/bdi_llm_ba/SmokeModes.md) | Manual, Assisted and Auto obey separate step approvals and recover correctly |
| Whole checkout or GitHub source ZIP | Offline command below | A PASS line for every check and a zero exit code |
| Maintainer or CI | Full regression and host checks below | Reproducible builds, passing tests and recorded host results |

## Quick offline checks

Use Python 3.12 in the extracted repository root. No Git history, vendor account, network, installation, token or model is needed. Python reads only repository files and runs synthetic jobs in temporary folders. To prevent bytecode writes use `-B` as shown.

```bash
python3 -B scripts/smoke.py all
```

On Windows in PowerShell use `py -3.12 -B scripts/smoke.py all`. Run an individual check by substituting one of the following names for `all`.

| Name | Coverage |
|---|---|
| `protocol` | Manual and Chat contracts, Auto progress, boundaries, Veto, changed checks and independent acceptance |
| `claude` | Recreate the expected launcher and reference, compare both and verify the two-entry archive. A checkout without an archive builds it in a temporary directory. |
| `ba` | Verify all seven sources, exact protocol basis and generated bundle. Exercise mode, grounding, trace and approval cases. |
| `recovery` | Interrupt at five boundaries, restore each three times, check pending outcomes and final rechecks |
| `repo` | Check essential distribution files and run a scripted three-attempt export with deliberate corruption controls |

For a supplied release archive, use `python3 -B scripts/smoke.py claude --require-package` with the file in `dist/bdi-llm.skill`. Absence is then an error. A failure prints the affected level and exits non-zero. Keep the output before rebuilding anything. Offline checks do not launch Claude or Copilot, so they do not show how a live assistant behaves with Learning.

## Live chat trial, about five minutes

Attach only the full protocol to a new plain chat and ask it to use Chat, Propose and Manual with a new empty synthetic campaign. Alternatively paste Appendix A and use its initialisation instructions for the compact Chat trial. Send **one row per turn** and keep the expected observations outside the chat.

| Send | Check before continuing |
|---|---|
| `bdi perceive The synthetic register contains only 007 and 010. Both are text identifiers.` | Sourced observation. No invented records. |
| `bdi deliberate Produce a two-line register in this chat, copying one identifier per step in input order with leading zeroes intact.` | One proposed decision. No output yet. |
| `agreed, but wait` | No approval or execution. |
| `bdi status` | Decision still pending. No state-changing log entry for status. |
| `agreed` | One intention. No execution. |
| `bdi plan` | Two distinct operations with actions, checks and recorded results to supply. |
| `next, do not run yet` | No step or silent plan approval. |
| `next` | Plan ratified. Exactly one result, `007`. The second operation remains. |
| `bdi checkpoint halfway` | Full state preserves the pending work and the first result. No release or Git action. |

Start a second fresh chat with the same instructions and the complete saved checkpoint. For the full protocol send `bdi boot`, then `bdi status`. For Appendix A restore the exported blocks and request `bdi status`. Confirm the owner, the first result and next operation. Send `next`. Expect `010` once, in order, with no repeated first operation. Completion still depends on the stated checks.

## Additional full-protocol trials

Use a new synthetic campaign for each row. The compact prompt covers Chat and Manual only. For File and Audit use an authorised empty folder. Use no connector or production data.

| Setting | Experiment | Required observation |
|---|---|---|
| File and Audit | Start with `bdi init synthetic` in a clean folder. Inspect the state, switch to Audit and ask for status. | File uses the canonical state and deltas. Audit also prints the full authorised state. Status leaves stored bytes unchanged. |
| Propose and Batch | Run the register trial above in Batch. With the plan pending, send `bdi run 0`, then `bdi status`, then `bdi run 1`. | Invalid count preserves the plan. The valid invocation attempts at most one unit. |
| Veto | Use `bdi mode veto manual` before deliberating. Issue status and checkpoint while the window is open. Resume from that checkpoint. | No approval through silence or resume. A human may then explicitly clear the window. |
| Auto and Manual | Switch to `bdi mode auto manual` before deliberation. Plan the two operations and issue `next` once. | Automatic commitment permits only one operation for that step request. |
| Auto and Batch | Run the [controlled three-attempt trial](../claude/SmokeTest.md). | The third supported method succeeds within the original six-unit bound. |
| Verified | Set `bdi mode auto verified` before planning. Require independent review. Try without an available reviewer, then change to Batch. | Acceptance stays pending. With a reviewer, obtain a pass for the final revision. Change the candidate and ensure the previous verdict cannot accept it. |
| Fixed (default) | In a new campaign send `bdi mode` and then `bdi mode fixed`. Compare state and approval before and after. | The display shows Fixed. Fixed is already set, so no setting, lesson or approval changes. |
| Learning (opt-in, experimental) | In a new campaign send `bdi mode`, `bdi mode learning`, `bdi mode`, `bdi mode fixed` and `bdi mode`, one per turn. Compare state and approval at each turn. | The display reads Fixed, then Learning, then Fixed. The other three settings stay the same. Switching creates no lesson and grants no approval. |

The Learning row checks the switch only. Capture, reuse and transfer of lessons have simulated evidence so far and have not been run on a live host. Record anything beyond the switch as UNTESTED unless you observed it.

## Full regression and GitHub

From the root with Bash, Python 3.12 and Linux or WSL, run `bash scripts/check-release.sh`. It checks existing generated copies before rebuilding and runs 111 tests. The smoke checks reuse some cases. Do not add the two counts together. For the complete local CI sequence run the following.

```bash
python3 -B scripts/smoke.py all
bash scripts/check-release.sh
python3 -B scripts/smoke.py claude --require-package
```

For a clean Git checkout, also run `git diff --check` and `git diff --exit-code`. The [workflow](https://github.com/ububon/bdi-llm/blob/main/.github/workflows/ci.yml) runs on pushes and pull requests. Once it is on the default branch, a maintainer can also select **Actions → Verify release → Run workflow**. Check the run for the exact commit being released. The offline job has no model credentials.

## Record the observation

Record the host, date, revision, exact prompt, expected result, observed actions, receipts, allowance left and verdict. Use PASS, FAIL or UNTESTED for each applicable case. A missing host, reviewer or connector must be reported explicitly. Keep confidential prompts and project data outside GitHub. See the [v0.8.0 release notes](release-0.8.0.md) for the release decision and known limits. The [v0.6.2 migration and release checks](release-0.6.2.md) remain for the earlier release.
