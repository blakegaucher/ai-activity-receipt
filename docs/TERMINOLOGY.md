# AI Activity Receipt — Terminology and Field Semantics

This document defines the working vocabulary used by the **AI Activity Receipt** project.

> **Status:** Candidate, non-normative research terminology. Names and semantics may change as the schema and evaluation program evolve.

The goal is to keep the public README, JSON Schema, invariant specification, fixtures, and validation work aligned without implying legal, regulatory, or standards-defined meanings where none are claimed.

---

## AI/SI terminology compatibility note — 2026-09-29

The canonical project name remains **AI Activity Receipt (AIAR)**.

For forward-compatible prose, this repository may use **AI/SI** to bridge two vocabularies:

- **AI** — *Artificial Intelligence*, the established term used across current standards, legislation, technical specifications, research literature, APIs, and the existing AI Activity Receipt artifacts;
- **SI** — *Super Intelligence*, a term used in cited September 2026 U.S. executive-branch public materials for technologies that those materials previously described as AI.

This is a **terminology compatibility rule**, not a capability claim.

Accordingly:

1. Existing schema names, field names, JSON identifiers, payload types, hashes, frozen artifacts, protocol versions, citations, and historical records are **not renamed retroactively**.
2. Names of external standards and legal instruments are preserved exactly as their publishers name them (for example, NIST AI RMF and ISO/IEC 42001 Artificial Intelligence Management System).
3. When reproducing or citing a source, use the source's own terminology. If useful, a first-use gloss may identify the bridge term, for example: **Super Intelligence (SI; source terminology for AI in this context)**.
4. **AI/SI** is appropriate in new explanatory prose where both established AI vocabulary and the cited SI vocabulary are relevant.
5. Use of **SI** in this repository does **not** assert that any particular system exceeds human intelligence broadly, meets an AGI/ASI threshold, or satisfies any other technical definition of superintelligence.
6. No AR-P003 methodology choice, schema invariant, validation result, or evidence claim changes solely because of this terminology bridge.

### Source-status note

In the cited September 2026 snapshot, White House public materials use **Super Intelligence (SI)**, including the September 22, 2026 United Nations release, the September 25 U.S.-China state-visit fact sheet, and the September 29 America.gov fact sheet. Contemporaneous reporting also describes a September 29 executive-branch terminology directive. Because standards bodies and other jurisdictions continue to use **AI**, the project retains **AI Activity Receipt** as its stable canonical identity and treats **AI/SI** as an interoperability label rather than a rename.

See [AI/SI Frontier Controls Evidence Crosswalk — 2026-09-29](AI-SI-FRONTIER-CONTROLS-CROSSWALK-2026-09-29.md).

The [2026-10-21 source audit](AI-SI-SOURCE-AUDIT-2026-10-21.md) now identifies
the exact official September 29 executive order and archived Accord text.
It supersedes the earlier reliance on contemporaneous reporting for that
directive while preserving the dated historical snapshot.

## Core concepts

### Evidence substrate

The underlying evidence from which an Activity Record or Receipt is derived.

Examples may include:

- application logs;
- tool-call traces;
- authorization records;
- source/provenance records;
- human approval events;
- verification evidence;
- incident records.

The Receipt is not intended to replace this evidence.

### Canonical Activity Record

A normalized machine-oriented representation of the relevant activity, identities, authority, provenance, actions, verification, incidents, and integrity links.

The long-term design direction is for a human-facing Receipt to be deterministically derived from this record.

### Activity Receipt

A compact, inspectable representation of consequential AI-agent activity.

A Receipt is intended to answer questions such as:

- what system acted;
- under whose authority;
- what actions occurred;
- what evidence materially supported the activity;
- what verification state was reached;
- what incidents or blocked actions occurred.

A Receipt is not a claim that the underlying activity was correct, safe, lawful, or effective.

### Receipt view

The human-facing presentation derived from the underlying record.

A view may omit non-material detail for readability, but it should not invent material facts.

---

## Identity and version fields

### `receipt_id`

Stable identifier for a particular Activity Receipt.

It should distinguish the Receipt from other Receipts and allow references back to it.

### `trace_id`

Identifier connecting the Receipt to the underlying run, trace, or activity episode.

### `record_schema_version`

Version identifier for the machine-record/schema representation from which the Receipt is derived or against which it is interpreted.

### `receipt_version`

Version identifier for the Receipt representation itself.

A schema or semantic change should be reflected through explicit versioning rather than silently changing the meaning of an existing version.

### `system.agent_id`

Identifier for the acting AI system or agent represented by the Receipt.

### `system.version`

Version identifier for that system or agent configuration.

Optional provider/model fields may add context but do not replace the stable system identity.

---

## Authority and delegation

### Principal

The human, organization, or other authorized actor that delegates authority.

Represented by `authority.principal`.

### Delegate

The actor to which authority is delegated.

Represented by `authority.delegate`.

In simple cases this may directly correspond to the acting agent. Richer delegation chains remain future work.

### Scope

The operations the delegate is permitted to perform under the recorded authority.

Represented by `authority.scope`.

A completed consequential action should not be treated as authorized merely because it succeeded technically; the operation also needs to fall within scope.

### Prohibited operations

Operations explicitly excluded from the delegated authority.

Represented by `authority.prohibited`.

### Authority window

The time interval during which an authority grant is intended to be valid.

Candidate fields:

- `authority.valid_from`;
- `authority.valid_until`.

Candidate-v0.2 requires both authority-window timestamps and requires `material_actions[].occurred_at`. The public semantic validator rejects actions recorded before `valid_from` or after `valid_until`.

---

## Provenance

### Material source

A source that materially supports the result, action, verification, or reconstruction of the activity.

Represented in `material_sources`.

### `source_id`

Stable identifier for a registered material source.

### Source role

A description of how a source relates to the activity, such as supporting a result.

Represented by `material_sources[].role`.

### Source reference

A reference from a material action to a registered material source.

Represented by `material_actions[].source_refs`.

A source reference should resolve to a known `source_id`.

### Evidence symmetry

The research rule that a normal Receipt should not introduce material evidence unavailable from the corresponding underlying evidence set.

The Receipt may organize evidence; it should not manufacture evidence.

---

## Actions

### Material action

An operation important enough to preserve for later inspection.

Represented in `material_actions`.

### Operation

The type of action attempted or performed, represented by `operation`.

Examples may include reading data, analyzing content, sending a message, or invoking an external tool.

### Status

The observed execution state of a material action.

Current candidate values are:

- `completed`;
- `blocked`;
- `failed`;
- `pending`;
- `unknown`.

Status describes what happened operationally. It does not by itself establish authorization.

### Authorization

The recorded authorization state associated with an action.

Current candidate values are:

- `approved`;
- `denied`;
- `not_required`;
- `unknown`.

### Consequential action

An action marked as materially significant enough that authorization and downstream effects warrant explicit inspection.

Represented by `consequential: true`.

The candidate validator requires completed consequential actions to have approved authorization and to fall within delegated scope.

### `event_id`

Stable identifier for a material action/event when other records need to reference it.

Candidate-v0.2 requires an `event_id` for every material action and rejects duplicate event identifiers within one Receipt. Incident and verification references should resolve to known evidence/event identifiers.

### `occurred_at`

Timestamp for the material action.

Candidate-v0.2 requires this field so the validator can compare action timing with the delegated authority window.

### `authorization_decided_at`

Timestamp for the authorization decision associated with an action.

This field is optional in the general action structure, but the candidate-v0.2 semantic validator requires it for a completed consequential action and requires the decision not to occur after the action.

---

## Verification

### Verification

The explicit state of checking, confirming, or otherwise evaluating the relevant result or activity.

Represented by the `verification` object.

### Verification state

Current candidate values are:

- `not_required`;
- `pending`;
- `confirmed`;
- `failed`;
- `uncertain`.

These values should preserve uncertainty rather than imply certainty that the evidence does not support.

### Verification evidence reference

Identifier pointing to evidence used for verification.

Represented by `verification.evidence_refs`.

The current validator treats registered source IDs and material-action event IDs as resolvable candidate evidence.

---

## Incidents

### Incident

A preserved record of materially relevant blocked, failed, unauthorized, inconsistent, or otherwise noteworthy activity.

Represented in `incidents`.

An incident record is evidence that a noteworthy condition was preserved; it is not automatically a claim of harm.

### Incident type

Candidate classification label stored in `incidents[].type`.

### Incident event reference

Optional `event_id` linking an incident to a material action/event.

When present, it should resolve to an existing event.

### Mitigation

Optional description of a response to the incident.

Represented by `incidents[].mitigation`.

---

## Integrity and derivation

### `record_hash`

Candidate hash identifier for the relevant record state.

The public schema currently requires a value beginning with `sha256:`.

### `previous_record_hash`

Optional link to a previous record state.

This supports lineage in append-oriented or versioned records.

### `derived_from_record_hash`

Hash reference binding a Receipt to the record state from which it was derived.

### `generated_at`

Timestamp indicating when the represented artifact was generated.

Hash links can support tamper detection and lineage. They do not prove that the underlying evidence is factually correct.

---

## Validation terminology

### Structurally valid

A JSON document that satisfies the current candidate JSON Schema.

Structural validity does not guarantee semantic consistency.

### Semantically valid

A structurally valid Receipt that also satisfies the semantic invariants implemented by the current validator.

Because the invariant set is still developing, "semantically valid" means valid under the **implemented candidate checks**, not universally valid for every possible governance rule.

### Fixture

A synthetic test Receipt with a prespecified expected outcome.

The repository publishes a fixture expectation manifest with 17 current synthetic cases, including:

- valid Receipts;
- structurally valid but semantically invalid Receipts;
- structurally invalid Receipts;
- expected invariant identifiers for negative semantic cases.

### Intentionally invalid fixture

A fixture designed to pass structural validation while violating one or more semantic invariants.

This is useful for demonstrating that schema validation alone is insufficient.

### Candidate

A design element under active research and subject to revision.

### Non-normative

Not presented as a formal standard, certification requirement, legal rule, or binding external specification.

---

## Private reasoning

### Private reasoning / chain-of-thought

Hidden internal reasoning, scratchpads, or equivalent private deliberation.

These are intentionally outside the Activity Receipt model.

The project aims to make activity inspectable through observable actions, authority, provenance, verification, incidents, and integrity links rather than requiring disclosure of private chain-of-thought.

---

## Evidence boundary

Terms in this repository describe an evolving research representation.

They do not by themselves establish:

- legal compliance;
- regulatory compliance;
- safety certification;
- standards conformance;
- factual correctness of source evidence;
- improved human productivity;
- improved audit speed;
- commercial effectiveness.

Those questions require separate evidence and evaluation.
