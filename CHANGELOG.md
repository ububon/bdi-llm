<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Changelog

All notable changes to the BDI-LLM protocol and the `bdi-llm` skill are recorded here. The protocol (`bdi_llm_protocol.md`) is the Source; the skill is compiled from it and always carries the same version number.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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

[0.5.0]: https://github.com/ububon/bdi-llm/releases/tag/v0.5.0
