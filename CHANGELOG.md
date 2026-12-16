<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Changelog

All notable changes to the BDI-LLM protocol and the `bdi-llm` skill are recorded here. The protocol (`bdi_llm_protocol.md`) is the Source; the skill is compiled from it and always carries the same version number.

bdi-llm BA, the Copilot variant in `copilot/bdi_llm_ba/`, has its own version number. Its entries are headed with its name and say which protocol version it follows.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.8.0] - 2026-12-18

Learning experimental release. Fixed remains the default and behaves as it did in 0.6.2.

- Add Axis E, whether the loop learns: Fixed (the default) or Learning (opt-in and experimental). A missing setting means Fixed.
- In Learning, a verified repair can yield one method in the form *when → do → check*. The *when* names the kind of work, never the failure. The method becomes eligible once its result is accepted.
- Consult eligible lessons at `bdi plan`, after the ordinary outline, in a selection bounded by `lesson_limit` (default 10).
- Settle each lesson event by decision rows M01 to M14: one credit for a use that survives in an accepted result, reversal on rejection, one debit for evidenced harm, retirement at zero.
- Carry eligible lessons to a new campaign at `bdi init` by default (`transfer_scope=successor`). `transfer_scope=local` carries nothing. An import arrives unconfirmed at score 2, with its original campaign and evidence IDs.
- A lesson advises and never authorises. Learning changes no model weights, authority, goals or rules.
- Add a `LESSONS` block and schema 0.8.0 to the state template. Fixed keeps existing lesson rows inert and intact.
- The release check requires Fixed as the one template default and well-formed Learning structures. The offline tests cover every vector of the Learning table.
- Learning's evidence so far is simulated: one worker per condition, one model family, synthetic jobs and no running Claude Code installation. See the [release notes and known limits](docs/release-0.8.0.md).

## [bdi-llm BA 0.3.0] - 2026-12-18

Based on protocol 0.8.0. Fixed by default. Learning is opt-in and experimental, and has not yet been run on a real host.

- Add a Behaviour setting, Fixed or Learning, with a lesson limit of 10 and a `Carry lessons` setting. Core section 19 adapts the protocol's Learning rules and decision rows M01 to M14.
- Add `bdi init [project name]` to start a new project in the same chat. It carries nothing from an earlier state except lessons, and those only under Learning.
- A document the user reports without supplying its text is graded as a user statement (G4). With no tools, a reply never implies that anything was searched or opened.
- An unnamed project shows as `Project: unnamed`. Replies that decline a request or correct a command still end with a `Waiting for:` line.
- Add a Lessons section, lesson IDs and schema BA 0.3.0 to the state layout. A v0.1.0 or v0.2.0 state migrates once and stays in Fixed.
- Add hand checks for Learning to the smoke test and a step authority script to the mode checks. The builder rejects a default other than Fixed.

## [0.6.2] - 2026-12-14

- Support bounded in-scope Auto repairs, equivalent Verify corrections and independent work during a local hold.
- Keep original obligations, required reviews, authority, remaining allowance and operation IDs through recovery.
- Preserve pending items on invalid commands. Require clear human direction for Veto.
- `bdi run` takes an optional count. A new campaign gets a default allowance of 20, and an older campaign needs an explicit count.
- Boot checks trust and authority before any inherited probe and never grants approval.
- This interim edition is Fixed only. It retains live campaign history without creating or importing reusable methods.
- Generate a short Claude launcher and byte-matched protocol reference. Check the exact reproducible two-file archive, including its version and contents.
- Add offline tests, pre-build drift checks and a read-only GitHub Actions job. See the [migration and release checks](docs/release-0.6.2.md).

## [bdi-llm BA 0.2.0] - 2026-12-14

Based on protocol 0.6.2, Fixed only.

- Continue safe Auto repairs within an explicit allowance and keep local holds scoped to real dependencies.
- Bind risk approvals, verification and sign-off to the relevant revision. Require fresh approval for Medium, High and Unknown in every mode.
- Separate provenance from authority and reconcile traceability against the full inventory. Preserve pending approvals, attempts and unresolved outcomes on handover.
- Rebuild the seven-file bundle and reject missing, older or newer protocol bases.

## [bdi-llm BA 0.1.0] - 2026-12-04

First release of bdi-llm BA, a variant of the protocol for business-requirements work in Microsoft 365 Copilot. It follows protocol 0.6.1.

### Added

- **bdi-llm BA**, in `copilot/bdi_llm_ba/`. One generated file, `bdi_llm_ba.md`, is uploaded to a Copilot chat and started with `bdi boot`. It is built from seven source files in the same folder.
- **An engine adapted from Appendix A of the protocol** (`Core/BDI_Engine.md`), for an assistant with no file system. It keeps one committed intention, a closed list of desires, ratification with `agreed`, plan steps made of Action, Verify and Bank, and flags for anything off-task. After a command that changes the state, only the sections that changed are reprinted; `bdi checkpoint` prints the whole state.
- **Rules for business analysis** (`Core/BDI_Core.md`):
  - A belief lifecycle from Proposed to Retired.
  - Six grounding levels, G1 to G6, for how far a source can be trusted.
  - Three verification levels, V1 to V3. The assistant cannot verify on its own say-so.
  - Confidence bands (High, Medium, Low) read off grounding and verification, never a percentage.
- **Typed, risk-rated plan steps**: reasoning, retrieval, tool and artefact steps, each rated Low, Medium or High. An unrated step counts as High. High risk steps always need approval.
- **Three modes**: Manual, Assisted and Auto. What the assistant may reach is a separate Tools setting.
- **A plan at risk.** When a belief an approved plan rests on is challenged, the plan is kept and held, and `bdi reconsider` repairs it, as in protocol 0.6.1.
- **Packs**: a requirements-analysis domain pack with ten quality checks, a Business Requirements artefact pack (high-level requirements, user stories, business rules, acceptance criteria and dependencies), and a review pack.
- **Its own state file**, `BDI_State_BA.md`, with a blank template. The name and layout differ from the protocol's `BDI_STATE.md`.
- **Commands**: `bdi boot`, `bdi perceive`, `bdi deliberate`, `agreed`, `bdi plan`, `next`, `bdi review`, `bdi reconsider`, `bdi park`, `bdi status`, `bdi checkpoint`, `bdi export`, `bdi style` and `bdi mode`.
- `scripts/build-ba-kit.sh`, which builds the upload file and checks that every source file carries the same kit version and protocol basis.
- **A smoke test**, `copilot/bdi_llm_ba/SmokeTest.md`: one prompt that walks an assistant through a scripted session, a step per `next`, and reports PASS or FAIL for each step.
- A guide for the kit, `copilot/bdi_llm_ba/README.md`, and pointers to it from `README.md` and `docs/macros.md`.

## [0.6.1] - 2026-12-04

Chat mode prints less, an approved plan is put at risk where it used to be dropped, and the handling of a plan under Auto and Veto is spelled out. File and Audit modes print as before.

### Changed

- **Chat mode reprints only the blocks that changed** *(behaviour)*, each in full. A block that is not reprinted is unchanged. This reverses the 0.6.0 change that made Appendix A reprint every block each turn: in a chat with no file system, replies grew with the state and soon became too long to use.
- **`bdi checkpoint` in Chat mode reprints every block** *(behaviour)*, word for word from its latest print. That print is the snapshot to save. Appendix A gains `bdi checkpoint [name]`, and a pending card or plan stays open across it.
- **An approved plan is put at risk, never dropped, when a belief it rests on changes** *(behaviour)*. Claude reports `PLAN AT RISK`, holds the queue, and `bdi reconsider` repairs the plan within the standing intention. Until now the protocol covered pending plans only, and assistants disagreed about approved ones. Appendix A carries the same rule.
- **A plan under Auto or Veto is queued without ratification** *(clarification)*. Under Veto it is announced with the veto window open: no step runs until your next message, and an objection returns it to `bdi plan`. Section 4 and Appendix A now say so.
- **Appendix A can resume from a snapshot.** Paste the prompt, then the saved snapshot, and the assistant loads it word for word.
- **`bdi status` in Chat mode** shows the number of state-changing turns since the last full print, because between two full prints no single reply holds the whole state.
- **Section 3** describes Chat mode's new cost: no persistence, and the state spread over many replies between checkpoints.
- **The `bdi-llm` skill** is regenerated from the protocol at 0.6.1.

## [0.6.0] - 2026-12-04

A review of the protocol against Rao & Georgeff's papers. The loop behaves as before, apart from the items marked *(behaviour)*.

### Changed

- **Axiom labels follow Rao & Georgeff's KR'91 paper.** Blind, single-minded and open-minded commitment are AI9a, AI9b and AI9c, and volitional commitment is AI3. New state files carry these labels. A state file written under 0.5.0 still shows the old ones, where `AI3` meant open-minded commitment; edit them to match.
- **Boot accepts a checkpoint snapshot** *(behaviour)*. If there is no `BDI_STATE.md`, `bdi boot` takes the most recent `BDI_STATE_<name>.md`, says which one, and continues in `BDI_STATE.md`. An archive made by `bdi init` is not a snapshot.
- **The checkpoint snapshot is the handover** *(behaviour)*. `bdi checkpoint` hands the snapshot back for the next session. There is no separate handover document.
- **`bdi checkpoint` leaves a pending card or plan pending** *(behaviour)*. It used to lapse the item, which contradicted the rule for unattended runs under Propose.
- **The chat-only prompt in Appendix A reprints every block each turn** *(behaviour)*, as Chat mode (§3) already said. It used to reprint only the blocks that changed.
- **Sub-world compatibility** replaces "subset geometry" in the mental-state consistency rule, citing the paper's conditions CI1 and CI2.
- **The Quality Gates are now a table**, each gate with its check and the sections that enforce it.
- **The Kinny–Georgeff note** reports the result as the paper does (bold and cautious agents, and reacting to the changes that matter) and treats ratification as a separate question.
- **Beliefs and knowledge.** Beliefs are fallible, as in Rao & Georgeff's logic. A passed probe is what earns "knowledge".

### Added

- **ID conventions** for beliefs, hypotheses, desires, plan steps, flags and log lines. An ID is never reused *(behaviour)*. The template's empty DESIRES row no longer holds `D-01`, and the checksum belief added at the first checkpoint takes the next free ID.
- A note on how the `DESIRES` table relates to Rao & Georgeff's GOAL.
- Definitions of *checkpoint boundary* and *edit gate*.
- A naming note for running the protocol with an assistant other than Claude.
- The PRS reference: Georgeff & Lansky, "Reactive Reasoning and Planning" (AAAI-87).

### Fixed

- **The state-file table in §2 renders in full on GitHub.** Three rows were cut off at the first `|` inside a code span.
- The conventions now say that working files change only through an O-step's Action or a checkpoint's version bump. The earlier wording said that only `bdi checkpoint` and `bdi init` create files.
- The conventions no longer say that every macro appends a LOG line: `bdi status` and a bare `bdi mode` are read-only, and `bdi run` logs one line per step.
- Passages in the protocol and `SKILL.md` that restated only one of Ratification rule 6's three triggers now defer to the rule.
- §5.4 no longer says an intention is dropped only when it is believed impossible. It defers to `bdi reconsider` (§4.7), which also drops one that is beyond the campaign's resource bounds or whose repair would break an invariant.
- Smaller wordings: `next` gates every step, not "everything"; the undefined "active stream locks" is replaced; a mode's short code is no longer called a "legacy code"; §8.2 names the snapshot that `bdi checkpoint` hands back; and "toward" is now "towards".
- `README.md`, `claude/README.md` and `docs/macros.md` now match the protocol on which macros leave a pending item waiting and on the file a checkpoint hands back.
- Teaching interludes are no longer described as gated by `next`, which always means `bdi step`.
- Removed two references to numbered failure modes that the document never listed.

## [0.5.0] - 2026-11-30

First public release.

### Added

- **The protocol**, `bdi_llm_protocol.md`. It puts a Belief–Desire–Intention executive, after Rao & Georgeff (KR'91, ICMAS-95) and the PRS execution model, in charge of a large language model. The executive decides what to pursue, when to commit and when to reconsider. The LLM does the work inside each phase.
- **State on disk.** One `BDI_STATE.md` file holds the canonical state: config, beliefs, hypotheses, desires, intention, plan queue, parked items, flags, a numbered, append-only log and checkpoints. Replies carry only the parts that changed. A blank template ships as Appendix C and is created with `bdi init`.
- **Sourced, probed beliefs.** Every belief names its source and, where possible, a re-runnable probe. Claims with neither are kept apart in HYPOTHESES and never ground an edit to a delivered file.
- **Macros**, typed at the start of a message as `bdi <macro>`, with `bdi-<macro>` and `/bdi-llm <macro>` as equivalent forms: `boot`, `init`, `perceive`, `deliberate`, `deliberate!`, `plan`, `step` (alias `next`), `run`, `reconsider`, `verify`, `status`, `checkpoint`, `park` and `mode`.
- **Ratification with `agreed`.** In Propose mode, both decision cards and plans wait for your approval.
  - `agreed` ratifies the recommendation. `agreed Dn` picks another listed option, and clear synonyms such as "yes" or "go ahead" also count.
  - An unclear reply gets a one-line question back. An option that isn't on the card gets a one-line correction. Nothing is committed on a guess.
  - A pending card or plan carries a `Rests on:` line naming the beliefs it relies on. It lapses at the next macro (read-only and perception macros excepted), and it is cancelled when a belief it rests on changes.
- **Plans as O-steps.** Every step is an Action / Verify / Bank triple. The executor follows eight edit-safety rules, including one edit per step, a uniqueness check on every replacement, a bounded size change, and never overwriting a delivered version.
- **Verification as its own phase.** `bdi verify fresh` hands the check to an independent subagent that sees only the state file and the working files, and is told to refute rather than confirm.
- **Four configuration axes**:
  - A, where the state lives: File, Chat or Audit.
  - B, how deliberation commits: Propose, Auto or Veto.
  - C, how fast the loop runs: Manual, Batch or Verified.
  - D, packaging: Source or Compiled.
  Each axis comes with guidance on when to use each setting, including guidance for unattended runs.
- **Quality Gates.** Ten standing checks drawn from Rao & Georgeff's KR'91 semantics. They cover consistency between beliefs, desires and intention; matching the commitment rule to the phase; keeping side-effects out of intentions; and separating what is uncertain from what is a choice.
- **Deployment guide** for Claude Code, Git/GitHub and VS Code, plus a boot-kit for moving between sessions, a recovery drill, a Chat-mode prompt for any LLM (Appendix A) and a ten-turn worked example (Appendix B).
- **The `bdi-llm` skill** (`claude/skills/bdi-llm/`, released as `bdi-llm.skill`). It is compiled from the protocol and carries the full rulebook and the state template. In Claude Code it gives the single slash command `/bdi-llm`.

[0.8.0]: https://github.com/ububon/bdi-llm/releases/tag/v0.8.0
[0.6.2]: https://github.com/ububon/bdi-llm/releases/tag/v0.6.2
[0.6.1]: https://github.com/ububon/bdi-llm/releases/tag/v0.6.1
[0.6.0]: https://github.com/ububon/bdi-llm/releases/tag/v0.6.0
[0.5.0]: https://github.com/ububon/bdi-llm/releases/tag/v0.5.0
