<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Release notes, checks and known limits for v0.8.0

This release combines protocol and Claude v0.8.0 with Copilot BA v0.3.0. Fixed is the default and behaves as it did in v0.6.2. Learning is opt-in and experimental. Read the known limits below before relying on it.

## What changes for v0.6.2 users

| Area | Behaviour to check |
|---|---|
| Default | A new campaign starts in File, Propose, Manual and Fixed. Fixed never retrieves, applies, captures, scores or retires a lesson. Scope, approval, verification and recovery work as in v0.6.2. |
| Existing state | A v0.6.2 state has no learning setting, which means Fixed, and its lesson ledger starts empty. Migration happens once, logs the source version and keeps evidence, IDs, approvals, owner, limits and holds. |
| Turning Learning on | Learning starts when you send `bdi mode learning`, when a new campaign inherits it as described below, or under a standing transfer policy you authorised. `bdi mode fixed` turns it off and keeps existing lessons inert and intact. The switch grants no approval. |
| Lessons | In Learning, a verified repair can yield one method as *when → do → check*. It becomes eligible once its result is accepted. `bdi plan` records the ordinary outline first and then consults at most `lesson_limit` lessons (default 10). `bdi park Mn` retires one. |
| New campaigns | `bdi init` over a live Learning state keeps Learning on and carries the eligible lessons, each unconfirmed, unless `transfer_scope` is `local`. Goals, tasks, permissions and approvals never carry. |
| Authority | A lesson advises and never authorises. Learning changes no model weights, goals, rules or gates. |
| Claude | Check that the installed version reads 0.8.0 and the bundled reference matches before replacing a v0.6.2 installation. Keep the v0.6.2 archive for rollback. |

Before migrating, keep the original checkpoint, protocol and working files together. Boot a copy, send `bdi mode` and confirm Fixed. Then compare the owner, evidence, approvals, effects and allowance. See §3 Axis E, §4.13 and §5.9 of [the complete protocol](../bdi_llm_protocol.md).

## Copilot BA migration

Use the [BA guide](../copilot/bdi_llm_ba/README.md) and separate BA state. Store a copy of the v0.1.0 or v0.2.0 checkpoint and its artefact first. Upload the new single-file bundle with that copy and review the migration proposal before ratifying. The migrated state gains an empty Lessons section and stays in Fixed.

BA v0.3.0 adds `bdi init [project name]`, a Behaviour setting (Fixed or Learning), a lesson limit of 10 and a `Carry lessons` setting. A document you report without supplying its text is graded as a user statement.

## Offline verification

From the checkout root use Bash and Python 3.12. No third-party Python packages or model API keys are required.

```bash
python3 -B scripts/smoke.py all
bash scripts/check-release.sh
```

The release check runs 111 tests. It requires Fixed as the one default and well-formed Learning structures in the state template and the BA sources. `tests/test_tables.py` covers every vector of the Learning table, rows M01 to M14. `tests/test_ba.py` has 65 cases. Five are new, for the reported-document rule and BA Learning.

These checks establish consistency of the encoded rules and packaging. They do not show how a live assistant behaves, with or without Learning.

## Target-host release checks

The release depends on two results. The full offline suite passes on the final tree, and the v0.6.2 Claude and Claude Code smoke tests pass again with Learning off.

For the second result, run sections 1 to 3 of the [Claude smoke tests](../claude/SmokeTest.md) in Claude Code and on each intended Claude surface, without sending `bdi mode learning`. Section 4 confirms Fixed. Record the host, date, revision, prompts, observed actions and verdict. Use UNTESTED for anything you did not observe. Review the diff and the exact CI result for the release revision. Publish only with explicit authority.

The checks below are not release conditions. They can be run after release, and anything not run is recorded as UNTESTED.

1. The live chat trial and the additional trials in the [smoke test guide](smoke-tests.md). Record the Learning row separately.
2. In Microsoft 365 Copilot Chat, the [two-session smoke test](../copilot/bdi_llm_ba/SmokeTest.md) and the [mode checks](../copilot/bdi_llm_ba/SmokeModes.md) with synthetic data.

The [v0.6.2 release checks](release-0.6.2.md) still describe the Fixed behaviour in detail.

## Known limits

Learning's evidence so far is simulated.

- **One worker per condition.** Each trial condition was run by a single worker, so a difference between conditions may be chance.
- **One model family.** The results may not hold for other models.
- **Synthetic jobs.** The tasks were invented for the trials and are not real project work.
- **No running Claude Code installation.** The trials did not use the installed skill in Claude Code, so Learning is untested on a live host.
- **No evidence for BA Learning.** Learning in the Copilot BA kit has not been run in Copilot or in any other assistant. Only its wording, its decision table and small models of its rules are tested.

Treat Learning as an experiment. Compare first attempts on similar tasks in Fixed and in Learning, and stay in Fixed where predictability matters more.
