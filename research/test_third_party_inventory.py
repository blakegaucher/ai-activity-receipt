"""Regression checks for the declared dependency inventory; no installs or network."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import re
import tomllib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "research/validate_third_party_inventory.py",
    "research/third-party-inventory.json",
    "requirements.txt", "requirements-lock.txt", "pyproject.toml",
    "requirements-pilot-ci.txt", ".github/workflows/validate-receipts.yml",
    ".github/workflows/codeql.yml", ".github/workflows/readonly-pilot.yml",
    ".github/workflows/layla-aiar-inspector.yml",
    "docs/LICENSING.md", "LICENSE", "NOTICE",
)
INVENTORY = "research/third-party-inventory.json"


class InventoryRegression(unittest.TestCase):
    def run_check(self, mutate=None):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in FILES:
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, dest)
            if mutate:
                mutate(root)
            result = subprocess.run(
                [sys.executable, str(root / FILES[0])],
                text=True, capture_output=True, check=False, timeout=10,
            )
            return result.returncode, result.stdout + result.stderr

    def replace(self, file, old, new):
        def mutate(root):
            path = root / file
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return mutate

    def edit_inventory(self, edit):
        def mutate(root):
            path = root / INVENTORY
            value = json.loads(path.read_text(encoding="utf-8"))
            edit(value)
            path.write_text(json.dumps(value), encoding="utf-8")
        return mutate

    def test_current_declarations(self):
        result, output = self.run_check()
        self.assertEqual(result, 0, output)

    def test_version_pin_and_pilot_drift(self):
        def first_requirement(file):
            return next(line.strip() for line in (ROOT / file).read_text(encoding="utf-8").splitlines()
                        if line.strip() and not line.lstrip().startswith("#"))

        def other_pin(requirement):
            name = re.match(r"^[A-Za-z0-9_.-]+", requirement).group()
            alternate = name + "==0.0.0"
            return alternate if alternate != requirement else name + "==0.0.1"

        direct = first_requirement("requirements.txt")
        lock = first_requirement("requirements-lock.txt")
        constraint = first_requirement("requirements-pilot-ci.txt")
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        build = project["build-system"]["requires"][0]
        runtime = project["project"]["dependencies"][0]
        extra = project["project"]["optional-dependencies"]["test"][0]
        python_range = project["project"]["requires-python"]
        cases = (
            ("requirements.txt", direct, other_pin(direct), "direct requirements"),
            ("requirements-lock.txt", lock, other_pin(lock), "validation lock pins"),
            ("pyproject.toml", build, other_pin(build), "pilot build"),
            ("pyproject.toml", runtime, other_pin(runtime), "pilot runtime"),
            ("pyproject.toml", extra, other_pin(extra), "pilot test"),
            ("pyproject.toml", python_range, "<0" if python_range != "<0" else "<1", "pilot Python range"),
            ("requirements-pilot-ci.txt", constraint, other_pin(constraint), "pilot constraints"),
            ("requirements-pilot-ci.txt", constraint + "\n", "", "pilot constraints"),
            ("requirements-pilot-ci.txt", constraint, constraint + "\nsynthetic-package==1", "pilot constraints"),
            ("requirements-pilot-ci.txt", constraint, constraint + "\n" + constraint, "duplicate manifest"),
            ("requirements-pilot-ci.txt", constraint, constraint + "\n" + other_pin(constraint), "duplicate manifest package"),
        )
        for file, old, new, diagnostic in cases:
            with self.subTest(file=file, new=new):
                code, output = self.run_check(self.replace(file, old, new))
                self.assertNotEqual(code, 0, output)
                self.assertIn(diagnostic, output)
                self.assertNotIn("Traceback", output)

    def test_invalid_inventory_and_boundaries(self):
        cases = (
            (lambda v: v.pop("validation_lock_requirements"), "validation lock pins"),
            (lambda v: v.update(pilot_dependency_declarations=[]), "pilot dependency declarations"),
            (lambda v: v["pilot_dependency_declarations"].update(test=[1]), "pilot test"),
            (lambda v: v["pilot_dependency_declarations"]["test"].append(v["pilot_dependency_declarations"]["test"][0]), "duplicate inventory"),
            (lambda v: v["pilot_dependency_declarations"].update(installed_package_inventory_verified=True), "installed-package inventory"),
            (lambda v: v.update(github_actions=[1]), "github_actions must"),
            (lambda v: v.update(referenced_protocol_implementations=[1]), "referenced_protocol_implementations must"),
            (lambda v: v.update(transitive_python_snapshot_packages=42), "transitive_python_snapshot_packages must"),
            (lambda v: v.update(cross_competition_lane_transfer=True), "competition-lane"),
            (lambda v: v.update(private_human_study_material_auto_released=True), "private human-study"),
            (lambda v: v.update(third_party_terms_preserved=False), "third-party terms"),
            (lambda v: v.update(trademark_rights_granted=True), "trademark rights"),
        )
        for edit, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                code, output = self.run_check(self.edit_inventory(edit))
                self.assertNotEqual(code, 0, output)
                self.assertIn(diagnostic, output)
                self.assertNotIn("Traceback", output)

    def test_layla_action_inventory_drift(self):
        code, output = self.run_check(self.edit_inventory(
            lambda v: v.update(github_actions=[item for item in v["github_actions"]
                                                if item["repository"] != "actions/setup-node"])
        ))
        self.assertNotEqual(code, 0, output)
        self.assertIn("workflow Action inventory differs", output)
        self.assertIn("actions/setup-node", output)
        self.assertNotIn("Traceback", output)

    def test_toml_invalid(self):
        code, output = self.run_check(self.replace("pyproject.toml", "[build-system]", "[build-system"))
        self.assertEqual(code, 2, output)
        self.assertIn("unable to load", output)
        self.assertNotIn("Traceback", output)


if __name__ == "__main__":
    unittest.main()
