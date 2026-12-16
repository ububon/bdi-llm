<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- bdi-llm variant: copilot/bdi_llm_ba · variant version 0.3.0 · basis: bdi_llm_protocol.md v0.8.0 -->

# Business Requirements

`BusinessRequirements.md` · bdi-llm BA 0.3.0 · Australian English

The layout of the primary artefact: a Business Requirements document for a software application. It holds high-level requirements, the user stories that deliver them, the business rules that govern them, and the acceptance criteria that prove them. The agent creates and changes it only through artefact steps (`AR-nnn`) in a committed plan under the Engine dispatch gates.

## Writing Rules

1. **One statement per item.** Each requirement, story, rule and criterion says one thing. Requirements use the opening words in the domain pack's Requirement Patterns.
2. **Everything cites its support.** Every requirement and business rule names the beliefs it rests on (`B-nn`).
3. **Confidence carries through.** An item resting on a Medium confidence belief is marked Assumption. An item that would rest on a Low confidence belief is not written: it becomes an Open Question.
4. **Complete chains.** Every requirement has at least one user story, or an authorised recorded reason why not. Every user story has at least one acceptance criterion. Every business rule applies to at least one requirement or user story.
5. **Measurable criteria.** An acceptance criterion states an outcome that a named method can check. Words such as "fast", "easy" or "appropriate" need a measure.
6. **Versions.** Status is Draft, Reviewed or Approved. An Approved version is never overwritten: a change produces a new version.
7. **Approval.** A changed version starts as Draft with new revision and trace links. Preserve prior text and sign-off. Reviewed requires an actual review. Approved or Agreed requires an authorised decision for the exact item and revision. A task result, plan assent or quality check alone cannot supply it.
8. **Scope.** Internal reversible drafting can be Low. Reassess use in decisions, changes to shared documents and publication separately. Carry evidence and source revisions. Label Medium assumptions and block unsupported claims.

## ID Conventions

An ID is never reused. A new item takes the next free number.

| Item | ID |
|---|---|
| Requirement | REQ-01, REQ-02, … |
| User story | US-01, US-02, … |
| Business rule | BR-01, BR-02, … |
| Acceptance criterion | AC-01, AC-02, … |
| Dependency | DEP-01, DEP-02, … |

## Document Layout

### 1. Document Control

Artefact name, version, status, Requirement Owner, Approver, and the date of the last change.

### 2. Business Context and Objectives

Why the work is being done and the outcomes the organisation wants. Each objective maps to a Goal in the state's Desires.

### 3. Scope

In scope and out of scope. Out of scope items map to Non-Goals in the state's Desires.

### 4. Stakeholders

For the artefact, and for each requirement where it differs: Requirement Owner, Business SME, Process Owner, Technology Owner, Approver.

### 5. High-Level Requirements

*Type: Business, Functional, Data or Non-Functional. Priority: Must, Should, Could or Won't. Status: Proposed, Agreed or Withdrawn.*

| ID | Type | Statement | Priority | Owner | Rests on | Status |
|---|---|---|---|---|---|---|

### 6. User Stories

*Written as: As a <role>, I want <capability>, so that <benefit>.*

| ID | Requirement | Story | Priority |
|---|---|---|---|

### 7. Business Rules

*Type: one of the Business Rule Patterns in the domain pack.*

| ID | Type | Statement | Applies to | Rests on |
|---|---|---|---|---|

### 8. Acceptance Criteria

*Verification method: V1 stakeholder, V2 documentary or V3 empirical.*

| ID | For | Expected outcome | Verification method | Evidence required |
|---|---|---|---|---|

### 9. Dependencies

| ID | What must exist | Needed by | Owner |
|---|---|---|---|

### 10. Assumptions

The Medium confidence beliefs this version rests on, by ID, each with the verification that would settle it.

### 11. Decisions and Open Questions

By reference to the state: the Decisions (`DEC-nn`) this version relies on, and the Open Questions (`OQ-nn`) still outstanding against it. They are not copied here.

### 12. Traceability

By reference to the state's Traceability table, which holds one row per chain from belief to evidence. Check missing rows, orphan links and approved exceptions under the domain pack.
