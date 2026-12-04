<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- bdi-llm variant: copilot/bdi_llm_ba · variant version 0.1.0 · basis: bdi_llm_protocol.md v0.6.1 -->

# BDI State

`BDI_State_BA.md` · bdi-llm BA 0.1.0 · Last updated: <YYYY-MM-DD>

> **Template note.** This is the blank layout, shipped as `BDI_State_BA_Template.md`. It holds no project state. If a `BDI_State_BA.md` is also loaded, that file is the state and this one only shows the headings and entry formats. Remove this note from a live state file.

## Project Context

- Project: <name>
- Environment: <from the Config>
- Mode: <Manual, Assisted or Auto>
- Tools: <None, Retrieval, or Retrieval plus approved workflows>
- Style: <Strict, Business, Conversational or Workshop>
- Sources in use: <files, sites and people this project draws on>

## Current Mission

- Mission: <what this project is for>
- Success criteria: <how we will know it has worked>
- Out of scope: <non-goals>

## Active Artefact

- Artefact: <name and version>
- Pack: BusinessRequirements
- Status: <Draft, Reviewed or Approved>

## Beliefs

*State: Proposed, Validated, Operational, Challenged, Superseded or Retired. Grounding: G1 to G6. Confidence: High, Medium or Low, read off grounding and verification (`BDI_Core.md`, section 10).*

| ID | State | Grounding | Source | Verification | Confidence | Statement |
|---|---|---|---|---|---|---|

*None yet.*

## Desires

*Category: Goal, Constraint, Success Criterion or Non-Goal. Status: Unmet, Selected (the committed intention), Done, Deferred or Rejected. Only the user adds a desire.*

| ID | Category | Status | Statement | Rests on |
|---|---|---|---|---|

*None yet.*

## Intention

*Exactly one, or None.*

- Intention: None
- Serves desire: —
- Ratified by: —
- Since: —
- Completion criteria: —
- Pending ratification: None

## Plan

*Every step needs an ID, a risk and all three of Action, Verify and Bank (`BDI_Engine.md`, section 4). Step status: To do, Done or Failed.*

| Step | Risk | Status | Action | Verify | Bank |
|---|---|---|---|---|---|

*No plan.*

- Rests on: —
- Held: No

## Verification

*Method: V1 stakeholder, V2 documentary or V3 empirical. Status: Unverified, Verified, Expired or Failed. The agent never fills in Reviewer or Evidence on its own say-so.*

| ID | Verifies | Method | Evidence | Result | Reviewer | Review date | Status |
|---|---|---|---|---|---|---|---|

*None yet.*

## Traceability

*One row per chain. A blank cell is a gap, and `bdi review` reports it.*

| Belief | Business rule | Requirement | User story | Acceptance criteria | Verification record | Evidence |
|---|---|---|---|---|---|---|

*None yet.*

## Risks

*Project risks. This is separate from the risk rating on a plan step. Level: Low, Medium or High.*

| ID | Risk | Level | Response | Owner |
|---|---|---|---|---|

*None yet.*

## Decisions

*Choices the user or a stakeholder has made. A choice still to be made is listed here as Open, never under Open Questions.*

| ID | Decision | Status | Decided by | Date | Rests on |
|---|---|---|---|---|---|

*None yet.*

## Open Questions

*Facts not yet known. Only new evidence settles one. Mark a question Blocking if work cannot safely continue without the answer.*

| ID | Question | Blocking | Who can answer | Raised |
|---|---|---|---|---|

*None yet.*

## Parked

| Item | Parked on | Reason | Revisit when |
|---|---|---|---|

*Nothing parked.*

## Flags

*Things noticed and not acted on. One line each, marked ⚑.*

*No open flags.*

## Change Log

*One numbered line for every command that changes state. The number fixes the order.*

- L-01 · <YYYY-MM-DD> · State created from the template.

## ID Conventions

An ID is never reused, even after its entry is retired or superseded. A new entry takes the next free number.

| Entry | ID |
|---|---|
| Belief | B-01, B-02, … |
| Desire | D-01, D-02, … |
| Plan step | RI-001 reasoning, RTI-001 retrieval, TI-001 tool, AR-001 artefact |
| Verification record | VR-001, VR-002, … |
| Risk | RK-01, RK-02, … |
| Decision | DEC-01, DEC-02, … |
| Open question | OQ-01, OQ-02, … |
| Flag | F-01, F-02, … |
| Change Log line | L-01, L-02, … |

Requirements, user stories, business rules and acceptance criteria take their IDs from the artefact pack.
