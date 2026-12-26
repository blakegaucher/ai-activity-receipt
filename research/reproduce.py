#!/usr/bin/env python3
"""One-command reproducibility runner for the public research repository.

Runs the repository's deterministic/synthetic validation and research checks in
a fixed order, then emits a machine-readable report with SHA-256 hashes for the
executed scripts/schemas/protocol artifacts.

This is a reproducibility convenience layer. It does not upgrade synthetic or
engineering evidence into human-study, standards-conformance, production, or
real-world claims.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SUITE_VERSION = "ai-activity-receipt-repro-v0.24"

CHECKS: list[dict[str, Any]] = [
    {
        "id": "receipt-fixtures",
        "argv": ["validate_receipts.py"],
        "artifacts": [
            "validate_receipts.py",
            "activity-receipt.schema.json",
        ],
    },
    {
        "id": "canonical-record-derivation",
        "argv": ["derive_receipt.py", "--self-test"],
        "artifacts": [
            "derive_receipt.py",
            "activity-record.schema.json",
            "activity-receipt.schema.json",
            "examples/canonical-record.json",
            "examples/derived-receipt.json",
        ],
    },
    {
        "id": "otel-genai-adapter",
        "argv": ["adapters/otel_genai.py", "--self-test"],
        "artifacts": [
            "adapters/otel_genai.py",
            "examples/otel-genai-traces.json",
            "examples/otel-adapter-context.json",
        ],
    },
    {
        "id": "mcp-2026-adapter",
        "argv": ["adapters/mcp_2026.py", "--self-test"],
        "artifacts": [
            "adapters/mcp_2026.py",
            "examples/mcp-2026-capture.json",
            "examples/mcp-adapter-context.json",
        ],
    },
    {
        "id": "cross-adapter-parity",
        "argv": ["adapters/cross_adapter_parity.py"],
        "artifacts": ["adapters/cross_adapter_parity.py"],
    },
    {
        "id": "interoperability-mappings",
        "argv": ["mappings/validate_mappings.py"],
        "artifacts": [
            "mappings/validate_mappings.py",
            "mappings/interoperability-v0.1.json",
            "mappings/interoperability-map.schema.json",
        ],
    },
    {
        "id": "delegation-chain-prototype",
        "argv": ["research/delegation_chain.py", "--self-test"],
        "artifacts": [
            "research/delegation_chain.py",
            "research/delegation-chain.schema.json",
            "research/delegation-chain-example.json",
        ],
    },
    {
        "id": "multi-hop-v0.2",
        "argv": ["research/multi_hop_v02.py"],
        "artifacts": [
            "research/multi_hop_v02.py",
            "research/candidate-record-v0.2.schema.json",
            "research/candidate-receipt-v0.3.schema.json",
            "research/candidate-record-v0.2.example.json",
        ],
    },
    {
        "id": "continuity-guard",
        "argv": ["research/validate_continuity_state.py"],
        "artifacts": [
            "research/validate_continuity_state.py",
            "research/project-continuity-state.json",
            "docs/PROJECT-CONTINUITY-2026-09-21-AR-P003-REVIEWER-POPULATION.md",
            "docs/PROJECT-CONTINUITY-2026-09-20-SECURITY.md",
            "docs/AR-P003-V0.2.3-HISTORICAL-BASELINE.md",
        ],
    },
    {
        "id": "repository-security-smoke",
        "argv": ["research/security_smoke_test.py"],
        "artifacts": [
            "research/security_smoke_test.py",
            ".github/dependabot.yml",
            ".github/CODEOWNERS",
            ".github/workflows/validate-receipts.yml",
            "SECURITY.md",
            "docs/SECURITY-HARDENING.md",
            "benchmark/arp003_v0_3/offline_runner.html",
            "benchmark/arp003_v0_3/runner-bundle.schema.json",
            "benchmark/arp003_v0_3/runner-response.schema.json",
            "benchmark/arp003_v0_3/runner-analysis.schema.json",
        ],
    },
    {
        "id": "license-preflight-inventory",
        "argv": ["research/validate_third_party_inventory.py"],
        "artifacts": [
            "research/validate_third_party_inventory.py",
            "research/third-party-inventory.json",
            "docs/LICENSE-PREFLIGHT.md",
            "docs/LICENSING.md",
            "LICENSE",
            "NOTICE",
            "requirements.txt",
            "requirements-lock.txt",
            "pyproject.toml",
            "requirements-pilot-ci.txt",
            "research/test_third_party_inventory.py",
            ".github/workflows/readonly-pilot.yml",
            ".github/workflows/validate-receipts.yml",
            ".github/workflows/codeql.yml",
        ],
    },
    {
        "id": "markdown-link-integrity",
        "argv": ["research/validate_markdown_links.py"],
        "artifacts": [
            "research/validate_markdown_links.py",
            "README.md",
            "docs/ROADMAP.md",
            "docs/VALIDATION.md",
        ],
    },
    {
        "id": "repository-json-integrity",
        "argv": ["research/validate_repository_json.py"],
        "artifacts": [
            "research/validate_repository_json.py",
            "activity-record.schema.json",
            "activity-receipt.schema.json",
            "research/project-continuity-state.json",
        ],
    },
    {
        "id": "heterogeneous-workflow-pilot",
        "argv": ["research/workflow_pilot.py"],
        "artifacts": [
            "research/workflow_pilot.py",
            "research/workflow-pilot/manifest.json",
        ],
    },
    {
        "id": "external-evidence-references",
        "argv": ["research/validate_external_evidence.py", "--self-test"],
        "artifacts": [
            "research/validate_external_evidence.py",
            "research/external-evidence-reference.schema.json",
            "research/external-evidence-reference.example.json",
        ],
    },
    {
        "id": "scientific-model-provenance-pilot",
        "argv": ["research/scientific_model_provenance_pilot.py"],
        "artifacts": [
            "research/scientific_model_provenance_pilot.py",
            "research/scientific-model-provenance/reference-only-record.json",
            "research/scientific-model-provenance/invalid-overloaded-record.json",
            "activity-record.schema.json",
            "activity-receipt.schema.json",
            "derive_receipt.py",
            "docs/SCIENTIFIC-MODEL-PROVENANCE-PILOT.md",
        ],
    },
    {
        "id": "attestation-trust-policy",
        "argv": ["research/validate_attestation_policy.py", "--self-test"],
        "artifacts": [
            "research/validate_attestation_policy.py",
            "research/attestation-trust-policy.schema.json",
            "research/attestation-trust-policy.example.json",
        ],
    },
    {
        "id": "dsse-research-prototype",
        "argv": ["research/dsse_prototype.py"],
        "artifacts": [
            "research/dsse_prototype.py",
            "research/dsse-envelope.schema.json",
            "research/attestation-trust-policy.schema.json",
            "research/attestation-trust-policy.example.json",
        ],
    },
    {
        "id": "arp003-methodology-decisions",
        "argv": ["benchmark/arp003_v0_3/validate_methodology_decisions.py"],
        "artifacts": [
            "benchmark/arp003_v0_3/validate_methodology_decisions.py",
            "benchmark/arp003_v0_3/methodology-decisions.schema.json",
            "benchmark/arp003_v0_3/methodology-decisions.current.json",
            "benchmark/arp003_v0_3/protocol.json",
            "docs/AR-P003-V0.3-METHODOLOGY-DECISIONS.md",
            "docs/AR-P003-V0.3-PRIMARY-ENDPOINT-DECISION-2026-09-21.md",
            "docs/AR-P003-V0.3-PROTOCOL.md",
            "docs/AR-P003-V0.3-REVIEWER-POPULATION-DECISION-2026-09-21.md",
            "docs/AR-P003-V0.3-RECRUITMENT-ELIGIBILITY.md",
            "docs/AR-P003-V0.3-REVIEWER-INSTRUCTIONS-DRAFT.md",
        ],
    },
    {
        "id": "arp003-methodology-impact-map",
        "argv": ["benchmark/arp003_v0_3/validate_methodology_impact.py"],
        "artifacts": [
            "benchmark/arp003_v0_3/validate_methodology_impact.py",
            "benchmark/arp003_v0_3/methodology-impact-map.schema.json",
            "benchmark/arp003_v0_3/methodology-impact-map.json",
            "benchmark/arp003_v0_3/methodology-decisions.current.json",
            "docs/AR-P003-V0.3-DECISION-SUPPORT.md",
        ],
    },
    {
        "id": "arp003-scorer",
        "argv": ["benchmark/arp003_v0_3/score_responses.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/score_responses.py",
            "benchmark/arp003_v0_3/response-record.schema.json",
        ],
    },
    {
        "id": "arp003-assignment",
        "argv": ["benchmark/arp003_v0_3/generate_assignment.py", "--self-test"],
        "artifacts": ["benchmark/arp003_v0_3/generate_assignment.py"],
    },
    {
        "id": "arp003-structured-control-renderer",
        "argv": ["benchmark/arp003_v0_3/render_structured_control.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/render_structured_control.py",
            "activity-record.schema.json",
            "derive_receipt.py",
        ],
    },
    {
        "id": "arp003-case-package-lint",
        "argv": ["benchmark/arp003_v0_3/lint_case_packages.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/lint_case_packages.py",
            "benchmark/arp003_v0_3/case-package.schema.json",
            "benchmark/arp003_v0_3/render_structured_control.py",
        ],
    },
    {
        "id": "arp003-leakage-audit",
        "argv": ["benchmark/arp003_v0_3/audit_leakage.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/audit_leakage.py",
            "benchmark/arp003_v0_3/leakage-audit.schema.json",
            "benchmark/arp003_v0_3/build_runner_bundles.py",
            "benchmark/arp003_v0_3/runner-analysis.schema.json",
        ],
    },
    {
        "id": "arp003-case-methodology-review",
        "argv": ["benchmark/arp003_v0_3/validate_case_methodology_review.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/validate_case_methodology_review.py",
            "benchmark/arp003_v0_3/case-methodology-review.schema.json",
            "benchmark/arp003_v0_3/case-methodology-review.example.json",
            "benchmark/arp003_v0_3/leakage-audit.schema.json",
        ],
    },
    {
        "id": "arp003-planning",
        "argv": ["benchmark/arp003_v0_3/plan_sample_size.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/plan_sample_size.py",
            "benchmark/arp003_v0_3/planning-scenarios.example.json",
        ],
    },
    {
        "id": "arp003-crossed-planning",
        "argv": ["benchmark/arp003_v0_3/plan_crossed_design.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/plan_crossed_design.py",
            "benchmark/arp003_v0_3/crossed-planning-scenarios.example.json",
            "benchmark/arp003_v0_3/generate_assignment.py",
            "docs/AR-P003-V0.3-CROSSED-PLANNING.md",
        ],
    },
    {
        "id": "arp003-offline-runner-data",
        "argv": ["benchmark/arp003_v0_3/validate_runner_data.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/validate_runner_data.py",
            "benchmark/arp003_v0_3/runner-bundle.schema.json",
            "benchmark/arp003_v0_3/runner-response.schema.json",
            "benchmark/arp003_v0_3/runner-bundle.example.json",
            "benchmark/arp003_v0_3/offline_runner.html",
        ],
    },
    {
        "id": "arp003-runner-merge",
        "argv": ["benchmark/arp003_v0_3/merge_runner_responses.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/merge_runner_responses.py",
            "benchmark/arp003_v0_3/runner-analysis.schema.json",
            "benchmark/arp003_v0_3/runner-response.schema.json",
            "benchmark/arp003_v0_3/response-record.schema.json",
        ],
    },
    {
        "id": "arp003-runner-bundle-builder",
        "argv": ["benchmark/arp003_v0_3/build_runner_bundles.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/build_runner_bundles.py",
            "benchmark/arp003_v0_3/runner-build-config.schema.json",
            "benchmark/arp003_v0_3/case-package.schema.json",
            "benchmark/arp003_v0_3/runner-bundle.schema.json",
            "benchmark/arp003_v0_3/runner-analysis.schema.json",
        ],
    },
    {
        "id": "arp003-pipeline-smoke",
        "argv": ["benchmark/arp003_v0_3/pipeline_smoke_test.py"],
        "artifacts": [
            "benchmark/arp003_v0_3/pipeline_smoke_test.py",
            "benchmark/arp003_v0_3/build_runner_bundles.py",
            "benchmark/arp003_v0_3/generate_assignment.py",
            "benchmark/arp003_v0_3/merge_runner_responses.py",
            "benchmark/arp003_v0_3/score_responses.py",
            "benchmark/arp003_v0_3/runner-build-config.schema.json",
            "benchmark/arp003_v0_3/runner-bundle.schema.json",
            "benchmark/arp003_v0_3/runner-analysis.schema.json",
            "benchmark/arp003_v0_3/runner-response.schema.json",
            "benchmark/arp003_v0_3/response-record.schema.json",
        ],
    },
    {
        "id": "arp003-freeze-readiness",
        "argv": ["benchmark/arp003_v0_3/check_freeze_readiness.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/check_freeze_readiness.py",
            "benchmark/arp003_v0_3/freeze-readiness.schema.json",
            "benchmark/arp003_v0_3/freeze-readiness.current.json",
            "benchmark/arp003_v0_3/protocol.json",
            "benchmark/arp003_v0_3/methodology-decisions.current.json",
            "benchmark/arp003_v0_3/methodology-decisions.schema.json",
            "benchmark/arp003_v0_3/validate_methodology_decisions.py",
            "docs/AR-P003-V0.3-FREEZE-READINESS.md",
            "docs/AR-P003-V0.3-PRIMARY-ENDPOINT-DECISION-2026-09-21.md",
            "docs/AR-P003-V0.3-REVIEWER-POPULATION-DECISION-2026-09-21.md",
            "docs/AR-P003-V0.3-RECRUITMENT-ELIGIBILITY.md",
        ],
    },
    {
        "id": "arp003-freeze-readiness-current",
        "argv": ["benchmark/arp003_v0_3/check_freeze_readiness.py"],
        "artifacts": [
            "benchmark/arp003_v0_3/check_freeze_readiness.py",
            "benchmark/arp003_v0_3/freeze-readiness.schema.json",
            "benchmark/arp003_v0_3/freeze-readiness.current.json",
            "benchmark/arp003_v0_3/protocol.json",
            "benchmark/arp003_v0_3/methodology-decisions.current.json",
            "benchmark/arp003_v0_3/methodology-decisions.schema.json",
            "benchmark/arp003_v0_3/validate_methodology_decisions.py",
        ],
    },
    {
        "id": "arp003-browser-smoke-record",
        "argv": ["benchmark/arp003_v0_3/validate_browser_smoke.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/validate_browser_smoke.py",
            "benchmark/arp003_v0_3/browser-smoke-record.schema.json",
            "benchmark/arp003_v0_3/browser-smoke-record.example.json",
            "benchmark/arp003_v0_3/offline_runner.html",
        ],
    },
    {
        "id": "arp003-freeze-manifest",
        "argv": ["benchmark/arp003_v0_3/freeze_manifest.py", "--self-test"],
        "artifacts": [
            "benchmark/arp003_v0_3/freeze_manifest.py",
            "benchmark/arp003_v0_3/freeze-manifest.schema.json",
        ],
    },
]

BASE_ARTIFACTS = [
    "requirements.txt",
    "requirements-lock.txt",
    ".gitignore",
    ".github/dependabot.yml",
    ".github/CODEOWNERS",
    ".github/workflows/validate-receipts.yml",
    "SECURITY.md",
    "benchmark/arp003_v0_3/protocol.json",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def artifact_manifest() -> list[dict[str, Any]]:
    paths = set(BASE_ARTIFACTS)
    for check in CHECKS:
        paths.update(check["artifacts"])

    output: list[dict[str, Any]] = []
    for raw in sorted(paths):
        path = ROOT / raw
        if not path.is_file():
            raise FileNotFoundError(f"repro artifact is missing: {raw}")
        output.append(
            {
                "path": raw,
                "sha256": sha256_file(path),
                "size_bytes": path.stat().st_size,
            }
        )
    return output


def sha256_json(value: Any) -> str:
    rendered = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return "sha256:" + hashlib.sha256(rendered.encode("utf-8")).hexdigest()


def run_git(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise ValueError(
            f"git {' '.join(args)} failed with exit code "
            f"{completed.returncode}: {detail}"
        )
    return completed.stdout.strip()


def git_provenance() -> dict[str, Any]:
    commit = run_git("rev-parse", "HEAD")
    branch = run_git("rev-parse", "--abbrev-ref", "HEAD")
    status = run_git("status", "--porcelain=v1", "--untracked-files=normal")
    status_lines = [line for line in status.splitlines() if line.strip()]
    return {
        "commit": commit,
        "branch": branch,
        "dirty": bool(status_lines),
        "status_entry_count": len(status_lines),
    }


def pip_version() -> str:
    completed = subprocess.run(
        [sys.executable, "-m", "pip", "--version"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise ValueError(
            f"unable to read pip version: exit {completed.returncode}: {detail}"
        )
    return completed.stdout.strip()


def run_check(check: dict[str, Any]) -> dict[str, Any]:
    command = [sys.executable, *check["argv"]]
    completed = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return {
        "id": check["id"],
        "argv": check["argv"],
        "exit_code": completed.returncode,
        "passed": completed.returncode == 0,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def run_suite(*, require_clean_git: bool = False) -> dict[str, Any]:
    # Validate protocol JSON explicitly; the individual benchmark utilities may
    # not all read it during self-test.
    protocol_path = ROOT / "benchmark" / "arp003_v0_3" / "protocol.json"
    with protocol_path.open("r", encoding="utf-8") as handle:
        protocol = json.load(handle)
    if not isinstance(protocol, dict):
        raise ValueError("AR-P003 protocol.json must contain a JSON object")

    repository = git_provenance()
    if require_clean_git and repository["dirty"]:
        raise ValueError(
            "working tree is not clean; exact reproduction requires a clean "
            "checkout before the suite starts"
        )

    expected_ci_sha = str(os.environ.get("GITHUB_SHA") or "").strip()
    if expected_ci_sha and repository["commit"] != expected_ci_sha:
        raise ValueError(
            "GITHUB_SHA does not match git HEAD "
            f"({expected_ci_sha!r} != {repository['commit']!r})"
        )

    results = [run_check(check) for check in CHECKS]
    passed = all(item["passed"] for item in results)

    artifacts = artifact_manifest()
    check_plan = [
        {
            "id": item["id"],
            "argv": list(item["argv"]),
        }
        for item in CHECKS
    ]

    return {
        "suite_version": SUITE_VERSION,
        "status": "passed" if passed else "failed",
        "repository": repository,
        "runtime": {
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "pip_version": pip_version(),
            "platform_system": platform.system(),
            "platform_release": platform.release(),
            "machine": platform.machine(),
        },
        "integrity": {
            "requirements_lock_sha256": sha256_file(
                ROOT / "requirements-lock.txt"
            ),
            "artifact_set_sha256": sha256_json(artifacts),
            "check_plan_sha256": sha256_json(check_plan),
        },
        "n_checks": len(results),
        "n_passed": sum(1 for item in results if item["passed"]),
        "n_failed": sum(1 for item in results if not item["passed"]),
        "check_plan": check_plan,
        "checks": results,
        "artifact_manifest": artifacts,
        "evidence_boundary": (
            "This report reproduces repository-local deterministic/synthetic "
            "checks only. It is not a human-study result, standards certificate, "
            "production security audit, or proof of real-world effectiveness."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the AI Activity Receipt repository reproducibility suite."
    )
    parser.add_argument(
        "--output",
        help="Optional path for the machine-readable JSON report.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress per-check terminal summaries; JSON output is unchanged.",
    )
    parser.add_argument(
        "--require-clean-git",
        action="store_true",
        help=(
            "Fail before running checks if git reports tracked or untracked "
            "working-tree changes."
        ),
    )
    args = parser.parse_args()

    try:
        report = run_suite(require_clean_git=args.require_clean_git)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: reproducibility suite setup failed: {exc}", file=sys.stderr)
        return 2

    if not args.quiet:
        for item in report["checks"]:
            status = "PASS" if item["passed"] else "FAIL"
            print(f"{status}: {item['id']}")
            if not item["passed"]:
                if item["stdout"]:
                    print(item["stdout"], file=sys.stderr, end="")
                if item["stderr"]:
                    print(item["stderr"], file=sys.stderr, end="")

        print(
            f"Reproducibility suite: {report['n_passed']}/"
            f"{report['n_checks']} checks passed."
        )

    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    elif args.quiet:
        sys.stdout.write(rendered)

    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
