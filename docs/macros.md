<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm macro cheat-sheet

Type a macro at the **start** of a message. `bdi plan`, `bdi-plan` and `/bdi-llm plan` all mean the same thing, and case doesn't matter. `/bdi-llm` is the only slash command, and it works where the Claude skill is installed. Full definitions are in §4 of [`bdi_llm_protocol.md`](../bdi_llm_protocol.md).

| Macro | What it does |
|---|---|
| `bdi boot` | Start a session: find `BDI_STATE.md`, re-run its probes, show status |
| `bdi init [name]` | Create a fresh `BDI_STATE.md` for a new campaign |
| `bdi perceive [target]` | Read a file, URL or pasted text; record what's true, with sources and probes |
| `bdi deliberate [goals]` | Weigh the open goals; recommend one; commit when you agree |
| `bdi deliberate!` | Commit to the top goal this once, without waiting for your tick |
| `agreed [Dn]` | Approve the decision card or plan that's waiting; add a `Dn` to pick another option on the card |
| `bdi plan` | Break the intention into Action / Verify / Bank steps |
| `bdi step` or `next` | Do exactly one step, show the evidence, stop (on a new plan, this also approves it) |
| `bdi run n` | Do up to *n* steps, halting at the first failed check or new concern |
| `bdi verify [scope] [fresh]` | Re-run the checks; `fresh` hands them to an independent sceptic |
| `bdi reconsider [error]` | Turn a failure into a belief, then repair the plan |
| `bdi checkpoint [name]` | Bank the work: snapshot, checksums and, in a repo, a commit and tag |
| `bdi park [item] [reason]` | Set something aside, with a reason and a trigger to revisit it |
| `bdi status` | Read-only summary of the current state, including anything waiting for `agreed` |
| `bdi mode [names…]` | Switch modes, e.g. `bdi mode batch`; bare `bdi mode` shows the current settings |

**Approving.** "yes", "go ahead" and other clear yeses count as `agreed`. If a reply is unclear, Claude asks one question rather than guessing. A card or plan that's waiting lapses at your next macro, except `bdi status`, `bdi boot`, `bdi perceive`, `bdi verify`, `bdi checkpoint` and most `bdi mode` changes. It is cancelled if a belief it rests on changes.

**Modes** (defaults in bold): state **File** / Chat / Audit · deliberation **Propose** / Auto / Veto · throttle **Manual** / Batch / Verified. See §3 of the protocol for when to use each. For unattended runs, use Auto.

**bdi-llm BA.** The business-requirements kit for Microsoft 365 Copilot has its own command list and its own modes. It leaves out `bdi init`, `bdi deliberate!`, `bdi run` and `bdi verify`, and adds `bdi review`, `bdi export` and `bdi style`. See [`copilot/bdi_llm_ba/README.md`](../copilot/bdi_llm_ba/README.md).
