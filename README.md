<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm

**Version 0.6.2 of the protocol and Claude skill, with version 0.2.0 of the Copilot business-analyst kit.** This edition is Fixed only: it keeps each campaign's own history and does not learn or reuse methods across campaigns.

## Try it and check your setup

Use the protocol on its own in chat, the Claude folder with its bundled reference, or the single Copilot BA upload. Each works independently. Python is only needed for the offline checks.

From the repository root, run `python3 -B scripts/smoke.py all` with Python 3.12. On Windows use `py -3.12 -B scripts/smoke.py all`. No API key, package install or Git history is required. For live checks, see the [smoke test guide](docs/smoke-tests.md), [Claude trial](claude/SmokeTest.md) and [Copilot BA test](copilot/bdi_llm_ba/SmokeTest.md).

**A BDI (Belief–Desire–Intention) executive control loop for LLM agents:** Rao & Georgeff's classic AI architecture as a Claude skill, and an upload-and-go protocol for any LLM.

---

## Your LLM is a brilliant engineer with no tech lead.

Give a large language model one change and it's superb. Give it fifty and it drifts: it refactors things nobody asked for, forgets what's already merged, chases whatever looks interesting, and reports "tests pass" without running them.

Strong teams don't fix this by hiring a smarter engineer. They add a **tech lead** and a process: a backlog, one ticket in progress, acceptance criteria fixed before the work starts, and review by someone who didn't write the code.

**bdi-llm is that tech lead.** It's the Belief–Desire–Intention architecture of Rao & Georgeff, one of the most influential designs for rational agents, acting as the pre-frontal cortex for an LLM brain:

- **Beliefs** are what's actually true in the repo, kept in a file rather than in the model's head. Every belief has a source and, wherever possible, a *probe*: a command that re-checks it, the way CI does. A claim with no source can't justify an edit.
- **Desires** are the backlog: a closed list of goals. Nobody invents tickets mid-sprint.
- **The intention** is the one ticket in progress. It's held until it's done, shown to be impossible, or deliberately set aside.
- **Plans** are tasks with acceptance criteria: do *this*, verify *that*, record *this*. One step at a time, by default with your sign-off.
- **Verification** checks the current result against the agreed criteria. Verified mode also requires an independent pass for the exact revision.
- **Anything off-task** gets a ticket, not a fix in this change. The model notes it and keeps going.

The model still does all the clever work: reading, reasoning, drafting, coding. The loop decides *what* it works on, *when* it commits, and *when* it stops to reconsider.

## The loop

The default is Manual. Auto can continue eligible work within its authorised run. A recovery checkpoint can preserve incomplete work at any stage.

```mermaid
flowchart TD
    P["Perceive evidence"] --> D["Choose one goal"]
    D --> PL["Plan and check authority"]
    PL --> S["Attempt an eligible step"]
    S --> V{"Check result"}
    V -->|More work| PL
    V -->|Repair supported| R["Repair within scope"]
    R --> PL
    V -->|No route or budget| H["Save pending work"]
    V -->|Criteria met| A{"Required reviews passed?"}
    A -->|Yes| C["Record acceptance"]
    A -->|Pending| H
    A -->|Repair possible| R
```

## Get started

Pick whichever suits how you work.

**1. Any chat assistant (no install).** Upload [`bdi_llm_protocol.md`](bdi_llm_protocol.md) to the chat and say `bdi boot`. Without file tools, use the portable prompt in Appendix A of the protocol (Chat mode).

**2. Claude, as a skill.** Download `bdi-llm.skill` from the [latest release](https://github.com/ububon/bdi-llm/releases/latest) and upload it to Claude as a custom skill. The rules then travel with you to every chat. You only bring your state file.

**3. Claude Code.** Tell Claude Code:

> *"Install bdi-llm from https://github.com/ububon/bdi-llm into this project."*

It copies the `claude/skills/bdi-llm/` folder into your project's `.claude/skills/`. Or copy that folder yourself: into `.claude/skills/` for one project, or `~/.claude/skills/` for all your projects. Either way you get the `/bdi-llm` command. (In VS Code, if `/bdi-llm` doesn't appear in the Claude Code chat panel, run `claude` in the integrated terminal instead. Typing `bdi <macro>` works either way.)

To update, copy the folder again (or ask Claude Code to).

**One-line install, also for other coding agents.** The open [`skills`](https://skills.sh) CLI installs the same skill folder for Claude Code, and for GitHub Copilot, Cursor, Codex and other agents that read `SKILL.md`:

```
npx skills add ububon/bdi-llm
```

**4. Microsoft 365 Copilot, for business analysts (BA v0.2.0).** Upload [`copilot/bdi_llm_ba/bdi_llm_ba.md`](copilot/bdi_llm_ba/bdi_llm_ba.md) to a Copilot chat and say `bdi boot`. This is **bdi-llm BA**, a variant of the protocol for business-requirements work: requirements, user stories, business rules and acceptance criteria, with traceability between them. It has its own state file and its own set of commands, so start with its guide: [`copilot/bdi_llm_ba/README.md`](copilot/bdi_llm_ba/README.md).

Step-by-step guide for Claude: [`claude/README.md`](claude/README.md). All macros on one page: [`docs/macros.md`](docs/macros.md).

### Your first session

```
bdi boot                ← Claude finds (or offers to create) BDI_STATE.md and shows its status
bdi init my-task        ← start a fresh campaign
bdi deliberate <goals>  ← register your goals; Claude proposes one to commit to
agreed                  ← your tick is the signature
bdi plan                ← Claude lays out checked steps
next                    ← approves the plan and runs one step, with evidence; repeat
```

**Approving decisions.** In Propose mode (the default), Claude shows a decision card or a plan and waits. Reply `agreed` (or "yes", "go ahead") to accept the recommendation, or `agreed D-02` to pick another option. For a plan, `agreed` approves it without running anything, and an eligible `next` approves it and runs one step. Batch or Verified also accepts a valid `bdi run [n]` for the displayed plan. A qualified reply grants no approval. If your reply is unclear, Claude asks rather than guesses. If your choice isn't on the card, Claude says so and lists the options. An invalid request preserves the pending item. A superseding macro or material change to its supporting facts ends it. Status and recovery checkpoints preserve it.

Type macros at the **start** of a message. `bdi plan`, `bdi-plan` and `/bdi-llm plan` all mean the same thing; `/bdi-llm` is the only slash command, so bdi-llm never clashes with built-in commands such as Claude Code's `/plan` or `/status`.

## Macros

| Macro | What it does |
|---|---|
| `bdi perceive [target]` | Read a file, URL or pasted text; record what's true, with sources and probes |
| `bdi deliberate [goals]` | Weigh the open goals; recommend one; commit when you agree |
| `agreed [Dn]` | Approve the decision card or plan that's waiting (or pick option `Dn`) |
| `bdi plan` | Break the intention into Action / Verify / Bank steps |
| `bdi step` or `next` | Do exactly one step, show the evidence, stop |
| `bdi run [n]` | Batch or Verified only. Attempt up to the remaining limit. Auto continues supported repairs within authority. A required checkpoint or exhausted budget ends the run |
| `bdi verify [fresh]` | Re-run the checks; `fresh` hands them to an independent sceptic |
| `bdi reconsider` | Record the observed failure, check effects and repair within scope |
| `bdi checkpoint [name]` | Record recovery or accepted status and evidence. A commit, tag or push needs explicit authority |
| `bdi park`, `bdi status`, `bdi mode` | Defer an item · read-only summary · switch modes |

Modes trade safety for speed. The default is **File · Propose · Manual**: state on disk, you ratify each commitment, one step per `next`. See §3 of the protocol for when to loosen the reins.

**v0.6.2 execution.** This interim edition is Fixed only. It retains live campaign history without creating or importing reusable methods. Manual executes one operation. A new campaign starts with a default run limit of 20. For an older campaign lacking a finite limit, specify a count. A status request never clears Veto. Verified requires independent acceptance of the exact final candidate. A later mode switch cannot cancel a required review.

## What's in this repository

```
bdi-llm/
├── bdi_llm_protocol.md          ← the protocol: upload this, or read it
├── docs/macros.md               ← one-page macro cheat-sheet (all assistants)
├── docs/smoke-tests.md          ← smoke tests: quick offline checks and live trials
├── docs/release-0.6.2.md        ← release checks and migration notes for v0.6.2
├── claude/
│   ├── README.md                ← getting started with Claude
│   ├── SmokeTest.md             ← smoke tests for the Claude skill
│   └── skills/bdi-llm/          ← the Claude skill (generated from the protocol)
├── copilot/
│   └── bdi_llm_ba/              ← bdi-llm BA: business-requirements kit for Microsoft 365 Copilot
│       ├── README.md            ← getting started with the kit
│       ├── bdi_llm_ba.md        ← the one file to upload (generated from the kit's source files)
│       ├── SmokeTest.md         ← a scripted self-test to paste into a chat
│       ├── SmokeModes.md        ← short checks of the three modes, recovery and risk
│       └── Core/ · DomainPacks/ · ArtefactPacks/ · State/   ← the kit's source files
├── tests/                       ← offline Python checks and simulated cases
├── scripts/smoke.py             ← quick offline checks (no install, no network)
├── scripts/check-release.sh     ← check tracked outputs before rebuilding
├── scripts/build-skill.sh       ← regenerates and packages the skill
├── scripts/build-ba-kit.sh      ← regenerates the kit's upload file and checks it
├── .github/workflows/ci.yml     ← runs the same checks on GitHub for pushes and pull requests
├── CHANGELOG.md
├── LICENSE                      ← Apache 2.0
└── NOTICE
```

## Checking a checkout

Use Bash and Python 3.12. Run `bash scripts/check-release.sh` from the project root. It checks for drift **before** regeneration, then builds the two packages and runs the offline suite. See the [release and migration notes](docs/release-0.6.2.md).

The protocol is the source of truth. Edit its Markdown and the launcher template as needed. Rebuild with `bash scripts/build-skill.sh`. Edit BA in the seven source files and run `bash scripts/build-ba-kit.sh`. Rebuild both when the protocol changes. Keep the generated reference, launcher and BA Markdown in Git. Attach the generated skill archive separately when authorised to release.

## References

- Rao, A. S. & Georgeff, M. P. (1991). Modeling Rational Agents within a BDI-Architecture. *Proceedings of the Second International Conference on Principles of Knowledge Representation and Reasoning (KR'91)*.
- Rao, A. S. & Georgeff, M. P. (1995). BDI Agents: From Theory to Practice. *Proceedings of the First International Conference on Multi-Agent Systems (ICMAS-95)*.
- Georgeff, M. P. & Bonollo, U. (1983). [Procedural Expert Systems](https://ijcai.org/proceedings/1983/0035.pdf). *Proceedings of the Eighth International Joint Conference on Artificial Intelligence (IJCAI 1983)*.
- Georgeff, M. P. & Lansky, A. L. (1987). Reactive Reasoning and Planning. *Proceedings of the Sixth National Conference on Artificial Intelligence (AAAI-87)*.
- Kinny, D. N. & Georgeff, M. P. (1991). Commitment and Effectiveness of Situated Agents. *Proceedings of the Twelfth International Joint Conference on Artificial Intelligence (IJCAI-91)*.

## About the author

Umberto Bonollo is a computer scientist who co-authored the paper "[Procedural Expert Systems](https://ijcai.org/proceedings/1983/0035.pdf)" (IJCAI) with Professor Michael Georgeff while in the Department of Computer Science at Monash University. The paper described expert systems that used procedures that pursue goals while still reacting to new observations, a cited early step towards the Procedural Reasoning System (PRS) and, later, Rao and Georgeff's BDI (Belief–Desire–Intention) AI architecture. bdi-llm brings that BDI architecture to today's LLM agents.

## Contact

- **Bugs and feature requests:** open an [issue](https://github.com/ububon/bdi-llm/issues).
- **Anything else:** message me on [LinkedIn](https://www.linkedin.com/in/umberto-bert-bonollo-2617a14/).

## Licence

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
