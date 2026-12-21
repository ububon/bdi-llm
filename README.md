<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm

**A self-improving BDI (Belief–Desire–Intention) executive control loop for LLM agents:** Adapting Rao & Georgeff's classic AI architecture as a Claude skill, and an upload-and-go protocol for any LLM.

**Version 0.8.0 of the protocol and Claude skill, with version 0.3.0 of the Copilot business-analyst kit.** Fixed is the default and behaves as it did in v0.6.2. Learning is opt-in and experimental: its evidence so far is simulated, as the [release notes](docs/release-0.8.0.md) explain.

## Your LLM is a brilliant engineer with no tech lead.

Give a large language model one change and it's superb. Give it fifty and it drifts. It refactors things nobody asked for, forgets what's already merged, chases whatever looks interesting and reports “tests pass” without running them.

Strong teams give that brilliant engineer a **tech lead**. There's a backlog, one ticket in progress, acceptance criteria fixed before the work starts and a review by someone who didn't write the code.

**bdi-llm is that tech lead.** It gives a large language model an executive control loop based on Rao and Georgeff's **Belief–Desire–Intention (BDI)** architecture. You can use it as a Claude skill or upload the Markdown protocol to a chat.

The model still does all the clever work — reading, reasoning, drafting and coding. The loop decides *what* it works on, *when* it commits to a goal and *when* it stops to reconsider.

**What's new in v0.8.0?** The tech lead can now learn from one ticket and put that experience to work on the next.

- **[Part I. BDI LLM Agents](#part-i-bdi-llm-agents)** covers **Fixed**, the default. The agent keeps track of the project, works through the agreed plan and checks that the fix holds.
- **[Part II. Self-Improving BDI LLM Agents](#part-ii-self-improving-bdi-llm-agents)** adds **Learning**, which is experimental and which you enable explicitly. The agent can turn a verified fix into a reusable method, try it on a later ticket and keep track of whether it helped.

Both modes preserve the scope, approval and verification safeguards of v0.6.2. **Learning never expands the agent's authority.**

[Get started](#get-started) · [Macros](#macros) · [Compare the modes](#fixed-and-learning-at-a-glance) · [Smoke tests](#check-your-setup) · [Conclusions](#conclusions)

---

## Part I. BDI LLM Agents

### Fixed mode

Imagine you're the tech lead for an online shop. An engineer has picked up a ticket to fix the orders export. The specification says every order ID must come through exactly as entered. Halfway through, they spot a problem in the stock report. Should they fix that too? What evidence would let you close the original ticket? If somebody else takes over on Monday, how will they know where to start?

The BDI agent keeps track of the same things a tech lead does.

- **Beliefs** are what the team knows about the repo and why. Every belief has a source and, wherever possible, a *probe* — a command that rechecks it, the way continuous integration (CI) does. An unsupported claim can't justify an edit.
- **Desires** are the backlog of goals you've given the agent. Nobody invents tickets mid-sprint.
- **The intention** is the one ticket in progress. The agent holds on to it until the result is accepted, the goal proves impossible or you deliberately set it aside.
- **Plans** break the ticket into steps with acceptance criteria. *Action* says what to do, *Verify* says how to check it and *Bank* says what evidence to keep.
- **Verification** checks the result against the agreed criteria. In Verified mode, an independent reviewer must also approve the exact revision you're accepting.
- **Anything off-task** gets flagged for review. The agent records the stock report problem and keeps working on orders. You decide whether it deserves its own ticket.

### The BDI loop

Follow one ticket around the loop. The commands drive the work. In File mode, `BDI_STATE.md` keeps the record that the next session will need.

```mermaid
flowchart TD
    P["bdi perceive"] --> D["bdi deliberate"]
    D -->|Goal agreed| PL["bdi plan"]
    PL -->|Plan approved| S["bdi step or next"]
    S -->|Check fails| R["bdi reconsider"]
    R -->|Revise plan| PL
    S -->|Steps complete| V["bdi verify"]
    V -->|Repair needed| R
    V -->|All checks pass| C["bdi checkpoint"]
    C -->|Next ticket| P
    ST[("BDI_STATE.md")] -.- P
    ST -.- D
```

**Fixed agents can still correct their own mistakes.** When a check fails, the agent records the evidence, reconsiders the plan and can try a different approach. It can add a regression test and remember the outcome. The notebook of reusable lessons stays closed.

**Manual** is the default. Each `next` allows one operation. **Auto** lets the agent choose an authorised goal and revise its plan within that goal. Pair Auto with **Batch** or **Verified** for an authorised run of several operations. A failed step can lead straight to a supported repair or to independent work that can safely continue.

<details open markdown="1">
<summary><strong>When does Auto keep going, and when does it stop?</strong></summary>

An active Auto run continues while there's a safe, authorised way forward and enough allowance left. A blocked step holds up the work that depends on it. The agent can still tackle an independent step on the same ticket.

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

The agent pauses when it needs authority, evidence or a required review that it can't obtain and no other eligible work remains. A required checkpoint or an exhausted allowance also ends the run. A recovery checkpoint can save unfinished work at any stage. Only an accepted result closes the ticket.

</details>

### Get started

Pick whichever suits how you work. Check the version of the protocol you load, including the reference bundled with a skill. The published release and a local copy can differ.

**1. Any chat assistant (no install).** Upload [`bdi_llm_protocol.md`](bdi_llm_protocol.md) and your working files. Say `bdi boot` to resume an existing project. Without file tools, use Chat mode and keep the full checkpoint text. The compact prompt in Appendix A supports Manual steps.

**2. Claude as a skill.** Download `bdi-llm.skill` from the [latest release](https://github.com/ububon/bdi-llm/releases/latest) and upload it to Claude as a custom skill. When you resume, bring your saved state and working files.

**3. Claude Code.** Ask Claude Code to install the repository version.

> Install bdi-llm from https://github.com/ububon/bdi-llm into this project.

You can also copy the complete `claude/skills/bdi-llm/` folder into `.claude/skills/` for one project or `~/.claude/skills/` for all your projects. Keep the bundled reference with the launcher when updating. If `/bdi-llm` doesn't appear in VS Code's chat panel, try `claude` in the integrated terminal. See the [Claude guide](claude/README.md).

The [skills CLI](https://skills.sh) also installs the folder for Claude Code, GitHub Copilot, Cursor, Codex and other coding agents that read `SKILL.md`.

```sh
npx skills add ububon/bdi-llm
```

**4. Microsoft 365 Copilot for business analysts (BA v0.3.0).** Upload [`bdi_llm_ba.md`](copilot/bdi_llm_ba/bdi_llm_ba.md) and say `bdi boot`. The BA kit traces requirements, user stories, business rules and acceptance criteria. It has its own version, commands and state file, `BDI_State_BA.md`. Use the [BA guide](copilot/bdi_llm_ba/README.md) for that kit. Its Learning is also opt-in and experimental, and has not yet been run on a real host. The examples below use the general protocol.

### Your first session

A **campaign** is a project you work on with the agent. To start a new one, load the full protocol and the relevant files in a fresh workspace. Send each line as a separate message, waiting for the reply. Read the recommendation before agreeing and the plan before sending `next`.

```text
bdi init shop-reports
bdi perceive The orders export must preserve each order ID exactly.
bdi deliberate Fix the orders export and add a regression test.
agreed
bdi plan
next
```

The first `next` approves the displayed plan and runs one eligible step. Look at the evidence. Continue with `next` as each step becomes ready. Ask `bdi status` at any point. When the work is ready, use `bdi verify` to check the result and `bdi checkpoint orders-review` to save it.

To **resume**, give the new chat your latest state, the protocol and the working files. Send `bdi boot` and then `bdi status`. Check the campaign ID, the current intention and the next step. Reserve `bdi init` for a new project.

### Who approves what?

In **Propose** mode, the agent shows you a decision card or a plan and waits.

- On a decision card, `agreed` accepts the recommendation. Use `agreed D-02` to pick another listed option. A clear, unqualified “yes” also counts. If your answer is unclear, the agent asks. An unlisted choice leaves the card open.
- On a plan, `agreed` approves without execution. An eligible `next` approves and runs one step. In Batch or Verified, a valid `bdi run [n]` can approve that displayed plan and begin the run.
- An invalid command, a status request or a recovery checkpoint preserves the pending item. A superseding request or a material change to the supporting evidence can invalidate it.
- In **Veto** mode, only a clear instruction from you closes the veto window. Silence, a status check and a scheduled run leave it open.

### Macros

Type the macro at the **start** of a message. `bdi plan`, `bdi-plan` and `/bdi-llm plan` mean the same thing where the Claude skill is installed. Its single slash command avoids clashes with built-in commands such as `/plan` and `/status`.

| Macro | What it does |
|---|---|
| `bdi boot` | Find the campaign, check continuity and permissions, reconcile interrupted work and show status. |
| `bdi init [campaign-name]` | Create a new campaign with its own identity. |
| `bdi perceive [target]` | Read a file, URL or pasted text. Record facts, sources and probes. |
| `bdi perceive recheck [scope]` | Recheck relevant evidence within the authorised scope. |
| `bdi deliberate [goals]` | Weigh the open goals. In Propose, recommend one for your approval. |
| `bdi deliberate!` | Let the agent choose once under Auto rules. Existing commitments, vetoes and plan approvals still apply. |
| `agreed [Dn]` | Approve the pending card or plan. Use an option ID only on a card. |
| `bdi plan` | Break the current intention into Action, Verify and Bank steps. |
| `bdi step` or `next` | Attempt one eligible operation, show the evidence and stop. |
| `bdi run [n]` | In Batch or Verified, attempt up to the permitted limit. Include retries in the count. |
| `bdi verify [scope] [fresh]` | Check the result. Add `fresh` for an independent review. |
| `bdi reconsider [error]` | Record a failure, assess its effects and repair the plan within scope. |
| `bdi checkpoint [name]` | Save state and evidence, including pending work. A Git commit, tag or push needs explicit authority. |
| `bdi park [item] [reason]` | Defer a goal, flag or intention and record when to revisit it. See [Part II](#learning-commands) for lessons. |
| `bdi status` | Show progress, pending approvals, outstanding checks and remaining allowance. |
| `bdi mode` | Show the current settings. |
| `bdi mode [names…]` | Change one or more settings, including `fixed` or `learning`\*. |

\* See [Part II — Learning commands](#learning-commands) for `bdi mode learning` and the other lesson controls.

The defaults are **File · Propose · Manual · Fixed**. Each setting answers a different question.

| Decision | Choices |
|---|---|
| Where does state live? | **File** stores it in the workspace. Chat prints it in the conversation. Audit does both. |
| Who chooses the goal? | **Propose** asks you to ratify it. Auto chooses within authority. Veto gives you a chance to object. |
| How much work can run? | **Manual** allows one operation per request. Batch permits a bounded run. Verified also requires independent review. |
| Can the agent learn reusable methods? | **Fixed** leaves lessons inactive. [Learning](#learning-commands) enables them. |

With an authorised plan and work ready to run, use `bdi mode auto batch`, then `bdi run 5` for up to five attempts. A new campaign's default run allowance is 20. Specify a count for an older campaign with no finite allowance. A later mode change cannot cancel a required review.

See the [macro guide](docs/macros.md) and §§3–4 of the [general protocol](bdi_llm_protocol.md).

---

## Part II. Self-Improving BDI LLM Agents

It's Friday afternoon. The team has fixed the orders export. The regression test passes and everyone is ready to close the ticket. The tech lead has one last question.

> **“When we build the returns export on Monday, how will we catch the same mistake before it gets through code review?”**

The team already has a test for *orders*. What it needs on Monday is the idea behind that test.

That's what **Learning** adds in v0.8.0. The agent can record the method that worked, recognise when a new ticket calls for it and check whether it helped. Everything in Part I still applies. To try it, send `bdi mode learning` before you start the repair. [Compare the modes](#fixed-and-learning-at-a-glance) or go straight to the [Learning commands](#learning-commands).

> **Experimental.** Learning is off unless you turn it on. Its evidence so far comes from simulated trials: one worker per condition, one model family, synthetic jobs and no running Claude Code installation. It has not yet been tested on a real host. Try it on low-stakes work first. The [release notes](docs/release-0.8.0.md) list the known limits.

### Friday — the bug the test missed

Here's what happened earlier that day. An order went into the export with ID `0073`. The CSV contained `73`. The exporter had treated an identifier as a number and dropped the leading zeroes.

“The test passed,” said the engineer.

“What did it check?” asked the tech lead.

**It counted rows.** One order went in and one row came out. That test would pass even if the order ID were completely wrong.

The agent added a regression test that compared the exported ID with the original text. It ran the test against the faulty exporter, fixed the conversion and ran both tests again.

| Check | Before the fix | After the fix |
|---|---|---|
| One order in, one row out | ✅ Pass | ✅ Pass |
| Exported ID exactly matches `0073` | ❌ Got `73` | ✅ Got `0073` |

Both modes can deliver this fix. With Learning enabled, the agent also links the failure and the verified correction to a proposed lesson. The tech lead can read it in three lines.

> **When** — A feature moves identifiers between systems and every character matters.
>
> **Do** — Include a test case with a leading zero and preserve the identifier as text.
>
> **Check** — Compare the exact value at the destination. A row count alone can miss a damaged ID.

The lesson stays provisional until the verified correction survives review and the work is accepted. Then it becomes eligible for reuse with a score of **2**. We'll call it `M1`.

### One project, many conversations

A campaign can span **100 conversations**. The agent picks up the same project when you restore its checkpoint.

| Term | In plain English | Example |
|---|---|---|
| **Session** | One conversation with the assistant. | Friday's code review. |
| **Campaign** | A project with its own identity, goals and progress across one or more sessions. | Build an online shop's reporting features. |
| **Lesson** | A reusable method supported by evidence. | Test that an export preserves every character in an identifier. |

In the general protocol, each campaign has a unique `campaign_id`. In File mode, its own `BDI_STATE.md` records the goals, beliefs and sources, current intention, plan, execution history and progress. Learning adds the methods and evidence links in `LESSONS`.

1. **Before you finish on Friday**, send `bdi checkpoint orders-review`. Save the resulting state with the working files.
2. **On Monday**, give the new chat the protocol, the checkpoint and the relevant files. Send `bdi boot`, then `bdi status`. Check the campaign ID, current goal and next step against Friday's handover.

A new conversation is a new session. You're still working on the same shop.

### Monday — reuse the lesson in the same project

The team now authorises the returns export. Its specification also requires leading zeroes to survive.

The agent first sketches the plan it would ordinarily use. It already includes a row count. The agent checks that `M1` applies and proposes an exact-value test for return ID `00084`. You approve the plan. The agent runs **both** checks against the first build and confirms that the exported ID is exactly `00084`.

```mermaid
flowchart TD
    F["Friday. 0073 becomes 73"] --> T["Exact ID test fails"]
    T --> R["Fix, verify and accept"]
    R --> M["Lesson M1 starts at 2"]
    M --> P{"Did Monday's original plan<br/>already check an ID with<br/>leading zeroes for an exact<br/>match?"}
    P -->|Yes| N["Keep the test. Score 2"]
    P -->|No| A["Propose a test for 00084"]
    A --> V["Run the approved test"]
    V -->|Checked and accepted| C["Add one point. Score 3"]
```

This is **intra-campaign learning**. Friday's review changed Monday's plan. If the exact-value test was already there, the agent keeps the test and awards no extra credit. That distinction matters when you want to know whether the notebook helped.

**A limit on reuse.** Suppose the source file records the return ID as `"00084"` and the quantity as `"00063"`. The refunds system requires the return ID to remain text and the quantity to become the integer `63`.

An agent that interpreted Friday's lesson as “always preserve leading zeroes” would satisfy the first requirement and fail the second.

The field definition determines whether the learned method applies.

### A new project — decide what carries over

Consider four campaigns.

| Campaign | Overall goal |
|---|---|
| A | Build order and returns reports for an online shop. |
| B | Migrate a warehouse's product catalogue to a new inventory system. |
| C | Develop business requirements for a banking application. |
| D | Develop business requirements for an insurance application. |

In Campaign B, two fields look almost identical. A product code is `00125` and the quantity in stock is `125`. A developer suggests converting every field to text. The tech lead asks, **“Which fields are identifiers, and which ones do we need to add up?”**

The warehouse project starts with `bdi init` over the shop project's state. The shop project used Learning, so by default the new project keeps Learning on and the shop team's eligible lessons come across, each one unconfirmed. The warehouse team can now reuse the shop team's method. It tests that `00125` arrives intact. For the quantity, it checks that adding one unit to `125` gives `126`. This is **cross-campaign learning**. To start clean instead, set `transfer_scope=local` in the shop project's CONFIG before `bdi init`, and nothing is carried.

```mermaid
flowchart TD
    A["A. Online shop"] --> P{"Do lessons carry? Yes unless transfer_scope is local"}
    P -->|No| S["Continue with the ordinary plan"]
    P -->|Yes| E{"Can B verify the source?"}
    E -->|No| H["Set the lesson aside"]
    H --> S
    E -->|Yes| B["B. Check warehouse requirements"]
    B --> I["Product code 00125"]
    B --> Q["Quantity 125"]
    I --> T["Reuse the exact text check"]
    Q --> U["Check that 125 plus 1 is 126"]
```

Three checks govern what the warehouse team can use.

1. **Permission.** Carrying at `bdi init` is the default, and `transfer_scope=local` switches it off. A lesson whose own scope is local stays behind. For any other transfer, the shop must allow export and the warehouse must allow import, and enabling Learning alone grants neither permission. Goals, tasks, private data, assumptions and approvals stay with the original project. A carried lesson gives advice and grants no approval.
2. **Evidence.** Transfer only the permitted method, its original campaign and evidence identifiers, and an authorised summary or reference. If the origin can't be verified, set the lesson aside and continue safe, authorised work.
3. **Applicability.** Check the new requirements, exceptions and actual output. An eligible import starts at **2** in the warehouse. The shop's score of **3** stays in the shop. The warehouse team checks the method on its own data before awarding any credit.

The same idea works in business analysis. Campaign D could reuse Campaign C's method for checking that every requirement has acceptance criteria. The banking project's confidential data, business rules and conclusions stay in Campaign C.

### How the tech lead decides what to keep

Suppose the team later rejects Monday's result. The agent removes the point it awarded for that use. If the method itself caused the failure, it loses one further point. The evidence history explains each change.

| What happened? | What happens to the lesson? |
|---|---|
| The verified correction survives acceptance. | A distinct new method becomes eligible at **2**. |
| The method adds a check or action that runs, passes and survives in a later accepted result. | Add **1** for that method, once per accepted plan. |
| The agent merely suggests the method, repeats an existing check or drops it from the final work. | No credit. Replaying a checkpoint also earns nothing. |
| A credited result is rejected. | Reverse only the linked credit, once. |
| Evidence shows the method contributed to a failure. | Cancel any live credit for that use and deduct **1** for the harm, once. |
| The source evidence becomes unreliable. | Set the lesson aside and review any uses that depended on it. |
| The score reaches zero, or you retire the lesson. | Stop using it. Reactivation requires your explicit review. |

Current requirements always take precedence. A lesson cannot add a new duty, waive a mandatory check or approve a change. For the complete rules, see §3 Axis E, §4.13 and §5.9 of the [general protocol](bdi_llm_protocol.md).

### Fixed and Learning at a glance

| Capability | Fixed (default) | Learning (opt-in) |
|---|:---:|:---:|
| Remember project facts, decisions and evidence | ✅ | ✅ |
| Resume from a checkpoint | ✅ | ✅ |
| Automatically repair a failed step during an authorised Auto run | ✅ | ✅ |
| Avoid repeating an unchanged failed attempt | ✅ | ✅ |
| Keep a regression test in the codebase | ✅ | ✅ |
| Extract a reusable lesson from a verified correction | ❌ | ✅ |
| Consider a relevant lesson when planning a new task | ❌ | ✅ |
| Evaluate whether the method helped | ❌ | ✅ |
| Reduce confidence in a method that caused a failure | ❌ | ✅ |
| Retire an unreliable lesson | ❌ | ✅ |
| Transfer a validated method between authorised campaigns | ❌ | ✅ |
| Expand its own authority or waive an approval | ❌ | ❌ |

**Auto and Learning are independent.** Auto can repair a failed step with Learning off. Learning can record a useful method while you approve every step yourself.

### Learning commands

In the [first session](#your-first-session) from Part I, insert `bdi mode learning` immediately after `bdi init shop-reports`. If you already have a project, resume it with `bdi boot` and change the mode there. The rest of the workflow stays the same.

| Command | What changes |
|---|---|
| `bdi mode` | Show the current settings without changing them. |
| `bdi mode learning` | Enable capture, evaluation and reuse of eligible lessons. The aliases are `e2` and `apprentice`. |
| `bdi status` | Show the active mode and, in Learning, the number of eligible lessons alongside the usual project status. |
| `bdi plan` | Outline the ordinary plan first. Then check whether a relevant lesson would add anything. |
| `bdi checkpoint orders-review` | Save the current state and supporting evidence. A recovery snapshot can preserve a lesson that is still awaiting acceptance. |
| `bdi park M1` | In Learning, retire lesson `M1`. You can add a reason, for example `bdi park M1 The file format has changed`. |
| `bdi mode fixed` | Stop using and updating lessons. Keep the existing records intact. The aliases are `e1` and `still`. |

A campaign with no Learning setting defaults to Fixed. A new campaign started with `bdi init` over a Learning state keeps Learning on unless `transfer_scope` is `local`. In any other new campaign, you enable Learning yourself or through a standing transfer policy you've explicitly authorised. When you re-enable Learning, the agent checks whether earlier evidence still holds. Work done while Learning was off earns no retrospective credit.

### Is the language model itself learning?

The model's neural network weights stay unchanged. Think of the tech lead's code review notebook. In Learning mode, the agent consults it when planning work, checks whether the advice still applies and records what happened. The notebook lives in the campaign state, outside the model.

**How would you know it's helping?** Compare first attempts on similar new tasks in Fixed and Learning modes, with the same requirements and limits. Look for fewer repeated mistakes without any loss of correctness, scope control or approval safeguards. A higher lesson score alone can't establish that improvement.

### Further reading

[Self-Improving BDI LLM Agents](https://www.academia.edu/184512975/Self_Improving_BDI_LLM_Agents) — Umberto Bonollo (2026). Discussion paper, Version 1.0.

How can an agent learn from experience while keeping its commitments? This paper examines the design behind bdi-llm v0.8.0, distinguishes self-improvement from recursive self-improvement and proposes seven checks for evaluating Learning.

---

## Conclusions

**Part I** gives the team a tech lead who asks, “What did we agree to deliver, and how do we know it works?” **Part II** adds a second question, “What should we do differently next time?” On Friday, both modes leave the orders export with a regression test for `0073`. On Monday, Learning can bring the idea behind that test to the returns ticket before the first line of code is written. The team still has to run the test, show the result and meet the same acceptance criteria.

## Check your setup

For the full v0.8.0 protocol, start a fresh test campaign and send each command separately.

```text
bdi mode
bdi mode learning
bdi mode
bdi mode fixed
bdi mode
```

With the standard defaults you should see **Fixed → Learning → Fixed**. The other three settings should stay the same. A v0.6.2 installation supports Fixed only. Check the version in any bundled reference before trying the Learning commands.

The protocol, Claude skill and Copilot BA kit can each be used on their own. Python is only needed for the offline checks. From the repository root, use Python 3.12 and run `python3 -B scripts/smoke.py all`. On Windows use `py -3.12 -B scripts/smoke.py all`. These checks require no API key, package installation or Git history.

The checks cover the version in your checkout. They run offline, so passing them does not show how a live assistant behaves with Learning. See the [smoke test guide](docs/smoke-tests.md), [Claude trial](claude/SmokeTest.md) and [Copilot BA test](copilot/bdi_llm_ba/SmokeTest.md) for checks at each level.

## What's in this repository

```
bdi-llm/
├── bdi_llm_protocol.md          ← the protocol: upload this, or read it
├── docs/macros.md               ← one-page macro cheat-sheet (all assistants)
├── docs/smoke-tests.md          ← smoke tests: quick offline checks and live trials
├── docs/release-0.8.0.md        ← release notes, checks and known limits for v0.8.0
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

### Checking a checkout

With Bash and Python 3.12, run `bash scripts/check-release.sh` from the project root. It checks for drift **before** regenerating the packages, then builds them and runs the offline suite. See the [v0.8.0 release notes](docs/release-0.8.0.md), and the [v0.6.2 migration notes](docs/release-0.6.2.md) for earlier installations.

The protocol is the source of truth. Edit its Markdown and the launcher template as needed. Rebuild with `bash scripts/build-skill.sh`. Edit BA in the seven source files and run `bash scripts/build-ba-kit.sh`. Rebuild both when the protocol changes. Keep the generated reference, launcher and BA Markdown in Git. Attach the generated skill archive separately when authorised to release.

## References

### BDI Agents

- Rao, A. S. & Georgeff, M. P. (1991). Modeling Rational Agents within a BDI-Architecture. *Proceedings of the Second International Conference on Principles of Knowledge Representation and Reasoning (KR'91)*.
- Rao, A. S. & Georgeff, M. P. (1995). BDI Agents: From Theory to Practice. *Proceedings of the First International Conference on Multi-Agent Systems (ICMAS-95)*.
- Georgeff, M. P. & Bonollo, U. (1983). [Procedural Expert Systems](https://ijcai.org/proceedings/1983/0035.pdf). *Proceedings of the Eighth International Joint Conference on Artificial Intelligence (IJCAI 1983)*.
- Georgeff, M. P. & Lansky, A. L. (1987). Reactive Reasoning and Planning. *Proceedings of the Sixth National Conference on Artificial Intelligence (AAAI-87)*.
- Kinny, D. N. & Georgeff, M. P. (1991). Commitment and Effectiveness of Situated Agents. *Proceedings of the Twelfth International Joint Conference on Artificial Intelligence (IJCAI-91)*.

### Self-Improving Agents

- Robol, M. & Giorgini, P. (2026). [Self-Evolving Software Agents: Extended Abstract](https://arxiv.org/abs/2604.27264). *AAMAS 2026*.
- Zhao, A. et al. (2024). [ExpeL: LLM Agents Are Experiential Learners](https://arxiv.org/abs/2308.10144). *AAAI-24*.
- Shinn, N. et al. (2023). [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366). *NeurIPS 2023*.
- Wang, G. et al. (2023). [Voyager: An Open-Ended Embodied Agent with Large Language Models](https://arxiv.org/abs/2305.16291). arXiv:2305.16291.
- Wang, Z. Z., Mao, J., Fried, D. & Neubig, G. (2025). [Agent Workflow Memory](https://arxiv.org/abs/2409.07429). *ICML 2025*.
- Zhang, Q. et al. (2026). [Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models](https://arxiv.org/abs/2510.04618). *ICLR 2026*.
- Bonollo, U. (2026). [Self-Improving BDI LLM Agents](https://www.academia.edu/184512975/Self_Improving_BDI_LLM_Agents). Discussion paper, Version 1.0.

## About the author

Umberto Bonollo is a computer scientist who co-authored the paper "[Procedural Expert Systems](https://ijcai.org/proceedings/1983/0035.pdf)" (IJCAI) with Professor Michael Georgeff while in the Department of Computer Science at Monash University. The paper described expert systems that used procedures that pursue goals while still reacting to new observations, a cited early step towards the Procedural Reasoning System (PRS) and, later, Rao and Georgeff's BDI (Belief–Desire–Intention) AI architecture. bdi-llm brings that BDI architecture to today's LLM agents.

## Contact

- **Bugs and feature requests:** open an [issue](https://github.com/ububon/bdi-llm/issues).
- **Anything else:** message me on [LinkedIn](https://www.linkedin.com/in/umberto-bert-bonollo-2617a14/).

## Licence

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
