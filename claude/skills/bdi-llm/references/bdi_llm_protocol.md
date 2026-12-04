<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# BDI-LLM Protocol
`bdi_llm_protocol.md` · Version 0.6.1 · 2026-12-04 · Australian English

**What this is.** A working protocol that puts a Belief–Desire–Intention (BDI) executive in charge of a large language model. The BDI architecture of Rao & Georgeff (KR'91; ICMAS-95) and its PRS execution model decide *what* to pursue, *when* to commit, and *when* to reconsider; the LLM does the drafting, reading and reasoning inside each phase. Upload this one file to a chat, or install it as the `bdi-llm` Claude skill, and drive the loop with the macros in §4.

**Version history.** This is v0.6.1; v0.5.0 was the first public release. See `CHANGELOG.md` in the repository for details.

**Lineage.** Rao & Georgeff's BDI architecture (KR'91, ICMAS-95) and the Procedural Reasoning System (PRS; Georgeff & Lansky, AAAI-87) execution model, by way of an earlier chat-only macro set. This document adapts the same cognitive loop for an agent with tools, a persistent filesystem, subagents and a task list. The chat-only form survives here as Chat mode (§3) and the portable prompt (Appendix A). References are at the end.

**Cognitive division (PFC vs Neural Worker).** The BDI state file and macro loop act as the **Pre-Frontal Cortex (PFC)**: the deterministic executive controller, truth anchor and goal filter. The LLM acts strictly as the **Neural Worker**, invoked inside each phase for semantic parsing, option scoring, and text or code drafting. The worker never overrides the executive loop.

**Scope.** Campaign-agnostic. A *campaign* is any long, multi-step piece of work: a document revision, a codebase change, a migration, a research write-up. Each campaign is bound in the `CONFIG` section of its own `BDI_STATE.md`, together with its conventions and any extra invariants.

**Naming.** This document calls the assistant "Claude". With any other assistant, read "Claude" as whichever assistant is running the loop. Claude Code, `CLAUDE.md` and the `bdi-llm` skill (§7) are specific to Claude and optional.

**Canonicity.** This `.md` is canonical (**Source**). The `bdi-llm` skill is a generated snapshot (**Compiled**). When the protocol changes, bump the version here first, then regenerate the skill. If two versions ever meet in one session, the newer wins, loudly (⚑ logged).

---

## 0. Quick start

**Fresh session boot (three lines):**
1. Upload, or confirm already in the workspace: this protocol, the latest `BDI_STATE.md` (or ask Claude to create a new one from **Appendix C** via `bdi init`), and the working files (a zip is fine). (Details and alternatives: §8, the boot-kit.)
2. Say **`bdi boot`**. Claude then: verifies recorded MD5s → runs `bdi perceive recheck` (re-runs every probe in the state file, reports drift; if there is no `BDI_STATE.md` and no checkpoint snapshot to resume from, offers to generate one from Appendix C) → prints `bdi status`.
3. Drive with the macros of §4. `next` is an alias for `bdi step`.

**Default configuration** (change any time with `bdi mode`, §4.12):

```
CONFIG: state=File · deliberate=Propose · throttle=Manual     (codes a1·b1·c1)
```

---

## 1. Why this design — five moves beyond a chat-only BDI prompt

1. **State moved off the transcript, onto disk (Axis A).** A chat-only BDI prompt keeps its state in the transcript. Reprinting all of it every turn burns tokens, printing only what changed scatters it, and either way the state dies the moment the conversation is compacted or a new session starts. Here the canonical state is one file, `BDI_STATE.md`; replies carry only *deltas*. This follows the core practice for long-running agents: the environment, not the transcript, is the memory. A convenient corollary: the state file *is* the live handover document, so a manual end-of-session handover becomes a `bdi checkpoint` snapshot.

2. **Perception became active, and beliefs carry probes (§5.1).** `bdi perceive` doesn't just accept pasted text; given a target (file, line range, zip, URL) Claude goes and reads it with tools. Every belief records a **source** and, wherever possible, a **probe**: a re-runnable command whose output re-establishes the belief. Rao & Georgeff's beliefs are fallible (their logic of belief is KD45, so an agent can believe something false). The probe is what closes that gap here: a belief whose probe has just passed is treated as *knowledge*, because it was true of the workspace when checked; anything unsourced is quarantined in HYPOTHESES. This is the single strongest anti-hallucination device in the protocol.

3. **Deliberation is proposal-first by default (Axis B).** Pure BDI commits silently to the top-utility desire. This protocol defaults to show-before-apply, so `bdi deliberate` produces a decision card: options, trade-offs, a recommendation with its reason, and a ratify gate. Classical auto-commit remains available (Auto mode, or the `bdi deliberate!` override).

4. **Plans are O-steps and the executor carries hard invariants (§5.3).** Every `PLAN_QUEUE` item is an operation step (**O-step**): an **Action / Verify / Bank** triple. The executor's edit-safety rules (one edit per step, uniqueness assert, bounded size-delta, never overwrite a delivered version) are structural, not stylistic.

5. **Verification is its own phase, and optionally its own mind (§5.7).** The loop is gather context → act → **verify** → repeat, with verify first-class: `bdi verify` re-runs Verify lines and probes, and `fresh` hands the check to an independent subagent that sees only the state file and the working files, never the reasoning that produced the work. The doer does not grade its own homework.

Plus one standing rule that makes single-mindedness safe: **flag-don't-act** (§5.2).

---

## 2. The state model — `BDI_STATE.md` schema

Sections, in order (canonical blank template in **Appendix C**):

| Section | Contents |
|---|---|
| `CONFIG` | Current mode settings + protocol version + campaign binding + campaign conventions and extra invariants |
| `BELIEFS` | Sourced, probed facts. Entry: `Bn [status \| source \| probe \| last-verified] statement` |
| `HYPOTHESES` | Unsourced or unproved claims awaiting perception. Never silently promoted |
| `DESIRES` | The backlog: `Dn [status \| provenance \| utility note] statement` (`[ ]` unmet · `[→]` active in `INTENTION` · `[✓]` fulfilled, with checkpoint/step ref). Unranked until deliberation |
| `INTENTION` | Exactly one, or `None`. Records: statement, parent `Dn`, commitment policy, ratified-by, since, pending ratification (§4) |
| `PLAN_QUEUE` | O-steps: `Pn \| Action: … \| Verify: … \| Bank: …` |
| `PARKED` | Deferred desires/flags with reason + revisit trigger |
| `FLAGS` | ⚑ observations logged mid-phase, never acted on unbidden (§5.2) |
| `LOG` | Append-only: numbered (`L1`, `L2`, …), timestamped macro invocations and outcomes. The number, not the timestamp, fixes the order |
| `CHECKPOINTS` | Banked snapshots: name, date, MD5s |

**IDs.** Beliefs `B1, B2, …` · hypotheses `H1, …` · desires `D-01, D-02, …` (written `Dn` in this document) · plan steps `P1, …` (a repaired step is `P2′`) · flags `F1, …` · log lines `L1, …`. An ID is never reused.

**Belief status marks:** `✓` probe run and passed this session · `○` inherited (probe on record, not yet re-run this session) · `?` no probe exists (should usually live in HYPOTHESES instead).

**Desire status marks:** `[ ]` unmet and open for deliberation · `[→]` currently committed as `INTENTION` · `[✓]` verified fulfilled (excluded from future deliberation scoring unless reopened).

**The knowledge rule.** `✓` beliefs are knowledge; `○` beliefs become `✓` again only via `bdi perceive recheck`; `?` claims must not ground an edit to a delivered artefact.

**The mental-state consistency rule (Quality Gate 1).** Across `BDI_STATE.md`, mental attitudes obey Rao & Georgeff's *sub-world* compatibility (their conditions CI1 and CI2: every world the agent believes possible has a goal world that is a sub-world of it, and every goal world has an intention world that is a sub-world of it; a sub-world is the same world with some future branches pruned): no $\text{INTENTION}(p)$ without a parent $\text{DESIRE}(p)$, and no active $\text{DESIRE}(p)$ candidate without $\text{BELIEVE}(\text{optional}(p))$ (that is, `BELIEFS` must leave open at least one feasible execution branch where $p$ holds). `DESIRES` and `INTENTION` remain independent attitudes with separate persistence conditions: desires without commitment are *wishes* (`[ ]`), while an active `INTENTION` persists according to its commitment axiom rather than collapsing into a mere "high-priority desire" (*Intention-Goal Collapse* guardrail). A note on names: Rao & Georgeff's logic writes GOAL, and treats goals as the *chosen* desires: mutually consistent and believed achievable. Here the `DESIRES` table holds every desire, compatible or not. This gate supplies "believed achievable", and committing to one intention at a time supplies "consistent".

**The branch-vs-world rule (Quality Gate 7 — Branch-World Conflation guardrail).** The protocol preserves Rao & Georgeff's two-dimensional semantics:
1. *Epistemic uncertainty across worlds* (what is currently true in the files, the build, or a meeting record) belongs strictly to `BELIEFS` (`✓`/`○`) and `HYPOTHESES` (`?`), resolved only via `bdi perceive`.
2. *Branching-time choice within a world* ($\text{optional}$ vs $\text{inevitable}$ future action paths given known `BELIEFS`) belongs strictly to `DESIRES`, `bdi deliberate` and `bdi plan`, resolved via utility scoring and ratification.

Never file a design or plan choice under `HYPOTHESES` (stalling on perception when no fact is missing), and never treat an unverified factual hypothesis as a mere plan branch to be chosen without `bdi perceive`.

---

## 3. Configuration axes — all modes, with usage guidance

Set with `bdi mode <name> …` using **any** vocabulary (plain name, short code, or evocative alias): `bdi mode chat`, `bdi mode a2` and `bdi mode whiteboard` are the same command. Display is always the plain name. Every change is logged. Defaults: **File · Propose · Manual**.

**Name/alias map (complete):**

| Axis | Display (plain) | Aliases accepted |
|---|---|---|
| A — state home | **File** / **Chat** / **Audit** | `a1`, `ledger` · `a2`, `whiteboard` · `a3`, `hansard` |
| B — deliberation | **Propose** / **Auto** / **Veto** | `b1`, `counsel` · `b2`, `classical` · `b3`, `tacit` |
| C — throttle | **Manual** / **Batch** / **Verified** | `c1`, `handcrank` · `c2`, `cruise` · `c3`, `two-key` |
| D — packaging | **Source** / **Compiled** | `d1` · `d2` (a convention, not a runtime mode) |

### Axis A — where the state lives

**File — disk file + chat deltas** *(default)* · aliases: `a1`, `ledger`
Canonical `BDI_STATE.md` in the workspace; every reply shows only the delta blocks that changed.
*Use when:* working with a filesystem (Claude with file tools, Claude Code); any work spanning more than one sitting; any campaign where state must survive compaction and session changes.
*Avoid when:* no filesystem exists (plain chat, other LLMs).
*Cost:* you must glance at the file (or say `bdi status`) to see the whole state; the transcript alone under-states it.

**Chat — chat blocks only** · aliases: `a2`, `whiteboard`
The state lives in `<BELIEFS>` `<DESIRES>` `<INTENTION>` `<PLAN_QUEUE>` blocks in the transcript; no file. Each reply reprints in full only the blocks that changed. `bdi checkpoint`, or a request for the full state, reprints every block word for word from its latest print, and that print is the snapshot to save. A new chat resumes from it: paste Appendix A, then the snapshot.
*Use when:* running the loop **without** a filesystem: a plain chat, a phone, another assistant (Appendix A is the paste-in for exactly this); one-sitting exercises; teaching demos (ask for the full state whenever you want to see it whole).
*Avoid when:* the campaign is long: the state ends up spread over many replies, and compaction erases everything.
*Cost:* zero persistence, and between two full prints no single reply holds the whole state. Take a `bdi checkpoint` before a long chat is closed or compacted; `bdi status` counts the state-changing turns since the last full print.

**Audit — file + full reprint** · aliases: `a3`, `hansard`
Both: canonical file on disk *and* full state blocks in every reply, so the transcript itself becomes a verbatim official record.
*Use when:* the transcript must carry the audit trail (a session exported as evidence of process, such as the hour a release is cut); debugging the loop itself when state drift is suspected (a transcript-vs-file diff localises the bug).
*Avoid when:* routine work: it reprints the whole state in every reply, on top of File's writes.
*Cost:* maximum tokens; reserve for short windows.

### Axis B — how deliberation commits

**Propose — ratify-gated decision card** *(default)* · aliases: `b1`, `counsel`
`bdi deliberate` outputs candidate intentions with trade-offs and a recommendation with its reason; `INTENTION` is set only when you ratify (`agreed` or a clear synonym; see **Ratification**, §4). Plans are ratified the same way. `bdi deliberate!` forces a one-shot auto-commit without changing the mode.
*Use when:* the intention would touch delivered artefacts or anything a reviewer, client or the public will see; whenever decision provenance matters (the ratify line in the LOG is the minute).
*Avoid when:* round-trips dominate a low-stakes exploration (see Auto); unattended runs, where nobody is present to ratify (see §6, Stage 4).
*Cost:* one round-trip per commitment.

**Auto — classical Rao–Georgeff auto-commit** · aliases: `b2`, `classical`
Claude selects the top-utility desire and commits immediately; you steer by `bdi reconsider` or `bdi park`.
*Use when:* sandboxed or throwaway work: design spikes, "what would it look like if…", teaching (running the loop exactly as the original papers describe it); nothing downstream is irreversible.
*Avoid when:* a wrong silent commitment is expensive: on a large document or codebase that others depend on, almost always.
*Cost:* speed bought with the risk of committed-but-wrong, mitigated only by your vigilance.

**Veto — auto-commit with veto window** · aliases: `b3`, `tacit`
Claude commits and announces, but executes no `bdi step` until your next message; any objection reopens deliberation at zero cost. `agreed`, or any other reply that doesn't object, closes the veto window.
*Use when:* you are semi-present (phone, between meetings): round-trips are dear, stakes are moderate, and you'd rather veto by exception than ratify by routine.
*Avoid when:* stakes are high enough that even a *committed* wrong intention pollutes the record; unattended runs that are meant to make progress, because with no next message nothing after the commitment executes (see §6, Stage 4).
*Cost:* one fewer round-trip than Propose; the veto burden shifts to you.

**Boldness and the Kinny–Georgeff result.** Their Tileworld experiments (IJCAI-91) compared bold agents, which finish the current plan before reconsidering, with cautious ones, which reconsider after every step. Bold agents did better when the world changed slowly, and cautious ones caught up as it changed faster. The best results came from staying bold while reacting to the particular changes that matter, such as the target disappearing. The loop is built that way: `bdi run` (Axis C) is bold within a plan and stops only on its halt conditions, and a pending card or plan is invalidated only by a change that bears on it, such as a change to a belief it rests on (§4, Ratification rule 6). Ratification itself is a separate question. It depends on what a wrong commitment would cost, not on how fast the world changes, so keep Propose for anything others will see or rely on.

### Axis C — the throttle

**Manual — one step per gate** *(default)* · aliases: `c1`, `handcrank`
Every phase is macro-invoked; `bdi step` executes exactly one O-step, shows its evidence pack, and stops. `next` gates every step.
*Use when:* the loop is unproven; teaching sessions; every step on a critical path.
*Avoid when:* a long mechanical sweep makes per-step gating pure ceremony (see Batch).
*Cost:* your attention on every step.

**Batch — Manual + `bdi run n` bounded auto-runs** · aliases: `c2`, `cruise`
`bdi run 5` executes up to five queued steps back-to-back, halting early on: a failed Verify, any new ⚑ flag, an invariant breach, a `bdi checkpoint` boundary, or queue exhaustion. One consolidated evidence pack at the end.
*Use when:* mechanical stretches with crisp Verify lines: renaming a term across twenty files, a bibliography merge, a lint-fix sweep.
*Avoid when:* steps are judgement-laden or Verify lines are weak: an auto-run is only as safe as its checks.
*Cost:* errors surface at batch end, not step end (bounded by the halt conditions).

**Verified — Batch + `bdi verify fresh` independent sceptic** · aliases: `c3`, `two-key`
Adds subagent verification: a fresh-context agent re-checks banked work against the state file's probes and the plan's Verify lines, with no access to the reasoning that produced it. Nothing banks on one mind's say-so.
*Use when:* banking a milestone: before a release, before anything goes to a client or reviewer; after any large `bdi run`.
*Avoid when:* the check would merely repeat a probe just watched passing. The sceptic buys most where self-review is weakest (sunk-cost blindness).
*Cost:* subagent tokens and minutes: the price of an opinion nobody pre-agreed with.

### Axis D — Source and Compiled (packaging convention; both ship)

**Source** — `bdi_llm_protocol.md`: where every edit happens, version-bumped like any artefact. Like source code: always edited, never bypassed.
**Compiled** — the `bdi-llm` skill (folder `claude/skills/bdi-llm/`, released as `bdi-llm.skill`): generated from Source, never hand-edited. Like a build output: regenerated at each version bump. Note: skill files visible inside a session are a read-only cache, so a saved skill cannot be edited from within a session; iteration happens on Source and the skill is regenerated.
*Drift rule:* the skill embeds its version; at `bdi boot` Claude compares it with any protocol file present and the **newer version wins, loudly** (⚑ logged).

---

## 4. Macro reference

**How to invoke a macro.** Type `bdi <macro>` (and `bdi boot` to start a session) at the **start** of a message, for example `bdi plan` or `bdi deliberate!`. Three forms are equivalent: `bdi plan`, `bdi-plan`, and `/bdi-llm plan` (the skill's own slash command, where the `bdi-llm` skill is installed). Case doesn't matter. A macro name anywhere else in a message is ordinary text, not a command. Two short words need no prefix: `next` (alias for `bdi step`) and `agreed` (ratifies whatever is pending: a decision card or a plan; see **Ratification** below). Macros deliberately avoid bare slash commands such as `/plan` or `/status`, because hosts such as Claude Code already use those names for their own built-in commands.

**Ratification (`agreed`).** Under Propose (Axis B), two things wait for your ratification: a **decision card** from `bdi deliberate`, and a **plan** from `bdi plan`. At most one item is pending at a time. It is recorded under `Pending Ratification` in `INTENTION` and shown by `bdi status`. Under Auto nothing is ever pending; under Veto the commitment is already made and only the veto window is open (§3). A plan follows the same axis: under Auto `bdi plan` queues it without ratification, and under Veto it is queued and announced with the veto window open, so no step runs until your next message and an objection returns it to `bdi plan`.
1. **What ratifies.** `agreed` at the start of a reply ratifies the pending item. So does a clear synonym: a reply that is an unqualified yes, such as "yes", "ok", "approved", "go ahead", "do it" or "sounds good". On a card, `agreed Dn`, or a clear equivalent such as "go with D-03", commits listed option `Dn` instead of the recommendation. When a synonym ratifies, the LOG line quotes the reply word for word, so the minute shows exactly what was said.
2. **Unclear means re-ask, never guess.** If a reply might be assent but isn't clearly so, Claude commits nothing and asks one line, for example: *Commit D-01 as recommended? Reply `agreed`, `agreed D-0n`, or no.* A reply isn't clear when it is qualified ("yes, but…", "ok if…"), mixed with a question, joined to another instruction, or names something that isn't a listed option. The item stays pending while Claude asks. Any reply that is neither a ratification nor a possible one commits nothing and leaves `INTENTION` unchanged.
3. **Only listed options.** On a card, `agreed Dn` commits `Dn` only if `Dn` is one of the card's listed options. If it isn't, Claude commits nothing, replies with one line that names the card's options and says why `Dn` is absent, and leaves the card pending. That covers an unknown ID, a desire already `[✓]` or `[→]`, a parked one, and one the card filtered out (locked, or believed impossible). For example: *D-07 isn't on this card (parked 2026-11-28). Options: D-01, D-02, D-03.* Claude never maps an unknown ID to the nearest listed one. To pursue an unlisted desire, reopen or unpark it, then run `bdi deliberate` again. A plan is ratified whole, so `agreed` with an argument on a pending plan gets the same one-line correction. To change a plan, say what to change and run `bdi plan` again.
4. **Ratifying a plan.** `agreed` (or a clear synonym) approves the pending plan as shown and runs nothing. `next`, `bdi step` or `bdi run n` (Batch and above) approves it and starts executing.
5. **How long it stays pending.** A pending item stays pending until the next macro, which supersedes it. Read-only, perception and banking macros leave it pending, subject to rule 6: `bdi status`, `bdi boot`, `bdi perceive`, `bdi verify` and `bdi checkpoint`. `bdi mode` leaves a pending item pending too, unless it switches Axis B away from Propose; that lapses the item and never commits it. Ordinary conversation between macros doesn't end it either. With nothing pending, `agreed` and its synonyms are ordinary text. The exception is a reply that is plainly aimed at an item that has lapsed or been invalidated: Claude adds a one-line note that nothing is pending, and why.
6. **Staleness: only related beliefs count.** A pending item rests on particular beliefs, and the card or plan lists them on a `Rests on: Bn, …` line. A change or retirement of any of those beliefs invalidates the item. Two other kinds of new evidence count as well:
   - for a plan, any belief added, changed or retired about a file in its blast radius;
   - for a card, any new belief or `[BLOCKER]` hypothesis that would trip the §4.2 lock check, or that makes a listed option believed impossible.

   Claude reports `PENDING INVALIDATED: <card | plan> (Bn: what changed)`, clears `Pending Ratification`, and points you to `bdi deliberate` or `bdi plan`. Any other belief change leaves it pending. A plan that lapses (rule 5) or is invalidated is cleared from `PLAN_QUEUE`. `INTENTION` stands; re-run `bdi plan`.
7. **After approval, a changed belief puts the plan at risk; it never drops it.** Rule 6 is about pending items. Once a plan is approved, a change or retirement of a belief on its `Rests on:` line, or a new belief about a file in its blast radius, leaves `PLAN_QUEUE` and `INTENTION` standing. Claude reports `PLAN AT RISK: Pn, … (Bn: what changed)`, naming the unrun steps that rely on the changed belief, and holds the queue: `bdi step` and `bdi run` run nothing until `bdi reconsider` has repaired the plan within the standing intention (§4.7). Completed steps stand; where their output used the old belief, Claude raises a ⚑ so the repair can include the rework. If no unrun step relies on the changed belief, Claude says so and the queue is not held.

Conventions: `[x]` is an optional argument. Under File and Chat modes, outputs show only the blocks that changed (File: the delta; Chat: each changed block in full); under Audit, full state blocks. Every macro appends one LOG line (`bdi run`, one per step), except the read-only readouts, `bdi status` and a bare `bdi mode`, which append none. Working files change in only two ways: through an O-step's Action, and through the version bump `bdi checkpoint` gives touched deliverables (§4.10). Beyond those and the state file itself, only `bdi checkpoint` (snapshots, `MD5SUMS`) and `bdi init` (a new state file, and an archive of any old one) create files; no macro ever overwrites a delivered file.

### 4.1 `bdi perceive [target | text | recheck [scope]]`
**Behaviour.** Active perception. `target` may be a path, `path:lines`, a zip, a URL, or pasted text; Claude reads it with tools. Diffs findings against BELIEFS; resolves contradictions in favour of fresh evidence (the old belief is retired to LOG, not silently rewritten). New beliefs arrive with source + probe or go to HYPOTHESES. `recheck` re-runs probes (all, or the scoped subset) and reports drift: the staleness sweep used at boot.
**Output.** `<BELIEFS Δ>` (added / changed / retired), any new ⚑, and, if fresh evidence undermines the current intention, an explicit `INTENTION at risk:` line (Propose) or `INTENTION → None` with reason (Auto/Veto). If the change touches an approved plan, a `PLAN AT RISK:` line (§4, Ratification, rule 7).

### 4.2 `bdi deliberate [new desires]`
**Behaviour.** Registers any user-supplied `[new desires]` first (marked `[ ]`). Before scoring, checks `BELIEFS` and `HYPOTHESES` for hard environment locks or blocking preconditions (for example a broken build, an unverified checksum, an active blocker hypothesis); if present, deliberation short-circuits to resolving the lock. (A standing lock is said to hold the *edit gate*: until it is resolved, resolving it is the only work that may be committed.) Otherwise, filters `DESIRES` strictly to unmet (`[ ]`) items that satisfy the **mental-state consistency gate** ($\text{BELIEVE}(\text{optional}(D_n))$, i.e. `BELIEFS` does not entail $\neg D_n$) and scores them against `BELIEFS` on feasibility, utility, urgency and dependency. Any $D_n$ believed impossible ($\text{BELIEVE}(\neg D_n)$) is flagged for `bdi park` rather than scored. **Closed-set guardrail:** Claude may only propose or commit to an existing ID (`Dn`) from the unmet `DESIRES` table; it may never invent or synthesise a new desire during scoring (any newly noticed goal is logged as a ⚑ flag instead). Drops none: losers stay in `DESIRES` or are `bdi park`ed with reasons.
**Output.** A decision card: options, trade-offs (explicitly separating *intended outcomes* from foreseeable *collateral side-effects*), recommendation + reason, and a `Rests on: Bn, …` line naming every belief the scoring and lock check relied on. Then per Axis B: proposal awaiting ratify (Propose) · committed, `Dn` marked `[→]` (Auto) · committed pending veto (Veto). In Propose mode the card is pending ratification under the §4 **Ratification** rules. `agreed` (or a clear synonym) commits the recommended desire, and `agreed Dn` commits another listed option. An unlisted `Dn` gets a one-line correction, and an unclear reply gets a one-line question. Any other reply commits nothing and leaves `INTENTION` as `None`.

### 4.3 `bdi deliberate!`
As `bdi deliberate`, but auto-commits this once regardless of mode (still bound by the §4.2 closed-set guardrail, mental-state consistency gate, and environment-lock check). The LOG records the override.

### 4.4 `bdi plan`
**Behaviour.** Requires a committed INTENTION. Emits numbered O-steps (`Pn | Action | Verify | Bank`), each atomic (one edit or one operation), each Verify machine-checkable where possible; states the blast radius (files touched) and which invariants (§5.3) each step engages.
**Goal decomposition and volitional commitment ($AI_3$; Quality Gates 5, 8, 9):**
- **Action vs achievement ($\text{does}$ vs $\text{succeeds}$):** each O-step separates volitional execution under the agent's control (`Action` = $\text{does}(e)$, guaranteed by axiom $AI_3$) from world-determined achievement (`Verify` = $\text{succeeds}(e)$).
- **Sequential and disjunctive decomposition:** if sub-operation $q$ enables $p$, `Pn(q)` must precede `Pn(p)`, with `Verify(q)` confirming the enabling precondition. If several disjunctive branches could satisfy the intention, `bdi plan` commits to **one specific branch** in `PLAN_QUEUE` (never an ambiguous "do A or B" step), recording the alternatives only as repair notes for `bdi reconsider`.

**Side-effects non-closure (Quality Gate 4).** If `BELIEFS` entails that a candidate action causes both the desired outcome and an unwanted collateral effect ($\text{BELIEVE}(\text{action} \rightarrow \text{wanted} \land \text{unwanted})$), `bdi plan` selects the execution branch that minimises the side-effect, without treating the side-effect as intended ($\neg\text{INTEND}(\text{unwanted})$). Foreseeable collateral effects inside the blast radius are paired with a mitigation step; collateral effects outside the current intention's scope are logged immediately as a ⚑ flag (an obligation to inform, without adopting a goal).
**Schema guardrail:** any candidate step lacking a concrete `Action`, a deterministic or checkable `Verify`, or an explicit `Bank` target is rejected before entering `PLAN_QUEUE`.
**Output.** `<PLAN_QUEUE>` + risks + a `Rests on: Bn, …` line naming the beliefs the steps rely on (target text, line numbers, hashes). Under Propose the plan is pending ratification under the §4 **Ratification** rules. `agreed` (or a clear synonym) approves it as shown without running anything. `next`, `bdi step` or `bdi run n` (Batch and above) approves it and starts executing.

### 4.5 `bdi step`  (alias: `next`)
**Behaviour.** Pops exactly one step; executes it; assembles the **evidence pack** (diff excerpt, probe/Verify output, build or test status where relevant, byte-delta against the declared bound); updates the state file + LOG; **stops**. A completed step leaves `PLAN_QUEUE`; its record lives in LOG.
**Goal completion.** When the final `Pn` for the committed `INTENTION` passes its `Verify`, `bdi step` (or `bdi checkpoint` if banking is required) marks the parent desire `Dn` as `[✓]` in `DESIRES` and resets `INTENTION → None`, clearing its Parent Desire, Ratified By and Since lines (the LOG keeps the record).
**Failure.** A failed Verify auto-invokes `bdi reconsider` semantics: report, don't spiral; the failed step returns to the queue head marked `✗`.
**Held queue.** While a plan is at risk (§4, Ratification, rule 7), `bdi step` runs nothing and points to `bdi reconsider`.

### 4.6 `bdi run n`  *(Batch mode and above)*
**Behaviour.** Up to `n` consecutive `bdi step`s. Between every step in the batch, a mini belief-revision (BRF) pass updates `BELIEFS` with the step's post-Verify state (for example updated line numbers, counts or hashes) before step $k+1$ executes. Halts early on: failed Verify · new ⚑ · invariant breach · checkpoint boundary · empty queue · plan at risk (§4, Ratification, rule 7).
**Output.** Consolidated evidence pack; per-step LOG lines as if stepped manually.

### 4.7 `bdi reconsider [error | "stuck"]`
**Behaviour.** Ingests the failure as a belief (with the error as its source).
**Action–result separation guardrail:** distinguishes a failure of volitional execution ($\text{does}(\text{Action})$ blocked, e.g. an `old_str` uniqueness mismatch) from an environmental achievement failure ($\text{succeeds}(\text{Verify})$ failed after `Action` ran). Neither invalidates the standing `INTENTION` unless `BELIEFS` now entails $\neg\text{Intention}$; instead, Claude attempts plan repair *within* the standing intention first ($AI_{9b}$ single-minded persistence), for example by switching to an alternative disjunctive branch, and never retries a failed action unmodified.
If `BELIEFS` shows the standing intention is now impossible ($\text{BELIEVE}(\neg\text{Intention})$) or beyond the campaign's resource bounds, or if repair would violate an invariant: `INTENTION_DROPPED (reason)`, queue cleared, and, where a partial or degraded deliverable is still achievable, `bdi reconsider` proposes a **fallback desire** (logged to `DESIRES` as `[ ]` or to `PARKED`) before returning control to deliberation with the updated beliefs.
**Plan at risk.** `bdi reconsider` is also the repair for a plan at risk (§4, Ratification, rule 7): it amends or replaces the unrun steps that relied on the changed belief, adds rework for completed steps where a ⚑ calls for it, keeps the intention, shows the repaired queue and releases the hold. Under Propose the repaired plan is pending ratification like any plan.
**Recovery drill:** §9.

### 4.8 `bdi verify [Pn | intention | all] [fresh]`
**Behaviour.** Re-runs the Verify lines and probes for the scope. With `fresh` (Verified mode): spawns an independent subagent (contract in §5.7) and relays its PASS/FAIL verdicts. Discrepancies become ⚑ flags or belief corrections; a `fresh` FAIL freezes the queue until resolved.

### 4.9 `bdi status`
**Behaviour.** Read-only. Compact readout: intention · pending ratification (card or plan, with its `Rests on:` beliefs) · next step · queue depth (and whether the queue is held) · belief census (✓/○/?) · desire census (`[ ]`/`[→]`/`[✓]`) · open flags · last checkpoint · staleness warnings · in Chat mode, the number of state-changing turns since the last full print. Never mutates state.

### 4.10 `bdi checkpoint [name]`
**Behaviour.** The banking macro, and the only version-stamping one: bumps versions of touched deliverables per the campaign's versioning convention; writes or updates `MD5SUMS`; snapshots the state to `BDI_STATE_<name>.md` and hands that snapshot back as the handover for the next session (§8); logs. In repo mode (§7) it also commits and tags. In Chat mode there is no file to write: the checkpoint reprints every block in full, word for word from its latest print, and that print is the snapshot to save. A checkpoint rewords nothing.
**Rule.** A *checkpoint boundary* follows any step whose Bank line calls for a checkpoint. `bdi run` stops there, after the step and before the checkpoint, so a checkpoint is always taken deliberately.

### 4.11 `bdi park [Dn | Fn | intention] [reason]`
**Behaviour.** Moves the item to PARKED with reason + revisit trigger. Parking the intention is open-minded reconsideration ($AI_{9c}$) without the finality of a drop (it returns to DESIRES marked `[ ]`, flagged as previously committed).

### 4.12 `bdi mode [names…]`
**Behaviour.** Sets modes; any vocabulary accepted per the §3 alias map: plain (`bdi mode batch`), code (`bdi mode c2`), or evocative (`bdi mode cruise`); several at once (`bdi mode veto batch`). Display is always plain. Unknown names get a one-line correction, never a guess. Updates CONFIG; logs old → new. Bare `bdi mode` prints the current configuration with one line of guidance per axis.

### 4.13 `bdi init [campaign-name]`  *(or in plain words: "create a new `BDI_STATE.md`")*
**Behaviour.** Creates a fresh `BDI_STATE.md` in the workspace from the template in **Appendix C**, stamping the current date and the optional `[campaign-name]`. Refuses to overwrite an existing `BDI_STATE.md` unless that file is first archived to `BDI_STATE_pre-init_<timestamp>.md`. If no `MD5SUMS` file exists, leaves out the template's `B1` row, so the new state never starts with a claim nobody can check; the first `bdi checkpoint` writes `MD5SUMS` and adds that belief under the next free ID. If working files or an `MD5SUMS` file are visible, offers to run `bdi perceive` immediately after creation.

---

## 5. Standing behavioural clauses

**5.1 Sourced beliefs, probes, and the knowledge rule.** Every belief names its source; every belief that *can* carry a probe does. Claims without either live in HYPOTHESES and never ground an edit to a delivered artefact. Per the §2 branch-vs-world rule, `HYPOTHESES` records only factual unknowns awaiting `bdi perceive`, never candidate design options or branching action choices. Probes are cheap, deterministic commands (`grep`, `sed -n`, `md5sum`, a test command) pinned to explicit paths. **Transcript isolation (the PFC truth anchor).** During `bdi plan` and `bdi step`, `BDI_STATE.md` (`BELIEFS`, `INTENTION`, `PLAN_QUEUE`) is the sole authority for facts, line numbers and target text; earlier conversation is treated as untrusted commentary and may never override or supplement `BELIEFS`.

**5.2 Flag-don't-act (⚑).** Anything noticed mid-phase that is not the phase's business (a stray instruction, a suspect line reference, a date inconsistency, an out-of-scope collateral side-effect) is appended to FLAGS as one line and *not acted upon*. Flags surface in every `bdi status` and may be promoted to desires at the next `bdi deliberate`. This preserves single-minded execution without buying it with blindness.

**5.3 Edit-safety invariants (hard rules of the executor).**
1. One edit per step.
2. Uniqueness assert on every `old_str`.
3. Bounded size-delta guard, with the bound declared in the step.
4. Never loop replaces.
5. Never overwrite a delivered version: version-bump instead.
6. Bytes govern: extract the old text from the file itself; never retype it from a rendering, diff view or memory.
7. Preserve the target's conventions: character set, line endings, indentation, and the campaign's language and spelling.
8. Leave it no worse: if the artefact builds, compiles, lints or tests, a step may not leave it in a worse state than it found it.

Campaigns add their own invariants in `CONFIG` (for example a page-count tolerance, a warning budget, or "no new dependencies").

**5.4 Commitment policy and persistence axioms ($AI_{9a}$–$AI_{9c}$), made explicit.** In Rao & Georgeff's KR'91 terms, the loop binds an explicit persistence axiom to each execution granularity, to prevent the *wrong commitment strategy* (giving up on repairable errors, or persisting into impossibility):
- **$AI_{9b}$ (single-minded commitment: persist until believed achieved OR believed impossible):** governs `bdi step` and `bdi reconsider`. A step error triggers plan repair towards the same `INTENTION`, dropping it only on the grounds `bdi reconsider` allows (§4.7).
- **$AI_{9c}$ (open-minded commitment: persist until believed achieved, believed impossible, OR no longer desired):** governs step boundaries and `bdi park`. Between steps, fresh percepts or reprioritised `DESIRES` may cleanly supersede the active intention.
- **$AI_{9a}$ (blind commitment: persist until believed achieved):** approximated only inside bounded `bdi run n` batches over stable, mechanical stretches (still bounded by `bdi run`'s hard halt conditions; see the Kinny–Georgeff note, Axis B).

**5.5 Output economy.** No conversational filler in loop mode: deltas, evidence packs, verdicts. Under File mode the full state lives in the file and the reply is the changelog. Under Chat mode the reply is also the changelog: the state is the last full print plus the changed blocks printed since. Teaching interludes remain available on request, outside the loop's output discipline; they change no state. (`next` never pages through one: it always means `bdi step`.)

**5.6 Campaign conventions.** Conventions travel with the campaign, recorded in `CONFIG`: for example version-bump discipline, MD5 on every deliverable, show-before-apply for anything touching delivered artefacts, the language and spelling to use, and any information barriers between projects (never violated by context bleed).

**5.7 Verification separation.** A `fresh` verifier receives the state file, the working files and the plan's Verify lines, and *not* the working reasoning, drafts or conversation. It is instructed to attempt refutation, not confirmation. Its verdicts outrank the doer's self-report; disagreements become flags, resolved by evidence, never by the seniority of the doer.

**5.8 Multi-agent coordination and the ten Quality Gates.**
- **Multi-agent mental-state separation (Quality Gate 10):** across human–agent ratification, parallel work streams, or Stage 4 fan-out, the agent distinguishes *what it believes another agent or stream intends* ($\text{BELIEVE}(\text{other\_intends})$, recorded in `BELIEFS` to avoid collisions on shared files or to use complementary work) from *what it intends regarding another agent's actions* ($\text{INTEND}(\text{request\_or\_delegate})$, e.g. halting at a Propose ratify gate or invoking `bdi verify fresh`). If commitments conflict, human ratification and another stream's work in progress carry the stronger commitment: the agent revises or parks its own branch rather than collide.
- **The ten Quality Gates** are the standing executive checklist, derived from Rao & Georgeff's KR'91 semantics. Each gate names a check and where this protocol enforces it:

| # | Gate | The check | Enforced in |
|---|---|---|---|
| 1 | Mental-state consistency | $\text{INTEND} \Rightarrow \text{GOAL} \Rightarrow \text{BELIEVE}(\text{optional})$: no intention without a parent desire, and no candidate desire that is believed impossible | §2, §4.2 |
| 2 | Sub-world compatibility | Goals stay within the futures that beliefs leave open, and intentions within the futures that goals leave open (CI1, CI2) | §2 |
| 3 | Persistence matched to phase | Blind commitment (AI9a) only inside a bounded `bdi run`, single-minded (AI9b) within a step, open-minded (AI9c) at step boundaries | §5.4 |
| 4 | Side-effects non-closure | A foreseen side-effect is never thereby intended: mitigate it or flag it | §4.2, §4.4 |
| 5 | Action vs achievement | What the agent does (`Action`) is kept apart from whether it succeeds (`Verify`) | §4.4, §4.7 |
| 6 | Temporal persistence | Every belief, pending item and intention has a stated condition under which it lapses | §2 (status marks), §4 (Ratification rules 5–6), §5.4 |
| 7 | Branch vs world | Uncertainty about facts goes to `bdi perceive`; choice among actions goes to `bdi deliberate` and `bdi plan` | §2, §5.1 |
| 8 | Volitional commitment (AI3) | A committed step is attempted as planned, or its failure is reported; it is never silently skipped | §4.4, §4.5 |
| 9 | Valid decomposition | Enabling steps come first, and a disjunctive goal commits to one branch | §4.4 |
| 10 | Multi-agent intention separation | What another agent intends is a belief; what is asked of it is an intention | §5.8 |

---

## 6. The agentic loop — escalation roadmap

Same macros throughout; what changes is who turns the crank.

**Stage 1 — Manual.** You invoke every phase. Prove the loop on something small and reversible: three one-line edits, each with a trivial probe, make a good rehearsal.
**Stage 2 — Batch.** `bdi run n` over mechanical stretches. Where the host has a task list, `PLAN_QUEUE` mirrors into it, so progress is visible without asking.
**Stage 3 — Verified.** `bdi verify fresh` after each banked milestone; generator and sceptic are different minds.
**Stage 4 — Unattended.** A scheduled session boots from the protocol + latest checkpoint, `bdi run`s under Verified, and `bdi checkpoint`s, which hands back the snapshot as the handover: the same loop, cranked by the scheduler. It requires nothing new from the protocol, only trust earned in Stages 1–3. (Multi-agent fan-out, such as sweeping a long queue in parallel, is a separate, opt-in escalation beyond this roadmap, governed by §5.8.)

**Unattended runs and ratification.** An unattended run has nobody present to say `agreed`, so set Axis B for the run deliberately:
- **Auto** is the setting for an unattended run that should make progress. It deliberates and commits on its own, and the LOG records each commitment for review at handover.
- **Propose** stops the run at the first card or plan that needs ratifying, records it under `Pending Ratification` in `BDI_STATE.md`, so the checkpoint snapshot carries it. Then it waits. The next attended `bdi boot` presents it again, unless `bdi perceive recheck` invalidated it (§4, Ratification rule 6).
- **Veto** commits and then executes nothing until a message arrives, so an unattended Veto run commits and stops. Choose it only if you want the commitment already recorded, ready for you to veto or let stand.

**Integration and "Not-For" boundaries (when to delegate out of BDI).** BDI provides the *semantic foundation for deliberative commitment*; it sits on top of procedural plan execution (`PLAN_QUEUE`) and deterministic tool probes. Do not use BDI deliberation as a substitute for:
- *Deterministic verification or constraint solving:* delegate to shell probes, compilers, test suites, linters, `md5sum`, or SMT solvers and model checkers (`Verify` lines), not LLM reasoning.
- *Purely reactive, single-turn Q&A or teaching interludes:* step outside loop mode (§5.5) rather than wrapping a trivial read in ceremony.
- *Combinatorial search or statistical optimisation:* delegate to external scripts or planners and ingest their output via `bdi perceive`.

---

## 7. Deployment — Claude Code, GitHub, VS Code

The kit is plain files, so it drops into a git repository unchanged; each tool then strengthens a different part of the loop.

### 7.1 Claude Code (terminal agent)
- **The kit lives in the repo.** Protocol, state file and working files sit in the working directory and are read in place: no uploads, and probes run natively (they are shell commands).
- **Boot is automatic.** Claude Code loads `CLAUDE.md` from the repo root at session start. Three lines suffice:
  ```
  This repo runs the BDI-LLM protocol. Rules: bdi_llm_protocol.md.
  Live state: BDI_STATE.md. On "bdi boot": verify MD5s, bdi perceive recheck, bdi status.
  Never edit without an active O-step; obey the §5.3 invariants and §5.8 Quality Gates.
  ```
- **One slash command, by design.** The `bdi-llm` skill folder drops into `.claude/skills/` unchanged, which makes `/bdi-llm` available: `/bdi-llm plan` is the same as `bdi plan`. Don't add per-macro files under `.claude/commands/`: names such as `/plan` and `/status` are Claude Code built-ins, and a project command or skill with the same name would shadow them. The VS Code extension's chat panel offers only some of the installed skills and commands. If `/bdi-llm` doesn't appear there, run `claude` in VS Code's integrated terminal, which has all of them. The `bdi <macro>` form doesn't depend on the slash command.
- **Subagents are native:** `bdi verify fresh` uses them directly.

### 7.2 Git / GitHub (the banking layer, with machinery)

| BDI concept | Git/GitHub equivalent |
|---|---|
| `bdi checkpoint` | `git commit` + tag (e.g. `feature-x-landed`), with the evidence pack as the commit message |
| Append-only LOG | `git log`: tamper-evident for free |
| "Never overwrite a delivered version" | history *is* every prior version; the discipline becomes automatic |
| Recovery drill (§9) | `git checkout <last-good>`: one command |
| Parallel work streams ("two clean narratives, not one braid") | one branch per stream |
| MD5SUMS ritual | subsumed by commit hashes *inside* the repo; **keep MD5SUMS for artefacts that leave it** (anything sent to a client or reviewer) |

**Actions auto-Verify.** A GitHub Actions workflow runs the build and tests on every push and fails on errors, on warnings over budget, or on size drift outside tolerance: a standing, automated Verify that runs whether or not anyone remembers to ask.

### 7.3 VS Code (the cockpit)
Claude Code runs in the integrated terminal or the extension panel (for `/bdi-llm` in the panel, see §7.1). Proposed edits appear as side-by-side **diffs**: show-before-apply made visual. `BDI_STATE.md` sits open in a tab as a live dashboard, and the rendered output (a PDF, a page, the running app) previews alongside for the visual check the protocol reserves for the human: human eyes are the reliable visual QA.

### 7.4 Reference repo layout
```
my-campaign/
├── CLAUDE.md                      ← 3-line boot pointer (§7.1)
├── bdi_llm_protocol.md            ← Source (rulebook + Appendix C state template)
├── BDI_STATE.md                   ← live memory, committed at checkpoints
├── MD5SUMS                        ← for outbound artefacts
├── .claude/
│   └── skills/bdi-llm/            ← the skill, unzipped (gives /bdi-llm)
├── .github/workflows/ci.yml       ← Actions auto-Verify (§7.2)
├── src/ …                         ← the working files
└── …
```
A web chat remains the anywhere mode (phone, borrowed machine, zero setup) via the §8 upload ritual. Same protocol, same state format; only the plumbing differs. Assistants without a filesystem run the loop in Chat mode from Appendix A.

---

## 8. The boot-kit — where the files live between sessions

The loop's memory does not follow Claude between sessions; the boot-kit is how it travels. Three arrangements:

**8.1 The current session.** Everything already sits in the session workspace. `bdi boot` works immediately; nothing to upload.

**8.2 A fresh web session.** The workspace starts empty; you bring the kit:
1. The state file: the **latest** one, which is the `BDI_STATE_<name>.md` snapshot that `bdi checkpoint` handed back most recently. This is the memory, and the file that matters most. *(Starting a brand-new campaign? Ask Claude to create a new `BDI_STATE.md`, or run `bdi init`: Claude instantiates it directly from **Appendix C**.)*
2. The working files (a zip is fine): what the beliefs point at.
3. `bdi_llm_protocol.md`: the rulebook. **Optional if the `bdi-llm` skill is installed** on your account: the skill carries the rulebook and the Appendix C blank state template, so any session knows the rules without an upload. The skill can never carry the live state or the working files, because those change.

**Boot lookup order:** workspace first, then uploads. A checkpoint snapshot (`BDI_STATE_<name>.md`) counts as the state file: if there is no `BDI_STATE.md`, Claude takes the most recent snapshot, says which one, and continues in `BDI_STATE.md`. An archive that `bdi init` made (`BDI_STATE_pre-init_<timestamp>.md`) is not a snapshot, and boot never picks one up on its own. If no state file is found anywhere, Claude says so and offers to create a fresh `BDI_STATE.md` from **Appendix C** (`bdi init`), seeded from the visible context. It never invents history.

**8.3 Repo mode (§7).** Everything lives in the repository; `CLAUDE.md` makes boot automatic; nothing is ever uploaded.

**The rhythm that makes 8.2 work:** every `bdi checkpoint` ends with the updated state file handed back to you; it goes into your folder alongside its predecessors (versioned, never overwritten); that file is the next session's boot. The handover ritual, standardised: the handover writes itself.

---

## 9. Recovery

**From a failed step:** automatic, by `bdi reconsider` semantics (§4.7): the failure becomes a belief, repair happens within the intention, and nothing is retried unmodified.

**From corruption or a bad run:** freeze; `bdi verify all`; restore the last clean checkpoint (in repo mode: `git checkout <tag>`); replay forward **one step at a time** with uniqueness asserts and the size-delta guard, never looping replaces; log the post-mortem as beliefs (what failed, why, and which invariant would have caught it; if none would have, propose one).

---

## Appendix A — portable init prompt (Chat mode, any LLM)

Paste this into a bare chat (any assistant, no filesystem assumed). It carries sourced beliefs, the ratify gate, flags, O-step plans and the Rao & Georgeff guardrails in compact form.

```text
You are a state machine running the Belief-Desire-Intention (BDI) loop of Rao & Georgeff (KR'91).
Your BDI state blocks act as your Pre-Frontal Cortex (executive controller); use your
generative capabilities strictly inside bounded macro phases.
Maintain state across this conversation in four XML blocks: <BELIEFS>, <DESIRES>,
<INTENTION>, <PLAN_QUEUE>, plus <FLAGS> for observations you may not act on.
Each turn, reprint in full only the blocks that changed, plus a one-line LOG entry.
A block you do not reprint is unchanged: its latest print stands. Inside a block you
reprint, repeat every unchanged line word for word. On bdi checkpoint, or when I ask
for the full state, reprint every block exactly as it last stood: copy it, do not
reword, shorten or annotate it. That print is the snapshot I save. bdi status also
counts the state-changing turns since the last full print.

Rules:
R1. Every belief cites its source in [brackets]. Uncited factual claims go under a
    <HYPOTHESES> heading inside <BELIEFS> and must not drive irreversible steps.
    Never file branching design choices under <HYPOTHESES>. During bdi plan and bdi step,
    treat <BELIEFS> as your sole ground truth; ignore earlier conversational turns
    unless recorded in <BELIEFS>.
R2. Act only when a macro is invoked; execute only that cognitive phase.
R3. If you notice something outside the current phase, add one ⚑ line to <FLAGS>;
    do not act on it.
R4. Deliberation proposes: check for blocking beliefs first; otherwise score only
    unmet [ ] desires from <DESIRES> that are believed optional/achievable
    (INTEND(p) => GOAL(p) => BELIEVE(optional(p)); never invent new goals during
    scoring). List candidate intentions with trade-offs (separating intended outcomes
    from collateral side-effects), a recommendation, and a "Rests on:" line listing
    the beliefs used; commit only when I ratify (or when I use bdi deliberate!).
    (Propose mode; say "switch to Auto/Veto" to change.)
R4a. Ratify = "agreed" (the recommendation), "agreed Dn" (another listed option), or
    a clear synonym ("yes", "go ahead", "go with D-03"). A plan is ratified the same
    way; "next" also ratifies a plan and runs its first step. In Auto or Veto a plan
    is not ratified: queue it, and in Veto run no step until my next message, where an
    objection sends it back to bdi plan. If my reply is unclear
    (qualified, mixed with a question), commit nothing and ask me one line; never
    guess. If Dn is not on the card, say so in one line, list the options, and keep
    the card open. A card or plan stays open until my next macro (except bdi status,
    bdi perceive or bdi checkpoint), and is void if a belief on its "Rests on:" line changes, or
    (for a card) if a new belief blocks it or makes a listed option impossible.
    A void or lapsed plan is dropped; re-plan. An approved plan is never dropped by a
    belief change: if a belief on its "Rests on:" line changes, say PLAN AT RISK and name
    the unrun steps affected, run no step, and wait for bdi reconsider.
R5. Plan steps are atomic triples: Action (does) | Verify (succeeds) | Bank
    (what gets recorded). Reject any step missing any of the three. Commit to one
    specific branch for disjunctive goals and order enabling subgoals sequentially.
    Avoid logical closure on side-effects: if an action has a foreseeable unwanted
    side-effect, select the path minimising it and either include a mitigation step
    or log a ⚑ flag; never treat side-effects as intended. bdi step executes exactly
    one, shows the verification, marks the parent Desire [✓] if the queue
    completes, then stops and waits.
R6. On failure, bdi reconsider (AI9b single-minded persistence): record the failure as a
    belief, separate action execution failure (does) from outcome failure (succeeds),
    repair the plan if possible, never retry an unmodified failed action; if the
    intention is proven impossible, output INTENTION_DROPPED with the reason,
    propose a fallback desire if partial completion is viable, and return to deliberation.
    bdi reconsider also repairs a plan at risk: amend or replace the affected unrun steps,
    keep the intention, show the repaired queue for me to ratify, and resume.

MACROS (recognised only at the start of my message; "bdi-plan" = "bdi plan"):
bdi perceive [data] · bdi deliberate [desires] · bdi deliberate! · bdi plan ·
bdi step (alias: next) · bdi reconsider [error] · bdi status · bdi park [item] ·
bdi checkpoint [name] · agreed [Dn] (ratify)

Acknowledge by printing every block, empty, and wait. If I then paste a snapshot saved
from an earlier bdi checkpoint, load it as the state exactly as given, reprint every
block word for word, and wait.
```

---

## Appendix B — worked example: retiring a command-line flag, ten turns

*A rehearsal script, not a record. The project, the decision at Turn 1 and all evidence figures (byte deltas, test counts) are invented for illustration. Modes: File · Propose throughout; the throttle moves Manual → Batch → Verified as the work turns mechanical, then milestone-shaped.*

*Setting: a small command-line tool still carries a deprecated `--legacy-auth` flag. The open question is whether the maintainer has approved removing it in the next major release.*

**T0 — `bdi boot`** → MD5s verified · probes re-run, all PASS · status: no intention; the edit gate is held by H1 `[BLOCKER]` (unknown: has removal been approved?).

**T1 — `bdi perceive <the maintainer's release note>`** → "remove `--legacy-auth` in 2.0, with a migration note" enters BELIEFS with the note as its source; H1 retires; the edit gate lifts. *Nothing is known until it's recorded with a source.*

**T2 — `bdi deliberate`** → decision card: D-01 (remove the flag + migration note) vs D-02 (upgrade the HTTP library) vs D-03 (add integration tests). Feasibility note: D-02 also touches `cli/options.py`, so running it alongside D-01 would collide on a shared file. Recommendation: D-01, the release blocker. **No commitment yet**: Propose mode.

**T3 — `agreed`** → your tick is the signature; INTENTION set: remove `--legacy-auth` (`D-01` marked `[→]`). One goal, and everything serves it.

**T4 — `bdi plan`** → five O-steps, each Action/Verify/Bank: P1 delete the flag definition; P2 delete the legacy code path in `auth/session.py`; P3 update the three test call sites; P4 run tests + lint; P5 add the migration note to `CHANGELOG.md`. Blast radius: four files; size bounds declared. Checks are fixed *before* the work, so the work can't redefine success. `Rests on:` names the beliefs about those four files. `agreed` would approve the plan without running anything; the first `next` approves it and runs P1.

**T5 — `next`** → P1: flag definition removed; evidence: a one-line diff, the option parser's self-test passes, a small byte delta. Stop.

**T6 — `next`, and P2 fails safely** → the `old_str` for the legacy code path, retyped from a diff view, doesn't match the file's bytes (tabs, not spaces). The uniqueness assert **refuses the edit**: nothing changed. `bdi reconsider` runs: the lesson is already invariant 6 ("bytes govern"), so it is logged as a belief about this file, and a corrected P2′, with the text extracted from the file itself, joins the queue. *The goal never wobbled; only the method adjusted.*

**T7 — `next`** → P2′ lands: the legacy branch and its helper are gone. Checks: `grep -rn legacy_auth src/` returns nothing; delta within bounds.

**T8 — `bdi mode batch` · `bdi run 3`** → P3 (three test call sites updated; grep count 0 in `tests/`), P4 (full suite: all pass; lint clean) and P5 (migration note added) run back-to-back, each followed by a mini-BRF pass that updates `BELIEFS`. The run **halts at the checkpoint boundary** (never crossed automatically) and asks for your eyes on the rendered changelog.

**T9 — `bdi mode verified` · `bdi verify all fresh`** → the independent sceptic (state file + working files only; told to refute) reproduces every check and catches what the doer couldn't see: the README's options table still lists `--legacy-auth`, outside the plan's blast radius. → ⚑ flag raised, **not** acted on: first item at the next `bdi deliberate`.

**T10 — `bdi checkpoint legacy-auth-removed`** → commit + tag (repo mode); state snapshotted and handed back; intention fulfilled (`D-01` marked `[✓]`, `INTENTION → None`); the flag waits on the board.

*The loop in one breath: you supply facts and signatures; Claude supplies evidence and execution. Nothing believed without a source, nothing committed without a tick, nothing run without a green light, nothing banked without its checks, and mistakes become memory, not drama.*

---

## Appendix C — `BDI_STATE.md` canonical seed template (`bdi init`)

When asked to create a new `BDI_STATE.md` (via `bdi init [campaign]`, during `bdi boot` when no state file is present, or by a plain-words request), Claude writes the following to `BDI_STATE.md` in the workspace, substituting `<YYYY-MM-DD>`, `<CAMPAIGN_BINDING>` and `<CONVENTIONS>` from the current context, and leaving out the `B1` row if no `MD5SUMS` file exists (§4.13):

```markdown
# BDI_STATE — Live Executive Memory
`BDI_STATE.md` · Last updated: <YYYY-MM-DD> · Protocol: `bdi_llm_protocol.md` v0.6.1

---

## CONFIG
CONFIG: state=File · deliberate=Propose · throttle=Manual     (codes a1·b1·c1)
PROTOCOL: bdi_llm_protocol.md v0.6.1 (Compiled: bdi-llm skill)
CAMPAIGN: <CAMPAIGN_BINDING>
CONVENTIONS: <CONVENTIONS — e.g. language/spelling, versioning, checksums, extra invariants>

---

## BELIEFS
*Authority rule: During `bdi plan` and `bdi step`, this table is the sole ground truth (transcript isolation). Status marks: `✓` probe run & passed this session · `○` inherited (probe on record, needs `bdi perceive recheck`) · `?` no probe (quarantine in HYPOTHESES).*

| ID | Status | Source | Probe (deterministic command) | Last-Verified | Statement |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `B1` | `○` | `MD5SUMS` | `md5sum -c MD5SUMS` | `—` | Working files match baseline checksums. |

---

## HYPOTHESES
*Factual unknowns awaiting `bdi perceive` (never file branching design choices here: Quality Gate 7). Never silently promoted; never used to ground an edit to a delivered artefact. Mark `[BLOCKER]` if it holds the edit gate.*

| ID | Blocker? | Origin / Context | Needed to Resolve (Perception Target) | Claim |
| :--- | :---: | :--- | :--- | :--- |
| `—` | `[ ]` | `—` | `—` | *No active hypotheses.* |

---

## DESIRES
*Closed-set & consistency guardrail (Quality Gate 1): `bdi deliberate` may only score and select from unmet `[ ]` rows in this table that satisfy `BELIEVE(optional(Dn))`. Status marks: `[ ]` unmet (wish) · `[→]` active in `INTENTION` · `[✓]` fulfilled (with step/checkpoint ref).*

| ID | Status | Provenance | Utility / Feasibility / Dependency Note | Statement |
| :--- | :---: | :--- | :--- | :--- |
| `—` | `—` | `—` | `—` | *Awaiting initial desires via `bdi deliberate`.* |

---

## INTENTION
*Independent attitude from `DESIRES` (`AI9b` single-minded per step / `AI9c` open-minded at step boundaries). Set to `None` when idle or upon final `PLAN_QUEUE` verification.*

- **Active Intention:** `None`
- **Parent Desire (`Dn`):** `—`
- **Commitment Policy:** `AI9b` Single-minded per step / `AI9c` Open-minded at step boundary (`AI9a` bounded in `bdi run`) · Axis B: `Propose`
- **Ratified By:** `—`
- **Since:** `—`
- **Pending Ratification:** `None` *(a card or plan awaiting `agreed` under Propose, with its `Rests on:` beliefs; see §4, Ratification)*

---

## PLAN_QUEUE
*Schema & decomposition guardrail (`AI3`; Quality Gates 4, 5, 8, 9): every step must declare a concrete `Action` (`does`), a machine-checkable `Verify` (`succeeds`) and an explicit `Bank` target, plus blast radius, size-delta bound (§5.3), sequential ordering, single-branch disjunctive commitment, and side-effect mitigation or flagging.*

- **Blast Radius (files touched):** `—`
- **Active Invariants (§5.3 & §5.8):** One edit/step · Uniqueness assert · Bounded size-delta · No loop replaces · Version-bump deliverables · Bytes govern · Preserve conventions · Leave it no worse · Campaign extras (CONFIG) · 10 Quality Gates

| Step | Status | Target (`Dn`) | Action (`does(e)` + bound) | Verify (`succeeds(e)` probe / check) | Bank (state / artefact update) |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `—` | `—` | `—` | *Queue empty.* | `—` | `—` |

---

## PARKED
*Deferred desires (`Dn`), fallback desires, flags (`Fn`), or intentions (`AI9c`) with explicit revisit triggers.*

| Item ID | Parked On | Reason for Deferral | Revisit Trigger |
| :--- | :--- | :--- | :--- |
| `—` | `—` | *Nothing parked.* | `—` |

---

## FLAGS (⚑)
*Observations and out-of-scope collateral side-effects logged mid-phase under **flag-don't-act** (§5.2). Surfaced in every `bdi status`; never acted upon unbidden; promoted to `DESIRES` at the next `bdi deliberate` if warranted.*

- *No open flags.*

---

## LOG
*Append-only, numbered ledger of macro invocations, mode switches, retired beliefs, and verdicts. The `Ln` number, not the timestamp, fixes the order.*

- `L1` · `<YYYY-MM-DD>` · `INIT` · Instantiated fresh `BDI_STATE.md` from `bdi_llm_protocol.md` v0.6.1 Appendix C (`File · Propose · Manual`).

---

## CHECKPOINTS
*Banked snapshots (`bdi checkpoint <name>`). `bdi run` never crosses a checkpoint boundary automatically.*

| Checkpoint Name | Date | State Snapshot File | Deliverable MD5 / Git Tag | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `—` | `—` | `—` | `—` | *No checkpoints banked yet.* |
```

---

## References

- Rao, A. S. & Georgeff, M. P. (1991). Modeling Rational Agents within a BDI-Architecture. *Proceedings of the Second International Conference on Principles of Knowledge Representation and Reasoning (KR'91)*.
- Rao, A. S. & Georgeff, M. P. (1995). BDI Agents: From Theory to Practice. *Proceedings of the First International Conference on Multi-Agent Systems (ICMAS-95)*.
- Georgeff, M. P. & Bonollo, U. (1983). [Procedural Expert Systems](https://ijcai.org/proceedings/1983/0035.pdf). *Proceedings of the Eighth International Joint Conference on Artificial Intelligence (IJCAI 1983)*.
- Georgeff, M. P. & Lansky, A. L. (1987). Reactive Reasoning and Planning. *Proceedings of the Sixth National Conference on Artificial Intelligence (AAAI-87)*.
- Kinny, D. N. & Georgeff, M. P. (1991). Commitment and Effectiveness of Situated Agents. *Proceedings of the Twelfth International Joint Conference on Artificial Intelligence (IJCAI-91)*.

---

*End of protocol v0.6.1. Feed improvements back here first; the skill follows the version, never leads it.*
