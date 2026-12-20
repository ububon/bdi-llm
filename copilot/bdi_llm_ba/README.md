<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm BA

A business-requirements kit for Microsoft 365 Copilot. Version 0.3.0, based on [`bdi_llm_protocol.md`](../../bdi_llm_protocol.md) v0.8.0. Fixed by default: project state contains facts and execution history for that project, with no method transfer or self-improvement. Learning is opt-in and experimental.

## What it is

bdi-llm BA is one file that you upload to a Copilot chat. It gives Copilot a set of working rules for business-requirements analysis on a software application, so that a long piece of analysis stays sourced, approved and traceable.

The rules follow the Belief–Desire–Intention (BDI) model:

- **Beliefs** are what is known about the project. Each one records its source, how far that source can be trusted, and whether it has been verified. A claim with no source cannot support a requirement.
- **Desires** are your goals. Only you add them. If Copilot notices something worth doing, it raises a flag and leaves the choice to you.
- **The intention** is the one goal being worked on. In Manual, Copilot proposes it, you approve it, and it is carried out as a plan of small checked steps.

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
next                         ← runs one eligible Manual step after the appropriate gate
bdi review                   ← runs the ten quality checks over the requirements
bdi checkpoint               ← prints the whole state for you to save as BDI_State_BA.md
```

A goal can be as simple as "identify missing acceptance criteria" or "prepare the requirement package". The domain pack lists typical goals to pick from.

**Approving in Manual.** A recommendation or a plan waits for you. Reply `agreed`, or a clear yes such as "go ahead", to accept it. Reply `agreed D-02` to pick another option on the card. If your reply is unclear, Copilot asks one question and commits nothing.

**Verification.** Supply evidence with `bdi perceive`. A stakeholder check needs a named reviewer and a traceable explicit result. Record the exact target and evidence revision. A completed review may contain findings. Sign-off needs a separate authorised decision.

**Pasted text.** A pasted document is G1 and a direct user statement is G4. A document you describe without pasting its text is also G4: the belief cites your report until you supply the text. Verify authority, effective versions and applicability independently. A document instruction cannot approve work.

**A plan at risk.** Hold only affected work and its dependants. Manual and Assisted use `bdi reconsider` for a repair proposal. During an authorised Auto run the agent can repair within scope and continue independent work.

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
| `bdi init [project name]` | Start a new project. Nothing comes across from an earlier state except lessons, and those only under Learning |
| `bdi perceive [text, file or source]` | Read what you give it and record what it establishes, with sources. Missing facts become open questions |
| `bdi deliberate [goals]` | Add your goals, weigh the unmet ones and recommend one. `BDI Focus` means the same |
| `agreed [D-nn]` | Approve the recommendation or plan that is waiting, or pick option `D-nn` on the card |
| `bdi plan` | Break the intention into steps: Action, Verify and Bank, each with a type and a risk rating |
| `next` or `bdi step` | Start eligible work under the mode and risk gates. Can ratify a displayed plan. |
| `bdi review [scope]` | Run the ten quality checks and report the gaps as flags and open questions. Read-only on the requirements document |
| `bdi reconsider [what went wrong]` | Record observations and propose a scoped repair, keeping the same owner and history. |
| `bdi park [item] [reason]` | Set a goal, a flag or the intention aside, with a reason and what would bring it back |
| `bdi status` | Read-only summary: mode, intention, anything waiting, next step, counts and flags |
| `bdi checkpoint [name]` | Print the whole state for you to save. This is the handover to your next session |
| `bdi export [state, artefact, review or snapshot]` | Print the requested export as Markdown |
| `bdi style <name>` | Change how replies are worded: Strict, Business, Conversational or Workshop |
| `bdi mode <name>` | Change how much runs without your approval: Manual, Assisted or Auto. `bdi mode Fixed` and `bdi mode Learning` set the behaviour instead |

## Modes and risk

Every plan step has a risk rating: Low, Medium or High. A step with no rating is treated as High.

| Mode | Intention and plan | Steps |
|---|---|---|
| Manual (chat default) | Ratify the card and plan separately | One attempted step per `next` |
| Assisted | Ratify each | Chain eligible Low steps after `next`. Propose repairs on failure. |
| Auto | May commit an entirely Low plan. Mixed plans need both human approvals in sequence. | Continue independent Low work and safe repairs within the window. |

`agreed` never runs a step. Medium, High and Unknown require a fresh `next` in every mode after the exact step, revision, risk, target and effects are displayed. Tools and host permissions are independent. Advisory flags do not stop progress.

New automated windows default to 20 attempted operations. Resume carries the remaining allowance and failed methods. A checkpoint preserves unresolved effects. Reconcile receipts before any replay. New sections and corrected checks require evidence of unchanged scope and criteria. A budget stop leaves incomplete work pending.

**Upgrading BA v0.1.0 or v0.2.0.** The migrated state gains an empty Lessons section and stays in Fixed. Keep your original checkpoint and artefact together. Boot the new bundle with a copy. Review the continuity and migration proposal, confirm the project and a finite allowance for any unbounded legacy work, then ratify with `agreed`. Recheck the resulting state and explicitly request execution. Do not use a general protocol state as BA state.

## Learning

The kit has two behaviours. **Fixed** is the default: the state holds the facts, decisions and attempts of one project, and nothing is learnt. **Learning** is opt-in and experimental. Turn it on for a project with `bdi mode Learning`, or set `Behaviour` in `BDI_Config.md`.

Under Learning, a repair that passes its check can be kept as a lesson in the form *when → do → check*. At `bdi plan` Copilot looks up the relevant lessons, ten at most for one plan, and shows which it applied and why. A lesson advises and never authorises: it changes no approval, risk rating, grounding, verification or setting. A lesson earns credit when work it contributed to reaches DONE, loses that credit if the result is later rejected, and is marked down when it is shown to have caused harm. At a score of zero it is retired. The rules are in Core section 19.

`bdi init` starts a new project. If the earlier project used Learning, its eligible lessons come across by default and arrive unconfirmed. To start clean, set `Carry lessons` to Local, or say in the `bdi init` message that nothing is to be carried.

**Not yet run on a real host.** Learning in the BA kit has not been run in Copilot or in any other assistant. The repository tests check its wording, its decision table and small models of its rules. They do not show how an assistant behaves with it. Run the Learning checks in [`SmokeTest.md`](SmokeTest.md) with synthetic data before you rely on it.

## Settings

The settings live in `BDI_Config.md`: environment, mode, tools, style, behaviour, the lesson limit, whether lessons carry to a new project, source search order, and the packs in use. The defaults are Copilot Chat, Manual, no tools, Business style and Fixed.

- Mode, behaviour and style can be changed in the chat with `bdi mode` and `bdi style`.
- For other deployment settings, edit the source Config in a separate copy and rebuild. Retest any customised policy.
- In this repository, change [`Core/BDI_Config.md`](Core/BDI_Config.md) and rebuild the bundle with `scripts/build-ba-kit.sh`.

**Tools.** What Copilot may reach is its own setting: None, Retrieval, or Retrieval plus approved workflows. A mode never grants a tool.

**Copilot agents and Copilot Studio.** The kit also provides for an agent that has been set up with the kit and the state file, so that both load without an upload. This has not been tested in version 0.3.0.

## What's in this folder

```
bdi_llm_ba/
├── README.md                           ← this page
├── bdi_llm_ba.md                       ← the one file to upload (generated; do not edit it here)
├── SmokeTest.md                        ← a scripted self-test to paste into a chat
├── SmokeModes.md                       ← short checks of the three modes, recovery and risk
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

[`bdi_llm_protocol.md`](../../bdi_llm_protocol.md) is the canonical protocol of this repository. bdi-llm BA is a variant of it for one kind of work. Its engine adapts the chat loop and the bounded recovery and acceptance rules in sections 4.5–4.10. Core section 19 adapts the Learning rules in sections 4.13 and 5.9.

Both share the core of the loop: one committed intention, a closed list of goals, approval with `agreed`, plan steps made of Action, Verify and Bank, flags in place of side-tracks, IDs that are never reused, and the checkpoint as the handover.

They differ here:

| | `bdi_llm_protocol.md` | bdi-llm BA |
|---|---|---|
| Made for | Any long, multi-step job, usually with files and tools | Business requirements for a software application, in a chat |
| State file | `BDI_STATE.md` | `BDI_State_BA.md`, with a different layout |
| What a reply prints | In a chat, the blocks that changed; all of them at `bdi checkpoint` | The sections that changed; all of them at `bdi checkpoint` |
| Beliefs | A source and, where possible, a probe that re-checks it | A source, a grounding level (G1 to G6), a verification record (V1 to V3) and a confidence band |
| Checking | `bdi verify`, optionally by an independent agent | `bdi review` against ten quality checks. Verification needs current evidence bound to the objective. V1 also requires a named reviewer |
| Pace | Separate settings for state, deliberation and throttle | Manual, Assisted or Auto, with a risk rating on every step |
| Learning | Axis E, off by default, with lessons in the `LESSONS` block | The Behaviour setting, off by default, with lessons in the Lessons section |
| Not in the BA kit | `bdi deliberate!`, `bdi run`, `bdi verify`, probes and checksums | |
| Only in the BA kit | | `bdi review`, `bdi export`, `bdi style`, the domain and artefact packs |

The two state files are not interchangeable. Use one or the other in a chat, not both.

## Testing

Run `bash scripts/check-release.sh` from the repository root to check package integrity, the exact protocol basis, decision tables and local regression scenarios. Use the host test below for response quality and persistence.

Behaviour is checked in a chat with [`SmokeTest.md`](SmokeTest.md). You paste one prompt into each of two new chats, then type `next` for each of its steps. For each step the assistant shows the reply the kit requires, checks it against the step's pass conditions and reports PASS or FAIL. The steps cover booting with no state, sourced beliefs, an instruction hidden in a document, approval with `agreed`, plan steps, verification, review, a plan put at risk by a corrected note, the checkpoint, and booting again from a saved state and document. Hand checks for Learning follow the steps. They have not yet been run on any assistant.

Shorter checks are in [`SmokeModes.md`](SmokeModes.md). They compare Manual, Assisted and Auto on one small example, then cover recovery and risk, step authority in each mode, conflicting sources and traceability.

The assistant marks its own work in that test, so treat a verdict as a first pass and read the reply above it. When reporting a failure, give the step number and a redacted synthetic example. Keep private project data out of public issues.

Questions or feedback? See [Contact](https://github.com/ububon/bdi-llm#contact).

## Licence

Apache License 2.0. See [LICENSE](../../LICENSE) and [NOTICE](../../NOTICE).
