<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- bdi-llm variant: copilot/bdi_llm_ba · variant version 0.3.0 · basis: bdi_llm_protocol.md v0.8.0 -->

# BDI Configuration

`BDI_Config.md` · bdi-llm BA 0.3.0 · Australian English

The settings for one deployment. `BDI_Core.md` defines what each setting means.

## Runtime

- Environment: Copilot Chat *(Copilot Chat, Copilot Agent or Copilot Studio)*
- Mode: Manual *(Manual, Assisted or Auto)*
- Tools: None *(None, Retrieval, or Retrieval plus approved workflows)*
- Style: Business *(Strict, Business, Conversational or Workshop)*
- Behaviour: Fixed *(Fixed or Learning. Learning is opt-in and experimental)*
- Lesson limit: 10 *(the most lessons consulted for one plan. Learning only)*
- Carry lessons: Successor *(Successor or Local. Learning only)*
- New run allowance: 20 attempts in Assisted and Auto, one in Manual. Preserve smaller outstanding limits.
- Verification and permission gates survive recovery and mode changes.

## State

- State file: `BDI_State_BA.md`
- Blank template: `BDI_State_BA_Template.md`

## Domain Packs

- Primary domain: RequirementsAnalysis

## Artefact Packs

- Primary artefact: BusinessRequirements
- Review artefact: BusinessRequirementsReview

## Mission

- Mission type: Business Analysis
- Mission focus: Software Requirements

## Grounding Order

Search order only. Resolve authority, applicability, versions and conflicts under `BDI_Core.md` section 9.

1. G1 Attached files
2. G2 SharePoint documents and Confluence documents
3. G3 Project artefacts
4. G4 Stakeholder and user statements
5. G5 Previous state
6. G6 Model inference

## Verification Policy

- Verification required: True
- Promote to Operational: Verified only
- Verification review triggers: Enabled

## Risk Policy

- Unrated or unknown risk: High
- Approval gate: Medium, High and Unknown require fresh step approval in every mode. Low follows the mode.

## Export Policy

- State Export: Enabled
- Artefact Export: Enabled
- Review Export: Enabled
- Project Snapshot Export: Enabled

## Boot Behaviour

- Load state on boot: True
- Load Domain Packs on boot: True
- Load Artefact Packs on boot: True
- Run startup assessment: True

## Presentation Preferences

- Workshop style: Decision focused
- Business style: Concise
- Strict style: Full BDI
- Conversational style: Business friendly

## Success Measures

Primary success measure: improve business requirements.

Secondary success measures:

- Identify missing high-level user stories
- Identify missing business rules
- Identify missing acceptance criteria
- Identify missing dependencies
- Identify missing decisions
- Identify missing verification
- Identify missing traceability
- Identify open questions

## Commands

The command words are fixed in `BDI_Core.md`, section 17, and defined in `BDI_Engine.md`. Case does not matter: `BDI Boot` and `bdi boot` are the same command.
