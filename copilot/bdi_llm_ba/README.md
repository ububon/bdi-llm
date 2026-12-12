<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm BA

A business-requirements kit for Microsoft 365 Copilot. Version 0.1.0, based on [`bdi_llm_protocol.md`](../../bdi_llm_protocol.md) v0.6.1.

## What it is

bdi-llm BA is one file that you upload to a Copilot chat. It gives Copilot a set of working rules for business-requirements analysis on a software application, so that a long piece of analysis stays sourced, approved and traceable.

The rules follow the Belief–Desire–Intention (BDI) model:

- **Beliefs** are what is known about the project. Each one records its source, how far that source can be trusted, and whether it has been verified. A claim with no source cannot support a requirement.
- **Desires** are your goals. Only you add them. If Copilot notices something worth doing, it raises a flag and leaves the choice to you.
- **The intention** is the one goal being worked on. Copilot proposes it, you approve it, and it is carried out as a plan of small checked steps.

The kit produces two things: a Business Requirements document (high-level requirements, user stories, business rules and acceptance criteria, with traceability between them), and a review of that document against ten quality checks.

Your project's memory is one Markdown file, `BDI_State_BA.md`. Copilot prints it, you save it, and you upload it again next time.

## Quick start

1. Download [`bdi_llm_ba.md`](bdi_llm_ba.md) from this folder.
2. Start a new Copilot chat and attach the file. If you have a `BDI_State_BA.md` from an earlier session, attach that too.
3. Type `bdi boot`.

The first time, there is no state file. Copilot says so and starts from a blank one.

## Your first session

Attach the documents you are working from, such as a draft requirements document, workshop notes or a specification, then:

```
bdi boot                     ← loads the kit and the state, and shows where things stand
bdi perceive                 ← reads what you attached and records what it establishes, with sources
bdi deliberate <your goals>  ← adds your goals and recommends one to work on
agreed                       ← commits to it
bdi plan                     ← lays out the steps, each with a risk rating and its own check
next                         ← approves the plan and runs one step, showing the evidence; repeat
bdi review                   ← runs the ten quality checks over the requirements
bdi checkpoint               ← prints the whole state for you to save as BDI_State_BA.md
```

A goal can be as simple as "identify missing acceptance criteria" or "prepare the requirement package". The domain pack lists typical goals to pick from.

**Approving.** A recommendation or a plan waits for you. Reply `agreed`, or a clear yes such as "go ahead", to accept it. Reply `agreed D-02` to pick another option on the card. If your reply is unclear, Copilot asks one question and commits nothing.

**Verification.** Copilot cannot mark something as verified on its own say-so. A belief counts as verified only when you supply the evidence or name the person who reviewed it, which you do with `bdi perceive`. Until then it is shown as an assumption.

**Pasted text.** A document or meeting notes pasted into the chat are trusted as an attached file. Something you simply state is trusted as a stakeholder statement, one level lower.

**A plan at risk.** If new information overturns something an approved plan relies on, Copilot keeps the plan, says `Plan at risk:` and runs no step. Type `bdi reconsider` and it repairs the plan for you to approve.

**Flags.** Anything Copilot notices outside the current step gets one line marked ⚑ and is left alone. Flags appear in every `bdi status`.

**Ordinary messages.** A message that does not start with a command is ordinary conversation. Copilot answers it and changes nothing in the state.

## Saving your work

A chat keeps nothing between sessions. After a command that changes the state, Copilot prints only the sections that changed, each in full. A section it does not print is unchanged. The whole state is printed at `bdi checkpoint`, or when you ask with `bdi export state`.

Between two whole prints no single reply holds everything, so checkpoint before you close a long chat. `bdi status` shows how many changes have been made since the last whole print, and Copilot suggests a checkpoint once there have been ten.

At the end of a session, type `bdi checkpoint` and save the printed state as `BDI_State_BA.md`. Upload it with `bdi_llm_ba.md` next time and say `bdi boot`. At boot, Copilot sorts what it carried over into four lists (carry forward, revalidate, supersede, retire) and changes nothing until you say `agreed`.

The requirements document is separate from the state, and `bdi checkpoint` does not print it. To save it, type `bdi export artefact`, or `bdi export snapshot` for the state and the document together. Attach the saved document again next session.

## Commands

Type a command at the start of a message. Case does not matter, and `bdi-plan` means the same as `bdi plan`.

| Command | What it does |
|---|---|
| `bdi boot` | Start a session: load the kit and the state, review what was carried over, run the quality checks, show status |
| `bdi perceive [text, file or source]` | Read what you give it and record what it establishes, with sources. Missing facts become open questions |
| `bdi deliberate [goals]` | Add your goals, weigh the unmet ones and recommend one. `BDI Focus` means the same |
| `agreed [D-nn]` | Approve the recommendation or plan that is waiting, or pick option `D-nn` on the card |
| `bdi plan` | Break the intention into steps: Action, Verify and Bank, each with a type and a risk rating |
| `next` or `bdi step` | Run one step, show the evidence and stop. On a new plan, this also approves it |
| `bdi review [scope]` | Run the ten quality checks and report the gaps as flags and open questions. Read-only on the requirements document |
| `bdi reconsider [what went wrong]` | Record a failure as a belief, then repair the plan. Also repairs a plan at risk |
| `bdi park [item] [reason]` | Set a goal, a flag or the intention aside, with a reason and what would bring it back |
| `bdi status` | Read-only summary: mode, intention, anything waiting, next step, counts and flags |
| `bdi checkpoint [name]` | Print the whole state for you to save. This is the handover to your next session |
| `bdi export [state, artefact, review or snapshot]` | Print the requested export as Markdown |
| `bdi style <name>` | Change how replies are worded: Strict, Business, Conversational or Workshop |
| `bdi mode <name>` | Change how much runs without your approval: Manual, Assisted or Auto |

## Modes and risk

Every plan step has a risk rating: Low, Medium or High. A step with no rating is treated as High.

| Mode | Intention and plan | Steps |
|---|---|---|
| Manual (the default in a chat) | You approve each with `agreed` | One step per `next` |
| Assisted | You approve each with `agreed` | Low-risk steps run back-to-back. The run stops at a Medium or High risk step, a failed check or a new flag |
| Auto | Committed without asking when every step is Low risk | Same stops as Assisted |

A High risk step always needs your approval, in every mode. A Medium risk step needs it in Manual and Assisted.

## Settings

The settings live in `BDI_Config.md`: environment, mode, tools, style, the order of trusted sources, and the packs in use. The defaults are Copilot Chat, Manual, no tools and Business style.

- Mode and style can be changed in the chat with `bdi mode` and `bdi style`.
- For the other settings, edit the `BDI_Config.md` section in your own copy of `bdi_llm_ba.md` before you upload it.
- In this repository, change [`Core/BDI_Config.md`](Core/BDI_Config.md) and rebuild the bundle with `scripts/build-ba-kit.sh`.

**Tools.** What Copilot may reach is its own setting: None, Retrieval, or Retrieval plus approved workflows. A mode never grants a tool.

**Copilot agents and Copilot Studio.** The kit also provides for an agent that has been set up with the kit and the state file, so that both load without an upload. This has not been tested in version 0.1.0.

## What's in this folder

```
bdi_llm_ba/
├── README.md                           ← this page
├── bdi_llm_ba.md                       ← the one file to upload (generated; do not edit it here)
├── SmokeTest.md                        ← a scripted self-test to paste into a chat
├── Core/
│   ├── BDI_Core.md                     ← what is tracked and the rules that bind it
│   ├── BDI_Engine.md                   ← how the loop runs: commands, approval, plan steps
│   └── BDI_Config.md                   ← the settings
├── DomainPacks/
│   └── RequirementsAnalysis.md         ← requirement concepts, patterns and the ten quality checks
├── ArtefactPacks/
│   ├── BusinessRequirements.md         ← layout of the Business Requirements document
│   └── BusinessRequirementsReview.md   ← layout of the review
└── State/
    └── BDI_State_BA_Template.md        ← the blank state file
```

`bdi_llm_ba.md` holds the seven source files, one after another. Upload the bundle rather than the separate files.

## How it relates to `bdi_llm_protocol.md`

[`bdi_llm_protocol.md`](../../bdi_llm_protocol.md) is the canonical protocol of this repository. bdi-llm BA is a variant of it for one kind of work. Its engine is adapted from the chat prompt in Appendix A of the protocol.

Both share the core of the loop: one committed intention, a closed list of goals, approval with `agreed`, plan steps made of Action, Verify and Bank, flags in place of side-tracks, IDs that are never reused, and the checkpoint as the handover.

They differ here:

| | `bdi_llm_protocol.md` | bdi-llm BA |
|---|---|---|
| Made for | Any long, multi-step job, usually with files and tools | Business requirements for a software application, in a chat |
| State file | `BDI_STATE.md` | `BDI_State_BA.md`, with a different layout |
| What a reply prints | In a chat, the blocks that changed; all of them at `bdi checkpoint` | The sections that changed; all of them at `bdi checkpoint` |
| Beliefs | A source and, where possible, a probe that re-checks it | A source, a grounding level (G1 to G6), a verification record (V1 to V3) and a confidence band |
| Checking | `bdi verify`, optionally by an independent agent | `bdi review` against ten quality checks. Verification needs your evidence or a named reviewer |
| Pace | Separate settings for state, deliberation and throttle | Manual, Assisted or Auto, with a risk rating on every step |
| Not in the BA kit | `bdi init`, `bdi deliberate!`, `bdi run`, `bdi verify`, probes and checksums | |
| Only in the BA kit | | `bdi review`, `bdi export`, `bdi style`, the domain and artefact packs |

The two state files are not interchangeable. Use one or the other in a chat, not both.

## Testing

`scripts/build-ba-kit.sh --check` confirms that every source file carries the same kit version and protocol basis, and that `bdi_llm_ba.md` is exactly what the source files produce. It cannot check how an assistant behaves.

Behaviour is checked in a chat with [`SmokeTest.md`](SmokeTest.md). You paste one prompt, then type `next` for each of its steps. For each step the assistant shows the reply the kit requires, checks it against the step's pass conditions and reports PASS or FAIL. The steps cover booting with no state, sourced beliefs, an instruction hidden in a document, approval with `agreed`, plan steps, verification, review, a plan put at risk by a corrected note, the checkpoint, and booting again from a saved state and document.

The assistant marks its own work in that test, so treat a verdict as a first pass and read the reply above it. If a step fails, please open an [issue](https://github.com/ububon/bdi-llm/issues) with the step number and the reply.

Questions or feedback? See [Contact](https://github.com/ububon/bdi-llm#contact).

## Licence

Apache License 2.0. See [LICENSE](../../LICENSE) and [NOTICE](../../NOTICE).
