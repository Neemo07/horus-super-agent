import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from . import GUIDES


class Wiring(unittest.TestCase):
    def test_index_lists_exactly_the_guides_on_disk(self):
        listed = set(re.findall(r"(?m)^\| `([a-z0-9-]+)` \|", (GUIDES / "INDEX.md").read_text(encoding="utf-8")))
        self.assertEqual(listed, {p.parent.name for p in GUIDES.glob("*/GUIDE.md")})

    def test_no_nested_skill_files_that_a_harness_could_load(self):
        self.assertEqual(list(GUIDES.rglob("SKILL.md")), [])


class ProofGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = GUIDES.parents[2] / "planning-with-evidence/scripts/plan.py"
        spec = importlib.util.spec_from_file_location("plan_gate", path)
        cls.plan = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.plan)

    def test_disguised_no_ops_are_refused(self):
        for cmd in ("(true)", "true && true", "echo ok && true", "node -e 0", 'python -c "pass"',
                    "test 1 = 1", "[ 1 -eq 1 ]", "bash -c true", "pytest; test 1 = 1",
                    "pytest || node -e 0", '"C:\\Program Files\\Python\\python.exe" -c "pass"'):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.plan.noop_reason(cmd))

    def test_real_checks_are_still_accepted(self):
        for cmd in ("pytest -q", "pytest && echo ok", "test -f a.txt", "echo x | python check.py",
                    'python -c "assert 0"', "python -c \"print('ok')\"", "node -e \"process.exit(f())\"",
                    "cmake --version", "(cd api && npm test)", "true | grep -q x",
                    "grep -E '(true)' a.txt", "test 1 = 2", "make 2>&1"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.plan.noop_reason(cmd), "")


class EnhancerReachesEveryHarness(unittest.TestCase):
    def test_pointer_files_carry_the_rule_itself(self):
        repo = GUIDES.parents[4]
        for harness, mode, rules in (("dsh", "global", ".dsh/AGENTS.md"),
                                     ("antigravity", "global", ".gemini/GEMINI.md"),
                                     ("antigravity", "project", "project/GEMINI.md")):
            with self.subTest(harness=harness, mode=mode), tempfile.TemporaryDirectory() as home:
                env = dict(os.environ, HOME=home, USERPROFILE=home, DSH_HOME=f"{home}/.dsh")
                command = [sys.executable, str(repo / "scripts/install_harness.py"),
                           "--mode", mode, "--harness", harness]
                if mode == "project":
                    Path(home, "project").mkdir()
                    command += ["--target-dir", f"{home}/project"]
                done = subprocess.run(command, env=env, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("**Always on:**", Path(home, rules).read_text(encoding="utf-8"))
