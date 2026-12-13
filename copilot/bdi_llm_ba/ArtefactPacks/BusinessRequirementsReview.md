<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- bdi-llm variant: copilot/bdi_llm_ba · variant version 0.2.0 · basis: bdi_llm_protocol.md v0.6.2 -->

# Business Requirements Review

`BusinessRequirementsReview.md` · bdi-llm BA 0.2.0 · Australian English

The layout of the review that `bdi review` produces for a Business Requirements artefact. The review is read-only: every gap it finds becomes a flag, an Open Question or an open Decision, and nothing in the artefact is changed. Each section reports counts and names the items by ID. The check numbers refer to the Requirement Quality Checks in the domain pack.

## Executive Summary

Provide a high-level summary of the review findings, overall coverage, key gaps, and risk assessment. State how many requirements rest on High, Medium and Low confidence beliefs. Give the reviewed revision, included and missing inputs, counts and denominators. Identify blockers, affected items and independent work that can proceed. Separate task completion, evidence status and artefact approval.

## Coverage Review

Assess whether all major business outcomes are covered by the business requirements. (Check 1)

## Business Rule Review

Identify coverage, completeness, and clarity of business rules for each requirement and high-level user story. (Check 2)

## Acceptance Criteria Review

Assess whether acceptance criteria are defined for all high-level user stories and business rules, and whether they are measurable. (Check 3)

## Dependency Review

List what must exist before each requirement can succeed, and any dependency that is relied on but not recorded. (Check 4)

## Verification Review

Assess whether appropriate verification methods, records, and evidence are identified for each requirement and business rule. List records that are Unverified, Expired or Failed. (Check 5) Match each objective, method, result, item revision and evidence revision. Report absent records too.

## Decision Review

Identify decisions implied but not yet captured, and confirm whether all critical decisions are recorded as decision records. (Check 6)

## Open Question Review

List outstanding questions that need answers to clarify scope, rules, or implementation details. Mark the blocking ones. (Check 7)

## Traceability Review

Evaluate the traceability chain from beliefs through business rules, requirements, high-level user stories, acceptance criteria, verification, and evidence. Identify any gaps. (Check 8) Reconcile both directions to the inventory, including whole missing rows, dangling IDs, wrong parents, expired support and exceptions without authority.

## Scope and Ambiguity Review

Identify requirements that fall outside the recorded scope, and requirements that two people could read differently. (Checks 9 and 10)

## Risk Review

Identify and classify risks related to scope, business rules, data quality, integration with other systems, and stakeholder dependencies.

## Recommendations

Provide actionable recommendations to address identified gaps, missing rules, decisions, verifications, or traceability issues. Each recommendation names the goal the user could add to Desires to act on it.

## Review Outcome

Summarise the status of the review (for example complete or partial), next steps, and any actions required by stakeholders. A completed review may report defects. It never grants sign-off or permission to edit.
