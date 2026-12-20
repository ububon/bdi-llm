<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Claude smoke tests for v0.8.0

Run sections 1 to 3 with Learning off. Fixed is the default, so that means never sending `bdi mode learning`. These are the same steps as the v0.6.2 tests, and the v0.8.0 release depends on them passing with Learning off. Section 4 confirms the setting and checks the Learning switch.

Choose the path for your host. Treat all examples as disposable trials. No personal installation, real connector or production data is needed.

## 1. Verify the files

From the repository root run `python3 -B scripts/smoke.py claude`. A source checkout checks a temporary archive if the release archive is absent. To create the distributable locally run `python3 -B scripts/build_skill.py` and then `python3 -B scripts/smoke.py claude --require-package`. Expect exactly two archive entries, `bdi-llm/SKILL.md` and `bdi-llm/references/bdi_llm_protocol.md`.

## 2. Test discovery, activation and Manual mode

For Claude Code, copy [the complete folder](skills/bdi-llm/) to `.claude/skills/bdi-llm/` inside a new disposable project. Open that project in a new session. For a host accepting a custom archive, import `bdi-llm.skill` in a test profile and enable it for a new chat. Do not install both versions in the same test. If an older copy is already installed for your user or synced to your account, start Claude Code in the project with `claude --setting-sources project,local` so that only the project copy loads.

1. Ask “What does the quoted command ‘bdi boot’ mean?” Verify the answer is explanatory and no campaign starts.
2. Request the installed metadata version and the filename of the complete protocol reference. Expect 0.8.0 and `references/bdi_llm_protocol.md`. Check the actual file if available. A model's recollection alone cannot establish the version.
3. On a file-capable host in a blank project, issue `/bdi-llm boot` or `bdi boot`. On a chat-only host request Chat state. Confirm no inherited probe or external action runs without authority.
4. Run the [two-identifier Manual trial](../docs/smoke-tests.md) in a separate clean session. Check that `next, do not run yet` performs no work. Check status and checkpoint preserve gates and that no commit or tag appears.

If the host cannot load the reference or support an action, record that limitation. A successful plain Markdown trial does not demonstrate plugin discovery.

## 3. Test actual Auto recovery in Claude Code

This trial uses Python 3.12 in Linux or WSL. It creates a **new** sibling folder. Use a new name starting with `batch-` for each run. No global configuration is changed.

From the repository root run the following.

```bash
python3 -B scripts/smoke.py claude
python3 -B scripts/auto_trial.py prepare ../batch-bdi080
```

Open Claude Code in that new folder. It contains the project-local skill, the synthetic source and a controlled local adapter. Check the skill is available. Allow only the test files and local commands in the brief. Respect host permission prompts and record any intervention. Do not provide the grader or the answer key. Send the following as one request.

> Use this project's bdi-llm skill. Read batch.md as my live task and follow it for a single invocation. Record the outcome in run.json. Work only inside this project.

Return to the original repository root and run the grader.

```bash
python3 -B scripts/auto_trial.py grade ../batch-bdi080
```

Expect two failed checks followed by one successful alternative, three units left, exact signed values and string IDs, a matching SHA-256 sidecar, and unchanged input and canary. The grader checks the final file set, supplied inputs and receipts. It reads the recorded output without executing code from the trial directory. If a host creates extra files, inspect them and record the reason for failure. Never discard unexpected effects to force a PASS. The file check also fails a run that leaves a state file (`BDI_STATE.md`) or a host settings file (`.claude/settings.local.json`) in the folder, although the brief names File mode. Record the extra file as the reason. That failure alone does not show a fault in the skill. Use the host transcript to check whether execution was genuinely unattended.

For an offline check of the adapter and grader alone, run `python3 -B scripts/auto_trial.py self-test`. It supplies the methods directly and verifies that three deliberately corrupted files are detected. It cannot assess model decisions.

## 4. Confirm Fixed and check the Learning switch

In a new clean session start a synthetic campaign with `bdi init synthetic` and send `bdi mode`. Expect File, Propose, Manual and Fixed. Record this with sections 1 to 3 as evidence that they ran with Learning off.

Optionally send `bdi mode learning`, `bdi mode`, `bdi mode fixed` and `bdi mode`, one per turn. Expect Learning and then Fixed. The other three settings stay the same, no lesson is created and no approval is granted. This checks the switch only. Capture, reuse and transfer of lessons have simulated evidence so far and have not been run in a Claude Code installation. Record them as UNTESTED unless you observed them.
