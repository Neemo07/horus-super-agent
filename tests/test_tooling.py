"""Behaviour tests for doctor.py, install profiles, and bump_version.py.

Hermetic by design: doctor runs against --root/--home temp dirs, profile
installs target a temp project, and bump checks use fixture mini-roots.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    # Register before exec: modules containing @dataclass (doctor.py) look up
    # sys.modules[cls.__module__].__dict__ during class creation.
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_json(cmd: list[str]):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout.strip() else {}


class DoctorCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.work = Path(self.tmp.name)
        self.root = self.work / "proj"
        self.home = self.work / "home"
        self.root.mkdir()
        self.home.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def doctor(self):
        return run_json([sys.executable, str(SCRIPTS / "doctor.py"),
                         "--root", str(self.root), "--home", str(self.home), "--json"])

    def test_empty_env_reports_structured_findings(self) -> None:
        proc, data = self.doctor()
        self.assertIn(proc.returncode, (0, 1), proc.stderr)
        self.assertEqual(set(data.get("summary", {})), {"PASS", "WARN", "FAIL"})
        python_finding = [f for f in data["findings"] if f["check"] == "python"]
        self.assertTrue(python_finding and python_finding[0]["level"] == "PASS",
                        data["findings"][:3])

    def test_doctor_flags_profile_missing_core_skill(self) -> None:
        opencode = self.root / ".opencode"
        skills_dir = opencode / "skills"
        core = ["planning-with-evidence", "brainstorming"]
        for name in core:
            d = skills_dir / name
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: x\ndescription: y\n---\nbody\n", encoding="utf-8")
        (opencode / "agents").mkdir(parents=True)
        (self.root / "opencode.jsonc").write_text("{}\n", encoding="utf-8")
        manifest = {
            "version": "0.0.0-test",
            "profile": "minimal",
            "skills": core,  # deliberately missing the other core skills
            "agents": [],
            "commands": [],
        }
        (opencode / "horus-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        _proc, data = self.doctor()
        fails = [f for f in data["findings"] if f["level"] == "FAIL" and "profile" in f["check"]]
        self.assertTrue(fails, data["findings"])


class ProfileCase(unittest.TestCase):
    def setUp(self) -> None:
        self.installer = load("horus_install_harness", SCRIPTS / "install_harness.py")

    def test_profile_definitions_are_consistent(self) -> None:
        validator = load("horus_validate", SCRIPTS / "validate_horus.py")
        doctor = load("horus_doctor", SCRIPTS / "doctor.py")
        self.assertEqual(sorted(self.installer.MINIMAL_SKILLS),
                         sorted(validator.PROFILE_CORE_SKILLS))
        self.assertEqual(sorted(self.installer.MINIMAL_SKILLS),
                         sorted(doctor.PROFILE_CORE_SKILLS))
        # Every profile skill must exist in the real tree.
        src = ROOT / ".opencode"
        for profile, names in self.installer.PROFILES.items():
            chosen = self.installer.profile_skills(profile, src)
            if names is None:
                self.assertEqual(len(chosen), len(self.installer.profile_skills("full", src)))
            else:
                self.assertEqual(chosen, sorted(set(names)))
        self.assertTrue(set(self.installer.MINIMAL_SKILLS) < set(self.installer.WEB_SKILLS))
        self.assertTrue(set(self.installer.MINIMAL_SKILLS) < set(self.installer.SYSTEMS_SKILLS))

    def test_minimal_profile_install_subset_and_validator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "proj"
            target.mkdir()
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "install_harness.py"),
                 "--harness", "opencode", "--mode", "project",
                 "--target-dir", str(target), "--profile", "minimal"],
                capture_output=True, text=True, cwd=str(ROOT),
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            installed = sorted(
                p.name for p in (target / ".opencode" / "skills").iterdir() if p.is_dir())
            self.assertEqual(installed, sorted(self.installer.MINIMAL_SKILLS))
            manifest = json.loads(
                (target / ".opencode" / "horus-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["profile"], "minimal")
            self.assertEqual(manifest["harness"], "opencode")
            self.assertTrue(manifest.get("installed_at"))
            # The shell wrappers normally write opencode.jsonc; mirror that step here.
            (target / "opencode.jsonc").write_text(
                (ROOT / "opencode.jsonc").read_text(encoding="utf-8"), encoding="utf-8")
            # Validator copes with a profile install: run the project validator.
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_horus.py"), "--root", str(target)],
                capture_output=True, text=True, cwd=str(ROOT),
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("HORUS VALIDATION PASSED", proc.stdout)


class BumpVersionCase(unittest.TestCase):
    def setUp(self) -> None:
        self.bump = load("horus_bump", SCRIPTS / "bump_version.py")
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "scripts").mkdir()
        (self.root / "VERSION").write_text("0.11.2\n", encoding="utf-8")
        (self.root / "scripts" / "install_harness.py").write_text(
            '"""Horus Super Agent v0.11.2."""\n'
            'def _load_version():\n'
            '    return "0.11.2"  # fallback\n',
            encoding="utf-8")
        (self.root / "CHANGELOG.md").write_text(
            "## [Unreleased]\n\n## [0.11.2] - 2026-12-05\n", encoding="utf-8")
        (self.root / ".opencode" / "agents").mkdir(parents=True)
        self.agent_path = self.root / ".opencode" / "agents" / "horus.md"
        self.agent_path.write_text("You are **Horus Super Agent (v0.11.2)**.\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_consistent_then_bump_then_drift(self) -> None:
        self.assertEqual(self.bump.check_consistency(self.root), [])
        self.bump.apply_bump(self.root, "0.12.0")
        self.assertEqual(self.bump.read_version(self.root), "0.12.0")
        self.assertEqual(self.bump.check_consistency(self.root), [])
        changelog = (self.root / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [0.12.0] - ", changelog)
        self.assertIn("v0.12.0", self.agent_path.read_text(encoding="utf-8"))
        (self.root / "VERSION").write_text("9.9.9\n", encoding="utf-8")
        self.assertTrue(self.bump.check_consistency(self.root))
        (self.root / "VERSION").write_text("0.12.0\n", encoding="utf-8")
        self.agent_path.write_text("You are **Horus Super Agent (v0.11.2)**.\n", encoding="utf-8")
        problems = self.bump.check_consistency(self.root)
        self.assertTrue(any("still names v0.11.2" in p for p in problems), problems)


class CiConfigCase(unittest.TestCase):
    def test_ci_pins_matrix_and_guards(self) -> None:
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        for needle in ("3.13", "3.14", "3.15", "requirements-dev.txt", "cache: pip",
                       "gen_skills_index.py --check", "bump_version.py --check", "macos"):
            self.assertIn(needle, ci, f"ci.yml missing: {needle}")
        dev_reqs = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8")
        self.assertIn("pyyaml==6.0.4", dev_reqs)
        self.assertIn("ruff==0.17.6", dev_reqs)


if __name__ == "__main__":
    unittest.main()
