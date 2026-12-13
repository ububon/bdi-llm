<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm macro cheat-sheet

Type a macro at the **start** of a message. `bdi plan`, `bdi-plan` and `/bdi-llm plan` all mean the same thing, and case doesn't matter. `/bdi-llm` is the only slash command, and it works where the Claude skill is installed. Full definitions are in §4 of [`bdi_llm_protocol.md`](../bdi_llm_protocol.md).

| Macro | What it does |
|---|---|
| `bdi boot` | Start a session: find `BDI_STATE.md`, reconcile interrupted work, recheck trusted and authorised probes, show status |
| `bdi init [name]` | Create a fresh `BDI_STATE.md` for a new campaign |
| `bdi perceive [target]` | Read a file, URL or pasted text; record what's true, with sources and probes |
| `bdi deliberate [goals]` | Weigh the open goals; recommend one; commit when you agree |
| `bdi deliberate!` | Use Auto once for a human-directed decision. Preserve the current owner, veto and plan approval rules |
| `agreed [Dn]` | Approve the decision card or plan that's waiting; add a `Dn` to pick another option on the card |
| `bdi plan` | Break the intention into Action / Verify / Bank steps |
| `bdi step` or `next` | Do exactly one step, show the evidence, stop (on a new plan, this also approves it) |
| `bdi run [n]` | Batch or Verified only. Attempt up to the remaining limit. Auto continues supported repairs within authority. A required checkpoint or exhausted budget ends the run |
| `bdi verify [scope] [fresh]` | Re-run the checks; `fresh` hands them to an independent sceptic |
| `bdi reconsider [error]` | Record the observed failure, check effects and repair within scope |
| `bdi checkpoint [name]` | Record recovery or accepted status and evidence. A commit, tag or push needs explicit authority |
| `bdi park [item] [reason]` | Set something aside, with a reason and a trigger to revisit it |
| `bdi status` | Read-only summary of the current state, including anything waiting for `agreed` |
| `bdi mode [names…]` | Switch modes, e.g. `bdi mode batch`; bare `bdi mode` shows the current settings |

**Approving.** Check the live reply and displayed revision first. A pause or qualification overrides a command. A valid step or run can ratify a plan only.  "yes", "go ahead" and other clear yeses count as `agreed`. If a reply is unclear, Claude asks one question rather than guessing. An invalid request preserves the pending item. A superseding macro or material change to its supporting facts ends it. Status, boot, perception, verification and checkpoints preserve it unless dependencies have changed.

**Modes** (defaults in bold): state **File** / Chat / Audit · deliberation **Propose** / Auto / Veto · throttle **Manual** / Batch / Verified. See §3 of the protocol for when to use each. For authorised unattended runs use Auto with a finite Batch or Verified allowance. A scheduler cannot clear Veto or supply a required review.

**v0.6.2 execution.** This interim edition is Fixed only. It retains live campaign history without creating or importing reusable methods. Manual executes one operation. A new campaign starts with a default run limit of 20. For an older campaign lacking a finite limit, specify a count. A status request never clears Veto. Verified requires independent acceptance of the exact final candidate. A later mode switch cannot cancel a required review.

**bdi-llm BA.** The business-requirements kit for Microsoft 365 Copilot has its own command list and its own modes. It leaves out `bdi init`, `bdi deliberate!`, `bdi run` and `bdi verify`, and adds `bdi review`, `bdi export` and `bdi style`. See [`copilot/bdi_llm_ba/README.md`](../copilot/bdi_llm_ba/README.md).
