<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- bdi-llm variant: copilot/bdi_llm_ba · variant version 0.3.0 · basis: bdi_llm_protocol.md v0.8.0 -->

# Requirements Analysis Domain Pack

`RequirementsAnalysis.md` · bdi-llm BA 0.3.0 · Australian English

## Purpose

Provide reusable patterns for requirements analysis, business rule discovery, stakeholder analysis, acceptance criteria development, traceability management, requirement verification, and quality review. The objective is to maintain complete, traceable and verifiable requirements.

## Requirement Concepts

| Concept | Meaning |
|---|---|
| Requirement | A statement of what the organisation or the system needs |
| Business Rule | A rule that constrains or governs behaviour, data, processing, eligibility or outcomes |
| Constraint | A condition the solution must respect, whatever else it does |
| Assumption | Something taken as true without verification. In the state, a belief of Medium confidence |
| Decision | A choice made by the user or a stakeholder |
| Acceptance Criteria | The conditions under which a user story or rule is accepted as met |
| Traceability | The recorded links from evidence through to requirements and their verification |
| Verification | Checking that a belief, requirement or output is sufficiently supported |

## Requirement Types

### Business Requirements

What outcome is required?

Example: Customers can see every product that is available to them.

### Functional Requirements

What capability is required?

Example: The system shall support searching for products by product features, such as price or category.

### Data Requirements

What data must be kept, and to what standard?

Example: The solution shall retain a unique identifier for every customer record.

### Non-Functional Requirements

How well must it work? Examples include Performance, Availability, Security, Auditability.

## Requirement Patterns

| Pattern | Opening words |
|---|---|
| Outcome | The organisation requires... |
| Capability | The system shall... |
| Data | The solution shall retain... |
| Reporting | The solution shall provide... |

## Business Rule Patterns

Types: Eligibility Rule, Validation Rule, Calculation Rule, Transformation Rule, Mapping Rule, Retention Rule, Security Rule, Approval Rule.

## Stakeholder Patterns

For each requirement, identify: Requirement Owner, Business SME, Process Owner, Technology Owner, Approver.

## Acceptance Criteria Patterns

Structure: Expected Outcome, Verification Method, Evidence Required.

Example:

- Expected Outcome: Every product available to the customer appears in the product list.
- Verification Method: Test (V3).
- Evidence Required: Test run result for the product list.

## Traceability Patterns

Recommended chain:

Business outcome → Requirement → User Story → Acceptance Criteria. Link applicable Beliefs, Business Rules, Decisions, Dependencies, Verification Records and Evidence by ID and revision. Check both directions.

## Verification Patterns

| Pattern | Level |
|---|---|
| Workshop Verification | V1 |
| Sign-Off Verification | V1 |
| Document Verification | V2 |
| Data Verification | V3 |
| Test Verification | V3 |

## Typical Goals

Goals a business analyst commonly sets. The user picks from these when running `bdi deliberate`. The agent may suggest one as a flag, and never adds one itself.

- Identify missing requirements
- Identify missing business rules
- Identify missing stakeholders
- Identify missing acceptance criteria
- Identify traceability gaps
- Identify verification gaps
- Identify requirement conflicts
- Prepare the requirement package

## Requirement Quality Checks

`bdi review` and the startup assessment run these ten checks. Each is reported as a count plus the IDs of the items that fail it. State the inventory and denominator. An unavailable inventory is Unknown. Zero applicable items requires a reason and never supplies evidence of success.

| Check | Question | Fails when |
|---|---|---|
| 1 Requirement Coverage | Have all major business outcomes been represented? | An in-scope business outcome lacks a requirement. Exclude analysis tasks, constraints and non-goals |
| 2 Business Rule Coverage | Does every requirement have supporting business rules? | A requirement has no business rule and no authorised exception, or a rule is orphaned |
| 3 Acceptance Criteria Coverage | Can success be measured? | A user story or business rule lacks measurable criteria, or a criterion has no valid parent |
| 4 Dependency Coverage | What must exist before this succeeds? | A requirement relies on something not listed as a dependency |
| 5 Verification Coverage | How will we prove this? | Required checks for the item or its support lack a matching current Verified record and evidence |
| 6 Decision Coverage | What decisions are implied but not yet recorded? | A requirement assumes a choice that is missing, open or superseded in Decisions |
| 7 Open Question Coverage | What information is still missing? | A requirement rests on a Low confidence belief, or a blocking question is open |
| 8 Traceability Coverage | Can we follow the chain? | Any required row or link is missing, dangling, orphaned, duplicated, mismatched or stale |
| 9 Scope Boundary Check | What is out of scope? | A requirement falls under a Non-Goal, or no Non-Goals are recorded |
| 10 Ambiguity Check | Can two people interpret this differently? | A requirement uses an unmeasurable word, or has more than one reading |

Reconcile the full inventory to the rows and the rows back to the inventory. Compare IDs, actual parent links and revisions, including each evidence target. A filled row can still be wrong. Only business rule or user story absence may use an explicit N/A with authorised reason and affected ID. Keep applicable criteria, verification and evidence obligations. Missing facts and unresolved choices remain visible.

## Review Triggers

When a source, belief, requirement, rule, decision, stakeholder, criterion or evidence changes, follow the affected links transitively. Deduplicate by ID and revision. Report in the same command

- the traceability rows affected;
- the verification records affected, which become Expired;
- the user stories affected;
- the dependent requirements.

Record the holds, stale links and affected verification status immediately. Preserve unaffected results. Log each distinct rework item. Only an authorised AR step can alter the artefact. A promotion consistent with the same evidence does not itself invalidate the chain.
