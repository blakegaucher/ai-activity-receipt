#!/usr/bin/env python3
"""Deterministic completeness checks for the repository third-party inventory.

This does not validate legal compatibility. It detects drift between direct
Python requirements / GitHub Actions repositories and the documented inventory,
verifies exact declared requirements, pins, pilot constraints, and lock-package names, and guards the deliberate
Apache-2.0 repository-license state and its private/third-party boundaries.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "research" / "third-party-inventory.json"
REQUIREMENTS = ROOT / "requirements.txt"
LOCK = ROOT / "requirements-lock.txt"
PILOT_PROJECT = ROOT / "pyproject.toml"
PILOT_CONSTRAINTS = ROOT / "requirements-pilot-ci.txt"
WORKFLOWS = [
    ROOT / ".github" / "workflows" / "validate-receipts.yml",
    ROOT / ".github" / "workflows" / "codeql.yml",
    ROOT / ".github" / "workflows" / "readonly-pilot.yml",
    ROOT / ".github" / "workflows" / "layla-aiar-inspector.yml",
]
LICENSING_DOC = ROOT / "docs" / "LICENSING.md"
LICENSE_FILE = ROOT / "LICENSE"
NOTICE_FILE = ROOT / "NOTICE"


def requirement_name(line: str) -> str | None:
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    match = re.match(r"^([A-Za-z0-9_.-]+)", line)
    return match.group(1).lower().replace("_", "-") if match else None


def workflow_repositories(text: str) -> set[str]:
    repos: set[str] = set()
    for match in re.finditer(r"^\s*uses:\s*([^@\s]+)@", text, flags=re.MULTILINE):
        target = match.group(1)
        parts = target.split("/")
        if len(parts) >= 2:
            repos.add("/".join(parts[:2]))
    return repos


def declaration_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def compare_declarations(label: str, actual: object, documented: object) -> list[str]:
    """Conservative exact textual parity, not dependency resolution."""
    errors = []
    for side, values in (("manifest", actual), ("inventory", documented)):
        if not isinstance(values, list) or any(
            not isinstance(value, str) or not value.strip() or value != value.strip()
            for value in values
        ):
            errors.append(f"{label}: {side} must be a list of nonempty stripped strings")
        elif len(set(values)) != len(values):
            errors.append(f"{label}: duplicate {side} declaration")
        else:
            names = [requirement_name(value) for value in values]
            if any(name is None for name in names):
                errors.append(f"{label}: malformed {side} declaration")
            elif len(set(names)) != len(names):
                errors.append(f"{label}: duplicate {side} package name")
    if not errors and sorted(actual) != sorted(documented):
        errors.append(f"{label}: exact declaration drift")
    return errors


def declaration_errors(inventory: dict, requirements_text: str, lock_text: str,
                       pilot_project: dict, pilot_constraints_text: str) -> list[str]:
    errors = []
    raw_direct = inventory.get("direct_python_dependencies")
    if not isinstance(raw_direct, list) or any(not isinstance(item, dict) for item in raw_direct):
        documented_direct = None
    else:
        documented_direct = [item.get("requirement") for item in raw_direct]
    errors += compare_declarations("direct requirements", declaration_lines(requirements_text), documented_direct)
    errors += compare_declarations("validation lock pins", declaration_lines(lock_text), inventory.get("validation_lock_requirements"))
    pilot = inventory.get("pilot_dependency_declarations")
    if not isinstance(pilot, dict):
        return errors + ["pilot dependency declarations must be an object"]
    if pilot.get("installed_package_inventory_verified") is not False:
        errors.append("pilot declarations must not assert installed-package inventory verification")
    build = pilot_project.get("build-system")
    project = pilot_project.get("project")
    if not isinstance(build, dict) or not isinstance(project, dict):
        return errors + ["pilot project build-system/project must be objects"]
    optional = project.get("optional-dependencies")
    if not isinstance(optional, dict):
        return errors + ["pilot optional-dependencies must be an object"]
    for label, actual, expected in (
        ("pilot build", build.get("requires"), pilot.get("build_system")),
        ("pilot runtime", project.get("dependencies"), pilot.get("runtime")),
        ("pilot test", optional.get("test"), pilot.get("test")),
        ("pilot constraints", declaration_lines(pilot_constraints_text), pilot.get("constraints")),
    ):
        errors += compare_declarations(label, actual, expected)
    if set(optional) != {"test"}:
        errors.append("pilot optional-dependencies groups changed")
    python_range = project.get("requires-python")
    if not isinstance(python_range, str) or not python_range.strip() or python_range != pilot.get("requires_python"):
        errors.append("pilot Python range drift")
    return errors


def main() -> int:
    try:
        inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
        requirements_text = REQUIREMENTS.read_text(encoding="utf-8")
        lock_text = LOCK.read_text(encoding="utf-8")
        pilot_project = tomllib.loads(PILOT_PROJECT.read_text(encoding="utf-8"))
        pilot_constraints_text = PILOT_CONSTRAINTS.read_text(encoding="utf-8")
        workflow_text = "\n".join(path.read_text(encoding="utf-8") for path in WORKFLOWS)
        licensing_text = LICENSING_DOC.read_text(encoding="utf-8")
        license_text = LICENSE_FILE.read_text(encoding="utf-8")
        notice_text = NOTICE_FILE.read_text(encoding="utf-8")
    except (OSError, json.JSONDecodeError, tomllib.TOMLDecodeError, UnicodeError) as exc:
        print(f"ERROR: unable to load license-preflight inputs: {exc}", file=sys.stderr)
        return 2

    if not isinstance(inventory, dict):
        print("ERROR: inventory must be an object", file=sys.stderr)
        return 2
    errors = declaration_errors(inventory, requirements_text, lock_text, pilot_project, pilot_constraints_text)
    for section in ("github_actions", "referenced_protocol_implementations"):
        items = inventory.get(section)
        if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
            errors.append(f"{section} must be a list of objects")
    packages = inventory.get("transitive_python_snapshot_packages")
    if not isinstance(packages, list) or any(not isinstance(pkg, str) or not pkg.strip() for pkg in packages):
        errors.append("transitive_python_snapshot_packages must be a list of nonempty strings")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    if inventory.get("repository_license_status") != "apache-2.0":
        errors.append("repository_license_status must remain apache-2.0 after the explicit 2026 owner licensing decision")

    direct_required = {name for line in requirements_text.splitlines() if (name := requirement_name(line))}
    direct_documented = {str(item.get("package", "")).lower().replace("_", "-") for item in inventory.get("direct_python_dependencies") or []}
    if direct_required != direct_documented:
        errors.append(f"direct requirement inventory differs: required_only={sorted(direct_required-direct_documented)!r}, inventory_only={sorted(direct_documented-direct_required)!r}")

    workflow_used = workflow_repositories(workflow_text)
    workflow_documented = {str(item.get("repository", "")) for item in inventory.get("github_actions") or []}
    if workflow_used != workflow_documented:
        errors.append(f"workflow Action inventory differs: used_only={sorted(workflow_used-workflow_documented)!r}, inventory_only={sorted(workflow_documented-workflow_used)!r}")

    lock_packages = {name for line in lock_text.splitlines() if (name := requirement_name(line))}
    snapshot_packages = {str(name).lower().replace("_", "-") for name in inventory.get("transitive_python_snapshot_packages") or []}
    if lock_packages != snapshot_packages:
        errors.append(f"transitive lock-package snapshot differs: lock_only={sorted(lock_packages-snapshot_packages)!r}, inventory_only={sorted(snapshot_packages-lock_packages)!r}")

    for section in ("direct_python_dependencies", "github_actions", "referenced_protocol_implementations"):
        for index, item in enumerate(inventory.get(section) or []):
            if item.get("vendored_source") is not False:
                errors.append(f"{section}[{index}] vendored_source must be explicitly false")
            if not item.get("observed_license"):
                errors.append(f"{section}[{index}] has no observed_license")
            if not item.get("upstream_repository") and section != "github_actions":
                errors.append(f"{section}[{index}] has no upstream_repository")

    if not license_text.lstrip().startswith("Apache License\n"):
        errors.append("top-level LICENSE does not start with the standard Apache License text")
    if "Version 2.0, January 2004" not in license_text or "END OF TERMS AND CONDITIONS" not in license_text:
        errors.append("top-level LICENSE appears incomplete or is not Apache-2.0")
    if "Copyright 2026 Blake Gaucher" not in notice_text:
        errors.append("NOTICE does not contain the owner copyright attribution")

    for phrase in (
        "licensed under the **Apache License 2.0**",
        "human-study or participant data",
        "Third-party material remains governed",
        "does not grant trademark rights",
    ):
        if phrase not in licensing_text:
            errors.append(f"docs/LICENSING.md missing required boundary phrase: {phrase!r}")

    if inventory.get("private_human_study_material_auto_released") is not False:
        errors.append("inventory must state that private human-study material is not auto-released")
    if inventory.get("third_party_terms_preserved") is not True:
        errors.append("inventory must preserve third-party terms")
    if inventory.get("trademark_rights_granted") is not False:
        errors.append("inventory must not claim trademark rights")

    if inventory.get("cross_competition_lane_transfer") is not False:
        errors.append("inventory must preserve the competition-lane boundary")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("Third-party inventory preflight passed: exact direct/lock/pilot declarations, workflow Action repositories, lock-package names, non-vendoring status, Apache-2.0 LICENSE/NOTICE state, and private/third-party boundaries are internally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
