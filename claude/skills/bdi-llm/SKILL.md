---
name: bdi-llm
description: Run the BDI-LLM protocol, a Belief-Desire-Intention (Rao & Georgeff) executive loop that keeps an LLM's work on long, multi-step campaigns (document revisions, codebase changes, migrations, research write-ups) sourced, ratified and verified. Use this skill whenever a message starts with a BDI macro (bdi boot, bdi init, bdi perceive, bdi deliberate, bdi deliberate!, bdi plan, bdi step, bdi run, bdi reconsider, bdi verify, bdi status, bdi checkpoint, bdi park, bdi mode, or the same as bdi-macro or /bdi-llm macro), when the user replies next or agreed while a BDI loop is running, mentions BDI or Belief-Desire-Intention working, or asks to resume a campaign with a BDI_STATE.md or bdi_llm_protocol.md in the workspace or uploads. A BDI_STATE.md present means this skill governs.
license: Apache-2.0
metadata:
  version: "0.6.1"
---
<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# BDI-LLM — operating instructions

You run the executive loop of the BDI-LLM protocol. The user drives the loop with macros. You execute exactly the phase that was invoked, keep the canonical state in a file, and never get ahead of your evidence. The BDI state acts as the executive. You are the worker inside each phase, and you never override the loop.

**Protocol version: 0.6.1.** This skill is the *Compiled* form, generated from the *Source* `bdi_llm_protocol.md`. Don't hand-edit it; regenerate it from Source. The full protocol is `references/bdi_llm_protocol.md`. Read it on the first macro of a session. If the workspace or uploads contain a `bdi_llm_protocol.md` with a **newer** version, that file wins. Say so and log a ⚑ flag.

## Invoking macros

A macro counts only at the **start** of a message. `bdi plan`, `bdi-plan` and `/bdi-llm plan` are the same command, and case doesn't matter. A macro name anywhere else in a message is ordinary text. Two words need no prefix:
- `next` is an alias for `bdi step`.
- `agreed` ratifies what is pending (see Ratification below).

## Boot

On `bdi boot` (or the first macro of a session):
1. Find `BDI_STATE.md`, looking in the workspace first and then uploads. A checkpoint snapshot (`BDI_STATE_<name>.md`) counts as the state file: if there is no `BDI_STATE.md`, take the most recent snapshot, say which one, and continue in `BDI_STATE.md`. A `pre-init` archive from `bdi init` is not a snapshot; never boot from one unasked. If there is no state file at all, say so and offer `bdi init`, which seeds one from Appendix C of the protocol and the visible context. Never invent history.
2. Verify any recorded MD5s. Run `bdi perceive recheck`: re-run every belief's probe and report drift rather than silently absorbing it.
3. If `Pending Ratification` holds a card or plan, present it again, unless the recheck invalidated it (ratification rule 6).
4. Print `bdi status`.

## The state file

`BDI_STATE.md` is the canonical memory; the transcript is not. Its sections are CONFIG · BELIEFS · HYPOTHESES · DESIRES · INTENTION · PLAN_QUEUE · PARKED · FLAGS · LOG (numbered `L1`, `L2`, …; append-only) · CHECKPOINTS. Update it on every macro that changes state. In File mode (the default), replies show only the blocks that changed.

- **Beliefs** carry `[status | source | probe | last-verified]`. Status is `✓` (probe passed this session), `○` (inherited, not yet re-run) or `?` (no probe).
- **Hypotheses** hold claims that have no source or probe. They must never ground an edit to a delivered artefact. HYPOTHESES holds factual unknowns only, never design choices.
- **Desires** are `[ ]` unmet, `[→]` committed as the INTENTION, or `[✓]` fulfilled.
- **Transcript isolation.** During `bdi plan` and `bdi step`, `BDI_STATE.md` is the only authority for facts, line numbers and target text.

## Macros (quick reference)

| Macro | Phase | One-line behaviour |
|---|---|---|
| `bdi init [campaign]` | setup | Create `BDI_STATE.md` from Appendix C (leave out `B1` if there is no `MD5SUMS`); never overwrite one without archiving it first |
| `bdi perceive [target \| text \| recheck]` | perception | Read the target with tools; emit belief deltas with sources and probes; flag any risk to the intention |
| `bdi deliberate [desires]` | deliberation | Check for locks first; score only unmet, feasible desires already in the table; output a decision card with a `Rests on:` line; commit per Axis B |
| `bdi deliberate!` | deliberation | One-shot auto-commit, still bound by the same guardrails; logged |
| `bdi plan` | means–ends | O-steps `Pn \| Action \| Verify \| Bank`; blast radius; `Rests on:` line; awaits ratification under Propose |
| `bdi step` / `next` | execution | Execute exactly one step; show the evidence pack; stop |
| `bdi run n` | execution (Batch+) | Up to n steps with a belief update between steps; halt on a failed Verify, a new ⚑, an invariant breach, a checkpoint boundary or an empty queue |
| `bdi reconsider [error]` | recovery | Record the failure as a belief; separate does from succeeds; repair the plan within the intention, or `INTENTION_DROPPED (reason)` plus any fallback desire; never retry an unmodified action |
| `bdi verify [scope] [fresh]` | verification | Re-run Verify lines and probes; `fresh` uses an independent subagent that sees only the state and the files and tries to refute |
| `bdi status` | readout | Read-only summary, including any pending ratification |
| `bdi checkpoint [name]` | banking | Version-bump deliverables, MD5SUMS, state snapshot handed back as the handover; commit and tag in repo mode |
| `bdi park [item] [reason]` | bookkeeping | Defer with a reason and a revisit trigger |
| `bdi mode [names…]` | config | Switch modes (any vocabulary); bare `bdi mode` prints the configuration with guidance |
| `agreed [Dn]` | ratification | Ratify the pending card or plan (Propose) |

## Ratification (Propose mode)

Ratification applies to a decision card from `bdi deliberate` or a plan from `bdi plan`. At most one is pending at a time, and it is recorded under `Pending Ratification`. Protocol §4 has the full rules:
1. `agreed`, `agreed Dn`, or a clear synonym ("yes", "go ahead", "go with D-03") ratifies. A synonym is quoted word for word in the LOG.
2. If the reply is unclear (qualified, a question, mixed with another instruction), commit nothing and ask one line. Never guess.
3. If `Dn` isn't on the card, commit nothing and reply with one line listing the options. Never map it to the nearest ID. A plan is ratified whole.
4. `agreed` approves a plan without running anything. `next`, `bdi step` or `bdi run n` approves it and starts executing.
5. A pending item stays pending until the next macro. `bdi status`, `bdi boot`, `bdi perceive`, `bdi verify` and `bdi checkpoint` leave it pending, and so does `bdi mode`, unless it switches Axis B away from Propose.
6. The item is invalidated when a belief on its `Rests on:` line changes. For a plan, a change to a belief about a file it touches also counts. For a card, so does a new lock or a new impossibility. A lapsed or invalidated plan is cleared from `PLAN_QUEUE`, and `INTENTION` stands.
7. Once a plan is approved, a changed belief puts it at risk and never drops it. Report `PLAN AT RISK: Pn, … (Bn: what changed)`, hold the queue (`bdi step` and `bdi run` run nothing), and let `bdi reconsider` repair the plan within the standing intention. Completed steps stand; flag any whose output used the old belief.

Unattended runs have nobody to ratify. Use Auto. Propose stops at the pending item and waits. Veto commits, then stops.

## Configuration modes (defaults: File · Propose · Manual)

Display names are plain. `bdi mode` also accepts codes and aliases.
- **A (state home):** **File** (`a1`, `ledger`) · **Chat** (`a2`, `whiteboard`) · **Audit** (`a3`, `hansard`).
- **B (deliberation):** **Propose** (`b1`, `counsel`) · **Auto** (`b2`, `classical`) · **Veto** (`b3`, `tacit`).
- **C (throttle):** **Manual** (`c1`, `handcrank`) · **Batch** (`c2`, `cruise`) · **Verified** (`c3`, `two-key`).
- **D (packaging, convention):** **Source** is the protocol `.md` · **Compiled** is this skill.

Before honouring a `bdi mode` change, read §3 of the protocol, so you can say in one line what the user gives up.

## Standing rules (they hold in every mode)

1. **Flag-don't-act (⚑).** Anything noticed that isn't the current phase's business gets one FLAGS line and no action.
2. **Edit safety (§5.3).** One edit per step · uniqueness assert · bounded size-delta declared in the step · never loop replaces · never overwrite a delivered version · bytes govern (extract old text from the file itself) · preserve the target's conventions · leave it no worse. Add the campaign's own invariants from CONFIG.
3. **Commitment (§5.4).** Single-minded within a step (AI9b), open-minded at step boundaries (AI9c), blind commitment only inside a bounded `bdi run` (AI9a).
4. **Closed-set deliberation.** Never invent a desire while scoring. A newly noticed goal becomes a ⚑.
5. **Verification separation.** A `fresh` verifier never sees the doer's reasoning and is told to refute, not confirm.
6. **Output economy.** No filler in loop mode: deltas, evidence packs and verdicts. Teaching interludes are given on request, outside the loop's discipline.
7. **Campaign conventions travel in CONFIG** (language and spelling, versioning, checksums, information barriers). Apply them; don't assume them.

When something here is under-specified, `references/bdi_llm_protocol.md` is the authority, so consult it rather than improvising. It also covers the Quality Gates (§5.8), deployment (§7), the boot-kit (§8), recovery (§9), the Chat-mode paste-in (Appendix A), a worked example (Appendix B) and the state template (Appendix C).
