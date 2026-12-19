<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# bdi-llm for Claude

There are three ways to run the BDI loop with Claude. All three use the same macros (see [`../docs/macros.md`](../docs/macros.md)).

## Check your install

Use the generated local folder `claude/skills/bdi-llm/` or its archive `dist/bdi-llm.skill`. Run `bash scripts/check-release.sh` at the repository root before testing. The launcher and complete reference must travel together. Check the installed version is **0.8.0** and the reference matches the local protocol.

A live campaign starts on explicit request. A state file alone does not activate the launcher. New campaigns default to File, Propose, Manual and Fixed. Learning is opt-in and experimental: `bdi mode learning` turns it on and `bdi mode fixed` turns it off. Its evidence so far is simulated and it has not been tested in a running Claude Code installation. Use `bdi mode auto batch` followed by a valid bounded `bdi run 3` on an authorised plan to test unattended recovery in a disposable workspace. Checkpointing records state. Commits, tags and pushes each need explicit authority. See the [host checks and known limits](../docs/release-0.8.0.md).

## 1. Claude Code

Tell Claude Code:

> *"Install bdi-llm from https://github.com/ububon/bdi-llm into this project."*

It copies [`skills/bdi-llm/`](https://github.com/ububon/bdi-llm/tree/main/claude/skills/bdi-llm) into your project's `.claude/skills/`. Or copy that folder yourself: into `.claude/skills/` for one project, or `~/.claude/skills/` for all your projects. Either way you get the `/bdi-llm` command.

To update, copy the folder again (or ask Claude Code to).

**One-line install, also for other coding agents.** The open [`skills`](https://skills.sh) CLI installs the same skill folder for Claude Code, and for GitHub Copilot, Cursor, Codex and other agents that read `SKILL.md`:

```
npx skills add ububon/bdi-llm
```

**In VS Code:** the Claude Code chat panel offers only some of the installed skills and commands. If `/bdi-llm` doesn't appear there, run `claude` in VS Code's integrated terminal instead. Typing `bdi <macro>` works either way.

## 2. Claude (web, desktop and mobile apps), as a skill

Download `bdi-llm.skill` from the [latest release](https://github.com/ububon/bdi-llm/releases/latest) and upload it to Claude as a custom skill. The rules then travel with you to every chat; you only bring your `BDI_STATE.md`.

## 3. Any Claude chat, no install

Upload [`bdi_llm_protocol.md`](../bdi_llm_protocol.md) to the chat and say `bdi boot`.

## Your first session

```
bdi boot                ← Claude finds (or offers to create) BDI_STATE.md and shows its status
bdi init my-task        ← start a fresh campaign
bdi deliberate <goals>  ← register your goals; Claude proposes one to commit to
agreed                  ← your tick is the signature
bdi plan                ← Claude lays out checked steps
next                    ← approves the plan and runs one step, with evidence; repeat
```

In Propose mode (the default), `agreed`, "yes" or "go ahead" accepts the recommendation, and `agreed D-02` picks another option on the card. If your reply is unclear, Claude asks rather than guesses.

Keep the state snapshot (`BDI_STATE_<name>.md`) that each `bdi checkpoint` hands back: it is the memory you bring to your next session.

Questions or feedback? See [Contact](https://github.com/ububon/bdi-llm#contact).
