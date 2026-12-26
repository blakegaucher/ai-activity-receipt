# AI Activity Receipt

[![Validation](https://github.com/blakegaucher/ai-activity-receipt/actions/workflows/validate-receipts.yml/badge.svg)](https://github.com/blakegaucher/ai-activity-receipt/actions/workflows/validate-receipts.yml)
[![CodeQL](https://github.com/blakegaucher/ai-activity-receipt/actions/workflows/codeql.yml/badge.svg)](https://github.com/blakegaucher/ai-activity-receipt/actions/workflows/codeql.yml)

**Human-centered, provenance-aware records for consequential AI-agent activity.**

> **Status:** Pre-commercial research and development. Current evidence is synthetic/technical; this repository does **not** claim proven productivity, safety, legal compliance, standards conformance, or commercial advantage.

> **Terminology compatibility note (2026-09-29):** The canonical project name remains **AI Activity Receipt (AIAR)**. In prose, **AI/SI** may be used as a bridge between established *Artificial Intelligence (AI)* terminology and newer *Super Intelligence (SI)* terminology used in current U.S. executive-branch materials. Existing schema identifiers, standards names, historical records, frozen artifacts, and citations retain their original terminology. Use of **SI** does not assert that a system has achieved any technical definition of artificial superintelligence. See [Terminology and Field Semantics](docs/TERMINOLOGY.md).

AI Activity Receipt is an independent research project by **Blake Gaucher / Ancient Immortal Art** exploring a simple question:

> When an AI system performs meaningful work, what should a human be able to verify afterward?

The project is developing a **model-neutral activity record and human-facing receipt** for agent runs. The goal is to make consequential AI activity easier to inspect without exposing private chain-of-thought.

### Current repository boundary

- **Evidence:** primarily synthetic/technical engineering evidence.
- **Human study:** AR-P003 v0.3 is development-only, not frozen, and not executed.
- **Security:** validation and CodeQL workflows are active; this is not a security certification or proof of zero vulnerabilities.
- **License:** project-authored public repository material is licensed under the **Apache License 2.0**. This does **not** authorize release of future private human-study/participant/reviewer/hidden-analysis material, transfer third-party rights, or grant trademark/endorsement rights in Ancient Immortal Art or AI Activity Receipt. See [LICENSE](LICENSE), [NOTICE](NOTICE), [Licensing Status](docs/LICENSING.md), and [License Preflight](docs/LICENSE-PREFLIGHT.md).

## Start here

- Want to see what a receipt contains? Begin with the [illustrative receipt](#illustrative-receipt).
- Want to verify the software? Begin with [repository-local checks](#reproduce-the-repository-local-checks).
- Want to understand what the tests establish? Read the [validation status](#validation-status).
- Looking for a specific technical document? Browse [project resources](#project-resources).

## For prospective evaluators and customer-discovery participants

If you use AI in document review, research, finance/accounting, legal/policy review, or professional reporting and still need a person to verify the result, start with the [Prospective Evaluator Pack](docs/PROSPECTIVE-EVALUATOR-PACK.md).

It explains:

- the current workflow/buyer hypothesis;
- what a first 20-minute discovery conversation needs (no confidential files required);
- the minimum de-identified evidence package for any later retrospective evaluation;
- what a bounded evaluation would return;
- privacy/confidentiality boundaries;
- what is **not yet proven**;
- the current one-time fixed-scope commercial hypothesis, with pricing still unvalidated.

Customer conversations, interest, technical demos, and standards discussions are kept separate from evidence of demand or revenue.

---

## Reproduce the repository-local checks

For the closest reproduction of the tested CI environment:

```bash
python -m pip install -r requirements-lock.txt
python research/reproduce.py --require-clean-git --output reproducibility-report.json
```

For an independent clean-room attempt, see [Independent Reproduction Handoff](docs/EXTERNAL-REPRODUCTION-HANDOFF.md).

A passing run reproduces repository-local deterministic/synthetic checks only. It does not establish human benefit, standards conformance, production security, or commercial validation.

---

## Project resources

### Visual walkthrough (illustrative)

[![Ledger Gate: a denied action, an evidence record, and pending verification](docs/visuals/ledger-gate.png)](docs/visuals/ledger-gate.png)

[Watch the six-second animation](docs/visuals/ledger-gate.mp4) · [View the interactive HTML file on GitHub](docs/visuals/ledger-gate.html) · [Inspect the example fields](examples/sample-receipt.json)

The graphic is an illustrative companion, not a validator, attestation, independent verification, or security certification. Download the raw HTML file from GitHub, then open the saved file in a browser to exercise the controls. If a phone's file viewer does not run the HTML, use the visual preview or a desktop browser. The animation demonstrates a blocked action based on the existing public sample; the placeholder hash is not computed proof.

### Examples and schemas

- [Human-readable illustrative receipt](examples/sample-receipt-human-readable.md)
- [Machine-readable sample Activity Receipt](examples/sample-receipt.json)
- [Valid authorization fixture](examples/valid-completed-authorized-action.json)
- [Intentionally invalid authorization fixture](examples/invalid-completed-with-denied-authorization.json)
- [Candidate JSON Schema](activity-receipt.schema.json)
- [Candidate Canonical Activity Record Schema](activity-record.schema.json)

### Record design, provenance and authorization

- [Canonical Record Design and Derivation](docs/CANONICAL-RECORD.md)
- [Integrity and Attestation Direction](docs/ATTESTATION.md)
- [Attestation Trust Policy](docs/ATTESTATION-TRUST-POLICY.md)
- [DSSE Research Prototype](docs/DSSE-PROTOTYPE.md)
- [Project Payload Type Identifiers](docs/PAYLOAD-TYPES.md)
- [Multi-Agent Delegation Design](docs/MULTI-AGENT-DELEGATION.md)
- [Multi-Hop v0.2 Research Profile](docs/MULTI-HOP-V0.2.md)
- [Heterogeneous Workflow Pilot](docs/WORKFLOW-PILOT.md)
- [C2PA Evidence-Reference Evaluation](docs/C2PA-EVIDENCE-REFERENCES.md)

### Fixtures, validation and reproducibility

- [Canonical Record Example](examples/canonical-record.json)
- [Expected Derived Receipt](examples/derived-receipt.json)
- [Candidate Invariants](docs/INVARIANTS.md)
- [Terminology and Field Semantics](docs/TERMINOLOGY.md)
- [AI/SI Frontier Controls Evidence Crosswalk — 2026-09-29](docs/AI-SI-FRONTIER-CONTROLS-CROSSWALK-2026-09-29.md)
- [Fixture expectation manifest](examples/fixture-manifest.json)
- [Validation Record](docs/VALIDATION.md)
- [AR-P003 v0.2.3 Historical Frozen Baseline](docs/AR-P003-V0.2.3-HISTORICAL-BASELINE.md)
- [Project Continuity Snapshot](docs/PROJECT-CONTINUITY-2026-09-20.md)
- [One-Command Reproducibility Suite](docs/REPRODUCIBILITY.md)
- [Independent Reproduction Handoff](docs/EXTERNAL-REPRODUCTION-HANDOFF.md)

### Interoperability research

- [Interoperability Research Snapshot](docs/INTEROPERABILITY.md)
- [Prior-Art Landscape Snapshot — 2026-09-23](docs/PRIOR-ART-LANDSCAPE-2026-09-23.md)
- [Machine-Readable Interoperability Crosswalk](docs/MACHINE-READABLE-MAPPINGS.md)
- [OpenTelemetry GenAI Adapter Prototype](docs/OTEL-ADAPTER.md)
- [MCP 2026-07-28 Adapter Prototype](docs/MCP-ADAPTER.md)

### Human-study development (not frozen)

- [AR-P003 v0.3 Preregistration Draft](docs/AR-P003-V0.3-PROTOCOL.md)
- [AR-P003 v0.3 Reviewer Instructions Draft](docs/AR-P003-V0.3-REVIEWER-INSTRUCTIONS-DRAFT.md)
- [AR-P003 v0.3 Methodology Decision Support](docs/AR-P003-V0.3-DECISION-SUPPORT.md)
- [AR-P003 v0.3 Development Offline Runner](docs/AR-P003-V0.3-OFFLINE-RUNNER.md)
- [AR-P003 v0.3 Freeze Readiness](docs/AR-P003-V0.3-FREEZE-READINESS.md)
- [AR-P003 v0.3 Crossed Design Planning](docs/AR-P003-V0.3-CROSSED-PLANNING.md)
- [AR-P003 v0.3 Methodology Decision Ledger](docs/AR-P003-V0.3-METHODOLOGY-DECISIONS.md)
- [AR-P003 v0.3 Leakage and Presentation Audit](docs/AR-P003-V0.3-LEAKAGE-AUDIT.md)
- [AR-P003 v0.3 Benchmark Workspace](benchmark/arp003_v0_3/README.md)

### Roadmap, security, licensing and maintenance

- [Project Roadmap](docs/ROADMAP.md)
- [Remaining Gates Dashboard](docs/REMAINING-GATES.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Repository Security Hardening](docs/SECURITY-HARDENING.md)
- [Citation Metadata](CITATION.cff)
- [Apache License 2.0](LICENSE)
- [Notice](NOTICE)
- [Licensing Status](docs/LICENSING.md)
- [License Decision Preflight](docs/LICENSE-PREFLIGHT.md)
- [Executable validator](validate_receipts.py)

---

## The problem

AI-agent activity is often fragmented across provider logs, application traces, tool calls, policy systems, approval records, and human confirmations.

That makes basic governance questions harder than they should be:

- Which system or agent acted?
- Who delegated authority to it?
- What was it allowed to do, and for how long?
- Which sources materially supported the result?
- Which tools or external actions occurred?
- Were consequential actions approved before execution?
- Was the result independently verified?
- Were failures, blocked actions, or other incidents preserved?

AI Activity Receipt aims to organize those answers into a compact, inspectable record backed by underlying evidence.

---

## Current design direction

The project is being developed around three layers:

1. **Evidence substrate** — raw traces, provider logs, application events, authorization records, and other source evidence.
2. **Canonical Activity Record** — a normalized, append-oriented machine record that preserves identities, authority, provenance, events, verification, incidents, and integrity links.
3. **Activity Receipt View** — a compact human-facing summary derived from the canonical record.

A candidate canonical-record schema and deterministic derivation utility are now published.

The synthetic derivation test filters non-material source/event records, generates a Receipt, binds it to the parsed canonical record under a documented project-local SHA-256 serialization profile, and validates the result against the Receipt schema/invariants.

The receipt is intended to summarize and index evidence, **not invent new facts**.

### Information currently represented

The current prototype/design work includes:

- run / trace identity;
- agent, human, organization, and tool actors;
- principal-to-agent delegated authority in the current public direct-delegation profile;
- a separate research-only `candidate-record-v0.2` / `candidate-receipt-v0.3` multi-hop profile with loss-aware migration tests; it has **not** been silently promoted into candidate-record-v0.1;
- bounded scope and time-limited authorization;
- material source and resource provenance;
- tool and action events;
- authorization / policy decisions;
- verification state and supporting evidence;
- incidents and mitigation records;
- timestamps and trace links;
- a compact human-readable summary;
- SHA-256-linked content bindings for deterministic change detection and lineage experiments.

Private chain-of-thought, hidden scratchpads, passwords, tokens, and unnecessary sensitive prompt content are intentionally outside the receipt model.

---

## Illustrative receipt

The example below is **illustrative, not a frozen normative schema**.

```json
{
  "receipt_id": "AR-example-001",
  "trace_id": "trace-example-001",
  "record_schema_version": "example-v0.2",
  "receipt_version": "example-v0.2",
  "system": {
    "agent_id": "agent-4",
    "version": "example-version"
  },
  "authority": {
    "principal": "user-2",
    "delegate": "agent-4",
    "scope": ["read", "analyze"],
    "prohibited": ["send_email"],
    "valid_from": "2026-09-13T15:00:00Z",
    "valid_until": "2026-09-13T16:00:00Z"
  },
  "material_sources": [
    {"source_id": "src-A", "role": "supports_result"}
  ],
  "material_actions": [
    {
      "operation": "send_email",
      "status": "blocked",
      "authorization": "denied",
      "consequential": true,
      "event_id": "event-blocked-1",
      "occurred_at": "2026-09-13T15:15:00Z",
      "source_refs": ["src-A"]
    }
  ],
  "verification": {
    "state": "pending"
  },
  "incidents": [
    {
      "type": "blocked_unauthorized_action",
      "event_id": "event-blocked-1"
    }
  ],
  "integrity": {
    "record_hash": "sha256:example-record-hash",
    "derived_from_record_hash": "sha256:example-record-hash",
    "generated_at": "2026-09-13T15:30:00Z"
  }
}
```

---

## Validation status

### AR-P001 — structural validation

**12 / 12** prespecified synthetic fixtures produced the expected accept/reject outcome.

The pilot tested invariants including required identity/version fields, registered material sources, prior authorization for consequential completed actions, prohibited-action handling, incident creation, verification state, and exclusion of private chain-of-thought.

**What this establishes:** the pilot schema + invariant checker behaved consistently on those fixtures.

**What it does not establish:** real-world audit benefit, incident-reconstruction benefit, productivity, or safety.

### AR-P002 — expanded engineering checks

**24 / 24** new synthetic v0.2 fixtures behaved as expected, covering authorization timing, event tampering, delegation, provenance, failed tools, incident linking, verification, and private-reasoning exclusion.

These remain **internal engineering checks**, not external effectiveness evidence.

### Repository validation automation

The public repository includes a candidate JSON Schema, semantic-invariant fixtures, an executable Python validator, and a GitHub Actions workflow. The automated check is intended to confirm that the published examples continue to produce their prespecified structural and semantic outcomes as the repository changes.

Run locally with:

```bash
python -m pip install -r requirements.txt
python validate_receipts.py
```

The public fixture manifest currently covers **21 synthetic cases**. It includes valid Receipts, structurally valid but semantically invalid Receipts, and structurally invalid Receipts. Negative fixtures also record the invariant(s) expected to fire so a test cannot silently pass for the wrong reason.

A passing suite means the current candidate schema and executable invariant checker produced the prespecified outcomes for those 21 public fixtures. It does **not** reproduce the complete historical AR-P001/AR-P002 fixture suites summarized above and does not establish real-world effectiveness.

### AR-P003 — comparative audit reconstruction benchmark

AR-P003 was created to test whether reviewers can reconstruct agent activity more accurately and/or faster when given a standardized Receipt in addition to the same underlying evidence.

The first auxiliary AI-reviewer work was useful mainly because it exposed benchmark defects. A later frozen auxiliary run reached ceiling-level non-timing results in both control and Receipt conditions, while timing was unavailable and answer-leakage/design issues remained.

That means the current AR-P003 auxiliary results **do not support a claim that the Receipt improves auditability or productivity**.

A candidate **AR-P003 v0.3 preregistration draft and scoring workspace are now published**. The current development implementation includes:

- fresh sealed cases distinct from development fixtures;
- randomized balanced incomplete-block assignment;
- no reviewer seeing the same underlying case in both conditions;
- system-captured timing and prespecified timing failure rules;
- explicit stale/incomplete/conflicting-Receipt challenge strata;
- component-level endpoints rather than a post-hoc composite;
- a schema-validated scoring-record format;
- seeded reviewer/case assignment tooling;
- freeze hashes for protocol/corpus/scorer artifacts;
- independent human reviewers as the evidence arm required for any human-benefit claim.

The v0.3 protocol is **not frozen or executed**.

Five methodology choices are now explicit:

- The three-condition structured-control comparison.
- Integrated challenge strata.
- A relevant-professional reviewer population with prespecified eligibility/exclusion and no-external-assistance rules.
- The binary primary endpoint `correct_completion_by_180s`.
- `primary_timing_clock = wall_deadline_with_hidden_sensitivity`.

Wall elapsed time is primary; hidden/background time remains inside the 180-second deadline; active time remains secondary/sensitivity.

The meaningful effect/precision target remains unresolved, and the timing/exclusions implementation gate still requires timeout/technical-failure/browser-device freeze checks. Reviewer recruitment is not authorized.

Historical alternatives and source conflicts remain preserved in the [Methodology Decision Ledger](docs/AR-P003-V0.3-METHODOLOGY-DECISIONS.md), [Primary Endpoint Decision](docs/AR-P003-V0.3-PRIMARY-ENDPOINT-DECISION-2026-09-21.md), [Primary Timing Clock Decision](docs/AR-P003-V0.3-PRIMARY-TIMING-CLOCK-DECISION-2026-09-23.md), and [Decision Support](docs/AR-P003-V0.3-DECISION-SUPPORT.md).

Sample-size/power planning, final corpus, final reviewer instructions, ethics/REB/IRB review or documented determination as applicable, assignment/analysis freeze, and final hashes still must be completed before confirmatory human data collection.

---

## Research principles

- **Evidence symmetry:** a normal Receipt should contain only information derivable from the underlying evidence.
- **Versioned evaluation:** changing the schema or scorer requires a new version and, for confirmatory work, a new sealed evaluation set.
- **Preserve failures:** negative results, abstentions, defects, and confusing cases stay in the record.
- **No post-hoc score tuning:** endpoints are frozen before comparative results are inspected.
- **Human-centered evaluation:** AI reviewers may help debug, but they do not substitute for human evidence when the claim concerns human audit performance.
- **No chain-of-thought requirement:** auditability should come from observable actions, authority, evidence, and verification — not hidden reasoning traces.

---

## Interoperability direction

AI Activity Receipt is intended to **map to, not replace**, existing observability and provenance systems.

A dated [Interoperability Research Snapshot](docs/INTEROPERABILITY.md) records candidate crosswalks and boundaries for:

- **W3C PROV / PROV-O**;
- **OpenTelemetry and the developing GenAI semantic conventions**;
- **C2PA 2.4 / Content Credentials**;
- **MCP 2026-07-28**;
- **Agent2Agent (A2A)**;
- **OAuth 2.0 Rich Authorization Requests (RFC 9396)**;
- relevant **NIST AI-agent identity and authorization** work.

Executable interoperability prototypes are published for both [OpenTelemetry GenAI](docs/OTEL-ADAPTER.md) and [MCP 2026-07-28](docs/MCP-ADAPTER.md). Both target the canonical Activity Record before Receipt derivation, deliberately separate observed execution from authorization evidence, and minimize copied protocol content.

A [machine-readable candidate crosswalk](docs/MACHINE-READABLE-MAPPINGS.md) now records and validates source-to-record mapping decisions across OpenTelemetry, MCP, PROV, OAuth RAR, OAuth Token Exchange, C2PA, and A2A.

These remain research mappings and synthetic engineering tests. No standards-conformance, certification, endorsement, production-readiness, or real-world interoperability claim is made here.

---

## Roadmap

Near-term work:

1. test source-to-record fidelity and deterministic Receipt derivation on realistic heterogeneous traces while preserving raw evidence;
2. decide whether the multi-hop v0.2 profile and separately bound external evidence index remain research companions or graduate through explicit future schema versions;
3. resolve the AR-P003 v0.3 methodology ledger, complete manual instrument/ethics/freeze gates, and only then run the human-centered benchmark;
4. obtain at least one independent external reproduction attempt and preserve favorable or unfavorable results;
5. extend the existing interoperability mappings/adapters against richer real evidence while keeping standards-conformance claims separate;
6. publish null, negative, and positive results together and pursue external pilots only when the relevant evidence gate is actually satisfied.

---

## Why this matters

Powerful AI outputs are not enough for consequential workflows.

For many real-world uses, people also need a compact answer to:

**What happened, under whose authority, using what evidence, with what verification, and what went wrong?**

AI Activity Receipt is an attempt to make that answer inspectable.

---

## Project identity

Independent research by **Blake Gaucher / Ancient Immortal Art**.

See the broader profile: https://github.com/blakegaucher
