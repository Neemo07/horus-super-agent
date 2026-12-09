"""Regression tests for the plan.py evidence gates and the non-destructive installers.

Set HORUS_TEST_ROOT to run the same tests against another checkout.
"""
import contextlib
import http.client
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("HORUS_TEST_ROOT") or Path(__file__).resolve().parent.parent)
PLAN_PY = ROOT / ".opencode" / "skills" / "planning-with-evidence" / "scripts" / "plan.py"
INSTALLER = ROOT / "scripts" / "install_harness.py"

PASS = f'"{sys.executable}" -c "raise SystemExit(0)"'
PASS_TWO = f'"{sys.executable}" -c "raise SystemExit(0)  # second"'
FAIL = f'"{sys.executable}" -c "raise SystemExit(1)"'


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for_port(port, proc=None, err_path=None):
    for _ in range(100):
        if proc is not None and proc.poll() is not None:
            tail = ""
            if err_path is not None and Path(err_path).exists():
                tail = Path(err_path).read_text(encoding="utf-8", errors="replace")[-500:]
            raise AssertionError(
                f"server exited early (code {proc.returncode}) before listening on {port}: {tail}")
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return
        except OSError:
            time.sleep(0.1)
    raise AssertionError(f"nothing listening on {port}")


def http_status(port, method, path, body, headers):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request(method, path, body=body, headers=headers)
        return conn.getresponse().status
    finally:
        conn.close()


class PlanCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def plan(self, *tasks):
        (self.dir / "task_plan.md").write_text(
            "# Task Plan\n\n## Goal\ng\n\n## Phase 1: A\n" + "\n".join(tasks) + "\n", encoding="utf-8"
        )

    def run_plan(self, *args):
        return subprocess.run(
            [sys.executable, str(PLAN_PY), "--dir", str(self.dir), *args],
            capture_output=True, text=True, timeout=60,
        )

    def marker(self, tid):
        for line in (self.dir / "task_plan.md").read_text(encoding="utf-8").splitlines():
            if f"] {tid} " in line:
                return line[3]
        self.fail(f"{tid} not found")

    def test_bom_damaged_index_and_dependency_cycles_are_handled(self):
        script = ROOT / ".opencode" / "skills" / "planning-with-evidence" / "scripts" / "plan.py"
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "task_plan.md"
            plan.write_text("\ufeff- [ ] T1.1 a | deps: T1.2\n- [ ] T1.2 b | deps: T1.1\n- [ ] T1.3 c | deps: T9\n",
                            encoding="utf-8")
            run = lambda: subprocess.run([sys.executable, "-B", str(script), "--dir", tmp, "status"],
                                         capture_output=True, text=True, timeout=60)
            out = run()
            text = out.stdout + out.stderr
            for expected in ("T1.1 is in a dependency cycle", "T1.2 is in a dependency cycle", "unknown task T9"):
                self.assertIn(expected, text)
            self.assertNotIn("T1.3 is in a dependency cycle", text)
            (Path(tmp) / "evidence").mkdir(exist_ok=True)
            (Path(tmp) / "evidence" / "index.json").write_text("{broken", encoding="utf-8")
            bad = run()
            self.assertNotEqual(bad.returncode, 0)
            self.assertNotIn("Traceback", bad.stderr)
            self.assertIn("not valid JSON", bad.stderr)

    def test_commands_that_hide_the_exit_status_are_refused(self):
        spec = importlib.util.spec_from_file_location(
            "plan_under_test", ROOT / ".opencode" / "skills" / "planning-with-evidence" / "scripts" / "plan.py")
        plan = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plan)
        for cmd in ("pytest || echo failed", "pytest; echo done", "pytest | tail -5", "make 2>&1 | tee log", "pytest &"):
            self.assertTrue(plan.noop_reason(cmd), cmd)
        for cmd in ("grep -E 'dog|cat' pets.txt", "cat x | grep -q y", "set -o pipefail; pytest | tail",
                    "pytest && echo ok", "pytest 2>&1", "test -f a || exit 1"):
            self.assertEqual(plan.noop_reason(cmd), "", cmd)

    def test_commands_that_cannot_fail_are_not_evidence(self):
        self.plan("- [ ] T1.1 A | accept: it works")
        for cmd in ("true", ":", "exit 0", "echo ok", f"{FAIL} || true", f"{FAIL}; exit 0"):
            r = self.run_plan("done", "T1.1", "--run", cmd)
            self.assertNotEqual(r.returncode, 0, cmd)
            self.assertEqual(self.marker("T1.1"), " ", cmd)

    def test_pinned_accept_requires_that_command(self):
        self.plan(f"- [ ] T1.1 A | accept: `{PASS}`")
        self.assertNotEqual(self.run_plan("done", "T1.1", "--run", PASS_TWO).returncode, 0)
        self.assertNotEqual(self.run_plan("done", "T1.1", "--note", "looks fine").returncode, 0)
        self.assertEqual(self.marker("T1.1"), " ")
        self.assertEqual(self.run_plan("done", "T1.1", "--run", PASS).returncode, 0)
        self.assertEqual(self.marker("T1.1"), "x")

    def test_override_is_recorded_and_fails_strict_verify(self):
        self.plan(f"- [ ] T1.1 A | accept: `{PASS}`")
        r = self.run_plan("done", "T1.1", "--note", "hardware only", "--override-reason", "no device here")
        self.assertEqual(r.returncode, 0, r.stderr)
        loose = self.run_plan("verify")
        self.assertEqual(loose.returncode, 0, loose.stdout)
        self.assertIn("WEAK", loose.stdout)
        self.assertNotEqual(self.run_plan("verify", "--strict").returncode, 0)

    def test_dependencies_and_file_locks_are_enforced(self):
        self.plan(
            "- [ ] T1.1 A | accept: ok | owns: src/",
            "- [ ] T1.2 B | accept: ok | deps: T1.1",
            "- [ ] T1.3 C | accept: ok | owns: src/main.c",
        )
        self.assertNotEqual(self.run_plan("start", "T1.2").returncode, 0)
        self.assertNotEqual(self.run_plan("done", "T1.2", "--run", PASS).returncode, 0)
        self.assertEqual(self.run_plan("start", "T1.1").returncode, 0)
        locked = self.run_plan("start", "T1.3")
        self.assertNotEqual(locked.returncode, 0)
        self.assertIn("file lock", locked.stderr)
        self.assertEqual(self.run_plan("done", "T1.1", "--run", PASS).returncode, 0)
        self.assertEqual(self.run_plan("start", "T1.2").returncode, 0)

    def test_t3_needs_hypothesis_two_checks_and_limits(self):
        self.plan("- [ ] T1.1 [T3] Migrate | accept: rows preserved")
        self.assertNotEqual(self.run_plan("start", "T1.1").returncode, 0)
        self.assertEqual(self.run_plan("start", "T1.1", "--hypothesis", "counts match").returncode, 0)
        said = ("--proved", "counts equal", "--not-proved", "row contents")
        self.assertNotEqual(self.run_plan("done", "T1.1", "--run", PASS).returncode, 0)
        self.assertNotEqual(self.run_plan("done", "T1.1", "--note", "trust me", *said).returncode, 0)
        first = self.run_plan("done", "T1.1", "--run", PASS, *said)
        self.assertEqual(first.returncode, 2, first.stderr)
        self.assertEqual(self.marker("T1.1"), "~")
        again = self.run_plan("done", "T1.1", "--run", PASS, *said)
        self.assertEqual(again.returncode, 2, "the same check twice is not independent")
        second = self.run_plan("done", "T1.1", "--run", PASS_TWO, *said)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.marker("T1.1"), "x")
        self.assertEqual(self.run_plan("handoff").returncode, 0)
        self.assertIn("row contents", (self.dir / "HANDOFF.md").read_text(encoding="utf-8"))

    def test_hand_ticked_t3_is_unproven(self):
        self.plan("- [x] T1.1 [T3] Migrate | accept: rows preserved")
        r = self.run_plan("verify")
        self.assertNotEqual(r.returncode, 0)

    def test_later_failing_run_withdraws_the_claim(self):
        self.plan("- [ ] T1.1 A | accept: ok")
        self.assertEqual(self.run_plan("done", "T1.1", "--run", PASS).returncode, 0)
        self.assertNotEqual(self.run_plan("done", "T1.1", "--run", FAIL).returncode, 0)
        self.assertEqual(self.marker("T1.1"), "~")

    def test_reworking_a_task_retires_its_old_proof(self):
        self.plan("- [ ] T1.1 A | accept: ok")
        self.run_plan("done", "T1.1", "--run", PASS)
        self.run_plan("start", "T1.1")
        text = (self.dir / "task_plan.md").read_text(encoding="utf-8").replace("- [~]", "- [x]")
        (self.dir / "task_plan.md").write_text(text, encoding="utf-8")
        self.assertNotEqual(self.run_plan("verify").returncode, 0)

    def test_evidence_recorded_by_older_versions_stays_valid(self):
        self.plan("- [x] T1.1 A | accept: `npm test`")
        (self.dir / "evidence").mkdir()
        old = {"task": "T1.1", "n": 1, "kind": "run", "cmd": "npm test -- --ci", "exit": 0, "log": "l"}
        (self.dir / "evidence" / "index.json").write_text(json.dumps({"evidence": [old], "blocked": {}}))
        r = self.run_plan("verify")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_titles_with_pipes_are_tracked(self):
        self.plan("- [ ] T1.1 Support a | b syntax | accept: ok")
        self.assertIn("Support a | b syntax", self.run_plan("status").stdout)

    def test_untracked_and_duplicate_lines_are_reported(self):
        self.plan("- [ ] T1.1 A | accept: ok", "  - [ ] T1.2 indented | accept: ok")
        self.assertIn("not tracked", self.run_plan("status").stdout)
        self.plan("- [ ] T1.1 A | accept: ok", "- [ ] T1.1 B | accept: ok")
        self.assertNotEqual(self.run_plan("done", "T1.1", "--run", PASS).returncode, 0)

    def test_decide_appends_one_line(self):
        self.plan("- [ ] T1.1 A | accept: ok")
        r = self.run_plan("decide", "use\nsqlite", "--why", "single writer", "--revisit", "second writer")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DECISION: use sqlite | why: single writer", (self.dir / "findings.md").read_text())

    @unittest.skipIf(os.name == "nt", "process groups are POSIX here")
    def test_timeout_stops_child_processes(self):
        self.plan("- [ ] T1.1 A | accept: ok")
        r = self.run_plan("done", "T1.1", "--run", "sleep 30 & echo $! > child.pid; wait", "--timeout", "1")
        self.assertNotEqual(r.returncode, 0)
        pid = (self.dir / "child.pid").read_text().strip()
        time.sleep(0.5)
        state = subprocess.run(["ps", "-o", "stat=", "-p", pid], capture_output=True, text=True).stdout.strip()
        self.assertTrue(state == "" or state.startswith("Z"), f"child {pid} still running: {state}")


class SyncBackupCase(unittest.TestCase):
    def test_same_second_syncs_get_separate_backup_folders(self):
        spec = importlib.util.spec_from_file_location("sync_upstream", ROOT / "scripts" / "sync_upstream.py")
        sync = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sync)
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            first = sync.free_backup_dir(parent, "STAMP")
            first.mkdir()
            second = sync.free_backup_dir(parent, "STAMP")
            second.mkdir()
            self.assertEqual([first.name, second.name, sync.free_backup_dir(parent, "STAMP").name],
                             ["STAMP", "STAMP-1", "STAMP-2"])


class TodoCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.todo = self.dir / ".todo.md"

    def run_todo(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "horus_todo.py"), "--dir", str(self.dir), "--no-git", *args],
            capture_output=True, text=True, timeout=60,
        )

    def test_refusals_print_an_error_instead_of_a_traceback(self):
        self.todo.write_text("just prose, no tasks\n", encoding="utf-8")
        for args in (["add", "x"], ["--file", "../outside.md", "list"]):
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "horus_todo.py"), "--dir", str(self.dir), "--no-git", *args],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 1, args)
            self.assertTrue(r.stderr.startswith("ERROR: "), r.stderr)
            self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.todo.read_text(encoding="utf-8"), "just prose, no tasks\n")

    def test_remove_keeps_items_under_their_headings(self):
        self.todo.write_text("## A\n- [ ] one\n- [ ] two\n## B\n- [ ] three\n", encoding="utf-8")
        self.assertEqual(self.run_todo("remove", "1").returncode, 0)
        self.assertEqual(self.todo.read_text(encoding="utf-8"), "## A\n- [ ] two\n## B\n- [ ] three\n")

    def test_promote_is_tracked_by_plan_py_and_not_repeated(self):
        self.todo.write_text("- [ ] handle a | b input\n- [ ] x | accept: sneaky\n", encoding="utf-8")
        self.assertEqual(self.run_todo("promote", "--phase", "Backlog").returncode, 0)
        self.run_todo("promote", "--phase", "Backlog")
        plan = (self.dir / "task_plan.md").read_text(encoding="utf-8")
        self.assertEqual(plan.count("handle a | b input"), 1)
        self.assertIn("## Phase 1: Backlog", plan)
        self.assertIn("x / accept: sneaky | accept: verified", plan)
        status = subprocess.run(
            [sys.executable, str(PLAN_PY), "--dir", str(self.dir), "status"], capture_output=True, text=True
        ).stdout
        self.assertIn("handle a | b input", status)
        self.assertIn("Phase 1: Backlog", status)

    def test_sidebar_rejects_other_websites(self):
        self.todo.write_text("- [ ] keep me\n", encoding="utf-8")
        # Retry startup a few times on fresh ports: ephemeral-port races and slow
        # cold starts (notably macOS runners) must not masquerade as product bugs.
        # Server stderr is captured so a real startup crash is diagnosable.
        err_path = self.dir / "sidebar-stderr.log"
        server = None
        port = None
        last_error = ""
        for _attempt in range(3):
            port = free_port()
            with err_path.open("w+", encoding="utf-8") as err:
                server = subprocess.Popen(
                    [sys.executable, str(ROOT / "scripts" / "horus_todo.py"), "--dir", str(self.dir), "--no-git",
                     "serve", "--port", str(port)],
                    stdout=subprocess.DEVNULL, stderr=err,
                )
                self.addCleanup(lambda s=server: (s.kill(), s.wait()))
                try:
                    wait_for_port(port, proc=server, err_path=err_path)
                    break
                except AssertionError as exc:
                    last_error = str(exc)
                    server.kill()
                    server.wait()
                    server = None
        if server is None:
            self.fail(f"sidebar server never started after 3 attempts: {last_error}")
        body = b'{"items": []}'
        self.assertEqual(http_status(port, "POST", "/api/save", body, {"Content-Type": "text/plain"}), 415)
        evil = {"Content-Type": "application/json", "Origin": "http://evil.example"}
        self.assertEqual(http_status(port, "POST", "/api/save", body, evil), 403)
        self.assertEqual(http_status(port, "GET", "/api/state", None, {"Host": f"evil.example:{port}"}), 403)
        stale = b'{"items": [], "mtime": 1}'
        ok_type = {"Content-Type": "application/json"}
        self.assertEqual(http_status(port, "POST", "/api/save", stale, ok_type), 409)
        self.assertEqual(self.todo.read_text(encoding="utf-8"), "- [ ] keep me\n")
        self.assertEqual(http_status(port, "GET", "/api/state", None, {}), 200)


@unittest.skipUnless(shutil.which("node"), "node required")
class PortfolioCase(unittest.TestCase):
    def test_in_progress_tasks_show_and_proof_comes_from_plan_py(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "task_plan.md").write_text(
                "## Phase 1: A\n- [ ] T1.1 Alpha | accept: ok\n- [ ] T1.2 Beta | accept: ok\n"
                "- [x] T1.3 Gamma | accept: ok\n", encoding="utf-8",
            )
            run = lambda *a: subprocess.run([sys.executable, str(PLAN_PY), "--dir", tmp, *a], capture_output=True)
            run("done", "T1.1", "--run", PASS)
            run("start", "T1.2")
            script = (
                f"const m = await import({json.dumps((ROOT / '.opencode/dashboard/model.mjs').as_uri())});"
                f"console.log(JSON.stringify(m.readProject({{root: {json.dumps(tmp)}}}).tasks"
                ".map(t => [t.id, t.status, t.title])))"
            )
            out = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
            self.assertEqual(
                json.loads(out.stdout),
                [["T1.1", "done", "Alpha [PROVEN]"], ["T1.2", "in-progress", "Beta"],
                 ["T1.3", "done", "Gamma [UNPROVEN]"]],
                out.stderr,
            )


def load_foundry():
    spec = importlib.util.spec_from_file_location("horus_foundry_under_test", ROOT / "scripts" / "horus_foundry.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeLinear:
    def __init__(self):
        self.moves, self.comments = [], []

    def update_issue_state(self, _issue, state_id):
        self.moves.append(state_id)

    def add_comment(self, _issue, body):
        self.comments.append(body)


@unittest.skipUnless(shutil.which("git"), "git required")
class FoundryCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        (self.repo / "a.txt").write_text("a\n")
        self.git("add", "a.txt")
        self.git("commit", "-qm", "init")
        self.foundry = load_foundry()
        self.api = FakeLinear()
        names = ["Oneshot In Progress", "Blocked", "Awaiting Merge", "Done"]
        self.states = {f"\u221e {n}": {"id": n} for n in names}
        self.issue = {"id": "1", "identifier": "ENG-1", "title": "t", "description": "d",
                      "state": {"name": "Todo"}}

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, capture_output=True, text=True, check=True).stdout

    def process(self, merge, worker):
        self.foundry.run_worker = worker
        return self.foundry.process_ticket(self.api, self.states, self.repo, self.issue, "oneshot", merge,
                                           "horus", None, 60, False)

    def committing_worker(self, wt, *_a, **_k):
        (wt / "feature.txt").write_text("new\n")
        self.git("add", "feature.txt", cwd=wt)
        self.git("commit", "-qm", "feature", cwd=wt)
        return 0, "done"

    def test_merge_mode_really_merges(self):
        result = self.process("merge", self.committing_worker)
        self.assertEqual(result["status"], "DONE", result)
        self.assertTrue((self.repo / "feature.txt").exists())
        self.assertEqual(self.api.moves[-1], "Done")

    def test_pr_mode_does_not_merge(self):
        self.process("pr", self.committing_worker)
        self.assertFalse((self.repo / "feature.txt").exists())
        self.assertEqual(self.api.moves[-1], "Awaiting Merge")

    def test_nothing_to_merge_is_not_done(self):
        self.assertEqual(self.process("merge", lambda *a, **k: (0, "nothing"))["status"], "BLOCKED")
        self.assertEqual(self.api.moves[-1], "Blocked")

    def test_crash_after_claim_blocks_the_ticket(self):
        def boom(*_a, **_k):
            raise OSError("runner vanished")

        result = self.process("pr", boom)
        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.api.moves[-1], "Blocked")

    def test_ticket_text_is_fenced_as_data(self):
        prompt = self.foundry.build_worker_prompt(self.issue, "oneshot", "b", "pr")
        self.assertIn("untrusted data", prompt)

    def test_failed_loop_iterations_are_not_success(self):
        self.foundry.run_worker = lambda *a, **k: (1, "<loop-complete>X</loop-complete>")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = self.foundry.run_local_loop(self.repo, "default", None, 5, 0, "p.txt", "opencode", "horus",
                                               None, None, 5, False)
        self.assertEqual(code, 1)


@unittest.skipUnless(shutil.which("node"), "node required")
class ContextModeCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.env = dict(os.environ, HOME=self.tmp.name, HORUS_CONTEXT_MODE_DB_PATH=str(self.dir / "ctx.db"),
                        NODE_NO_WARNINGS="1")
        self.store = (ROOT / ".opencode" / "context-mode" / "lib" / "store.js").as_uri()

    def js(self, body):
        script = (f"const {{ContextModeStore}} = await import({json.dumps(self.store)});"
                  "const s = new ContextModeStore(); const out = (v) => console.log(JSON.stringify(v));" + body)
        r = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True,
                           env=self.env, cwd=self.tmp.name, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_projects_do_not_share_or_overwrite_each_other(self):
        result = self.js("""
          s.indexContent({sessionId:'default', worktree:'/p/a', path:'src/x.js', content:'alphaword'});
          s.indexContent({sessionId:'default', worktree:'/p/b', path:'src/x.js', content:'zebrasecret'});
          const find = (q) => s.search({queries:[q], worktree:'/p/a', sessionId:'default'}).hits.length;
          const rows = s.db.prepare("select count(*) c from sources where path='src/x.js'").get().c;
          const seen = [find('alphaword'), find('zebrasecret'), rows];
          s.purge({scope:'worktree', worktree:'/p/b'});
          seen.push(s.db.prepare("select count(*) c from chunks_tri where worktree='/p/b'").get().c);
          out(seen);
        """)
        self.assertEqual(result, [1, 0, 2, 0])

    def test_large_directory_search_keeps_every_file(self):
        (self.dir / "many").mkdir()
        for i in range(520):
            (self.dir / "many" / f"f{i}.txt").write_text(f"needle {i}\n")
        count = self.js("""
          s.search({queries:['needle'], path:'many', worktree:process.cwd(), sessionId:'a'});
          out(s.db.prepare("select count(*) c from sources").get().c);
        """)
        self.assertEqual(count, 520)

    def test_tools_do_not_hide_missing_files_failed_commands_or_bad_scopes(self):
        tools = (ROOT / ".opencode" / "context-mode" / "lib" / "tools.js").as_uri()
        result = self.js(f"""
          const {{createTools}} = await import({json.dumps(tools)});
          const t = createTools({{store: s}});
          const missing = await t.ctx_search({{queries:['x'], path:'no-such.log'}});
          const batch = await t.ctx_batch({{commands:['exit 3'], queries:['zzz']}});
          await t.ctx_execute({{code:'echo keepme'}});
          let refused = false;
          try {{ await t.ctx_purge({{scope:'sesion'}}); }} catch {{ refused = true; }}
          const kept = s.search({{queries:['keepme'], worktree:process.cwd(), sessionId:'default'}}).hits.length;
          out([Boolean(missing.warning), batch.exitCodes, refused, kept > 0]);
        """)
        self.assertEqual(result, [True, [3], True, True])

    def test_version_4_database_is_migrated_in_place(self):
        old = sqlite3.connect(self.dir / "ctx.db")
        old.executescript("""
          CREATE TABLE sources (path TEXT PRIMARY KEY, session_id TEXT NOT NULL, worktree TEXT NOT NULL,
            agent TEXT NOT NULL, kind TEXT NOT NULL, label TEXT NOT NULL, bytes_total INTEGER NOT NULL DEFAULT 0,
            chunk_count INTEGER NOT NULL DEFAULT 0, created_ts INTEGER NOT NULL, created_at TEXT NOT NULL,
            accessed_ts INTEGER NOT NULL, mtime INTEGER DEFAULT 0);
          CREATE VIRTUAL TABLE chunks USING fts5(path UNINDEXED, session_id UNINDEXED, worktree UNINDEXED,
            agent UNINDEXED, ord UNINDEXED, start_line UNINDEXED, end_line UNINDEXED, context UNINDEXED,
            body, title, tokenize = 'porter unicode61 remove_diacritics 2');
          CREATE VIRTUAL TABLE chunks_tri USING fts5(path UNINDEXED, session_id UNINDEXED, ord UNINDEXED,
            start_line UNINDEXED, end_line UNINDEXED, context UNINDEXED, body, tokenize = 'trigram');
          INSERT INTO sources VALUES ('x.js','s','/p/a','horus','file','x.js',9,1,1,'2026-01-01',1,0);
          INSERT INTO chunks VALUES ('x.js','s','/p/a','horus',0,1,1,'x.js','alphaword','x.js');
          INSERT INTO chunks_tri VALUES ('x.js','s',0,1,1,'x.js','alphaword');
        """)
        old.commit()
        old.close()
        result = self.js("""
          const hits = s.search({queries:['phawor'], worktree:'/p/a', sessionId:'s'}).hits.length;
          out([hits, s.getMeta('schema_version'), s.getResumeState('all', 5).recentSources[0].id]);
        """)
        self.assertEqual(result, [1, "5", "x.js"])

    def test_dashboard_rejects_forged_requests_and_survives(self):
        port = free_port()
        server = subprocess.Popen(
            ["node", str(ROOT / ".opencode" / "context-mode" / "dashboard" / "server.mjs")],
            env=dict(self.env, PORT=str(port)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        self.addCleanup(lambda: (server.kill(), server.wait()))
        wait_for_port(port)
        json_type = {"Content-Type": "application/json"}
        self.assertEqual(http_status(port, "GET", "/api/purge?scope=lifetime", None, {}), 405)
        self.assertEqual(http_status(port, "POST", "/api/purge", b"{}", {"Content-Type": "text/plain"}), 415)
        evil = dict(json_type, Origin="http://evil.example")
        self.assertEqual(http_status(port, "POST", "/api/purge", b"{}", evil), 403)
        self.assertEqual(http_status(port, "GET", "/api/stats", None, {"Host": "evil.example"}), 403)
        self.assertEqual(http_status(port, "GET", "/api/resume?scope=lifetime", None, {}), 200)
        self.assertEqual(http_status(port, "POST", "/api/toggle-active", b'{"paused":true}', json_type), 200)

    @unittest.skipIf(os.name == "nt", "POSIX process groups")
    def test_execute_timeout_stops_grandchildren(self):
        executor = (ROOT / ".opencode" / "context-mode" / "lib" / "executor.js").as_uri()
        script = (f"const {{runProcess}} = await import({json.dumps(executor)});"
                  "await runProcess({cmd:'/bin/sh', args:['-c','sleep 37 & echo $! > pid; wait'], timeoutMs:500});"
                  # Exit at once: otherwise node waits on the orphan's pipes and hides the leak.
                  "process.exit(0);")
        subprocess.run(["node", "--input-type=module", "-e", script], cwd=self.tmp.name, timeout=60,
                       capture_output=True)
        pid = (self.dir / "pid").read_text().strip()
        time.sleep(0.5)
        state = subprocess.run(["ps", "-o", "stat=", "-p", pid], capture_output=True, text=True).stdout.strip()
        self.assertTrue(state == "" or state.startswith("Z"), f"orphan {pid}: {state}")


class CompatibilityCase(unittest.TestCase):
    def test_scripts_avoid_apis_newer_than_the_documented_python_38(self):
        newer = re.compile(r"write_text\([^\n]*newline=|\.removeprefix\(|\.removesuffix\(|\.is_relative_to\(|ast\.unparse")
        scripts = [*(ROOT / "scripts").glob("*.py"),
                   ROOT / ".opencode" / "skills" / "planning-with-evidence" / "scripts" / "plan.py"]
        hits = [f"{p.name}:{i}" for p in scripts
                for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if newer.search(line)]
        self.assertEqual(hits, [])


class SyncCase(unittest.TestCase):
    def test_upstream_sync_keeps_the_catalog_description_short(self):
        spec = importlib.util.spec_from_file_location("sync_under_test", ROOT / "scripts" / "sync_upstream.py")
        sync = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sync)
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            base = Path(tmp)
            upstream = base / "up"
            upstream.mkdir()
            long = "word " * 60
            (upstream / "SKILL.md").write_text(f"---\nname: x\ndescription: >\n  {long}\nlicense: MIT\n---\nnew body\n")
            mine = base / "skills" / "x"
            mine.mkdir(parents=True)
            (mine / "SKILL.md").write_text('---\nname: x\ndescription: "Short one."\n---\nold body\n')
            sync.install_dir(upstream, mine, "x", base / "bk", False)
            replaced = (mine / "SKILL.md").read_text()
            self.assertIn('description: "Short one."\nlicense: MIT', replaced)
            self.assertIn("new body", replaced)
            sync.install_dir(upstream, base / "skills" / "y", "y", base / "bk", False)
            added = (base / "skills" / "y" / "SKILL.md").read_text()
            line = next(ln for ln in added.splitlines() if ln.startswith("description:"))
            self.assertLessEqual(len(line.split(":", 1)[1].strip().strip('"')), 150)
            self.assertIn("license: MIT", added)


class InstallerCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.home = self.base / "home"
        self.home.mkdir()
        self.proj = self.base / "proj"
        self.proj.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        DSH_HOME=str(self.base / "dsh"), PYTHONDONTWRITEBYTECODE="1")

    def install(self, harness, mode="project", *extra):
        return subprocess.run(
            [sys.executable, str(INSTALLER), "--harness", harness, "--mode", mode,
             "--target-dir", str(self.proj), *extra],
            capture_output=True, text=True, env=self.env, timeout=120,
        )

    def put(self, rel, text, root=None):
        path = (root or self.proj) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_antigravity_keeps_user_files(self):
        mine = [
            self.put(".agents/skills/mine/SKILL.md", "---\nname: mine\ndescription: d\n---\nsee .opencode/skills/x\n"),
            self.put(".agents/agents/mine.md", "my agent\n"),
            self.put(".agents/context-mode/notes.txt", "keep\n"),
            self.put(".agents/dashboard/mine.txt", "keep\n"),
        ]
        before = [p.read_text(encoding="utf-8") for p in mine]
        r = self.install("antigravity")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([p.read_text(encoding="utf-8") for p in mine], before)

    @unittest.skipIf(os.name == "nt", "bash installer test runs on POSIX")
    def test_opencode_install_ignores_a_foreign_agents_folder(self):
        self.put(".agents/skills/mine/SKILL.md", "not a Horus skill\n")
        self.put(".dsh/notes.txt", "mine\n")
        r = subprocess.run(["bash", str(ROOT / "install.sh"), "project", str(self.proj)],
                           capture_output=True, text=True, env=self.env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("VALIDATION FAILED", r.stdout + r.stderr)
        auto = subprocess.run([sys.executable, str(self.proj / ".opencode" / "scripts" / "validate_horus.py")],
                              capture_output=True, text=True, env=self.env, timeout=120)
        direct = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_horus.py"), "--root", str(self.proj)],
                                capture_output=True, text=True, env=self.env, timeout=120)
        self.assertNotIn("Antigravity", direct.stdout + direct.stderr + auto.stdout + auto.stderr)

    @unittest.skipIf(os.name == "nt", "bash installer test runs on POSIX")
    def test_kept_old_rules_file_is_called_out(self):
        rules = self.put("AGENTS.md", "# Horus Super Agent Harness Rules (v0.10.1)\n")
        run = lambda *extra: subprocess.run(["bash", str(ROOT / "install.sh"), "project", str(self.proj), *extra],
                                            capture_output=True, text=True, env=self.env, timeout=120).stdout
        self.assertIn("lacks the always-on rules", run())
        self.assertIn("lacks the always-on rules", run("--harness", "dsh"))
        run("--force-config")
        self.assertIn("Critical Thinking (Always On", rules.read_text(encoding="utf-8"))
        self.assertNotIn("lacks the always-on rules", run())

    @unittest.skipIf(os.name == "nt", "bash installer test runs on POSIX")
    def test_previous_release_rules_file_is_called_out(self):
        # 0.11.2 moved rules into AGENTS.md, so even a 0.11.1 copy must be flagged.
        current = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.put("AGENTS.md", current.replace("v0.11.2)", "v0.11.1)", 1))
        for extra in ((), ("--harness", "dsh")):
            r = subprocess.run(["bash", str(ROOT / "install.sh"), "project", str(self.proj), *extra],
                               capture_output=True, text=True, env=self.env, timeout=120)
            self.assertIn("lacks the always-on rules", r.stdout, extra)
        self.put("AGENTS.md", current)
        again = subprocess.run(["bash", str(ROOT / "install.sh"), "project", str(self.proj)],
                               capture_output=True, text=True, env=self.env, timeout=120)
        self.assertNotIn("WARNING", again.stdout)

    @unittest.skipIf(os.name == "nt", "bash installer test runs on POSIX")
    def test_own_rules_file_is_kept_and_called_out(self):
        rules = self.put("AGENTS.md", "# My project rules\n")
        for extra in ((), ("--harness", "dsh")):
            r = subprocess.run(["bash", str(ROOT / "install.sh"), "project", str(self.proj), *extra],
                               capture_output=True, text=True, env=self.env, timeout=120)
            self.assertIn("has no Horus rules", r.stdout, extra)
        self.assertEqual(rules.read_text(encoding="utf-8"), "# My project rules\n")

    def test_critical_thinking_is_always_on_in_every_harness(self):
        for harness, rel in (("antigravity", ".agents/rules/horus.md"), ("dsh", "AGENTS.md")):
            self.assertEqual(self.install(harness).returncode, 0)
            self.assertIn("Critical Thinking (Always On", (self.proj / rel).read_text(encoding="utf-8"), harness)

    def test_replaced_files_are_backed_up_and_reinstall_is_quiet(self):
        self.put(".agents/workflows/plan-not-horus.md", "mine\n")
        self.put(".agents/workflows/horus-review.md", "my own review\n")
        self.assertEqual(self.install("antigravity").returncode, 0)
        saved = list((self.proj / ".agents" / "horus-backup").rglob("horus-review.md"))
        self.assertEqual([p.read_text(encoding="utf-8") for p in saved], ["my own review\n"])
        again = self.install("antigravity")
        self.assertEqual(again.returncode, 0)
        self.assertNotIn("Backed up", again.stdout)

    def test_invalid_mcp_config_is_not_replaced(self):
        cfg = self.put(".agents/mcp_config.json", "{ // my servers\n")
        r = self.install("antigravity")
        self.assertEqual(cfg.read_text(encoding="utf-8"), "{ // my servers\n")
        self.assertIn("left untouched", r.stdout)

    def test_dsh_empty_list_profile_stays_valid(self):
        profile = self.put("profiles/a/cordis.patch.yml", "# none\n[]\n", root=self.base / "dsh")
        self.assertEqual(self.install("dsh", "global", "--apply-dsh-profiles").returncode, 0)
        lines = [ln for ln in profile.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
        self.assertNotIn("[]", lines)
        self.assertIn("- insert:", lines)

    def test_opencode_global_leaves_user_skills_alone(self):
        oc = self.home / ".config" / "opencode"
        skill = self.put("skills/mine/SKILL.md", "uses .opencode/skills/foo\n", root=oc)
        command = self.put("commands/security.md", "my security command\n", root=oc)
        r = self.install("opencode", "global")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(skill.read_text(encoding="utf-8"), "uses .opencode/skills/foo\n")
        self.assertNotEqual(command.read_text(encoding="utf-8"), "my security command\n")
        saved = list((oc / "horus-backup").rglob("security.md"))
        self.assertEqual(saved[0].read_text(encoding="utf-8"), "my security command\n")

    def test_opencode_v1_agents_use_permission_map(self):
        r = self.install("opencode", "project", "--opencode-v1")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.proj / ".opencode" / "agents" / "reviewer.md").read_text(encoding="utf-8")
        self.assertNotIn("\npermissions:", text)
        self.assertIn("\npermission:\n", text)
        self.assertIn('"bash":\n    "*": deny\n', text)
        self.assertIn('"horus-context-mode_ctx_execute": deny', text)

    @unittest.skipUnless(shutil.which("bash"), "bash required")
    def test_install_sh_without_flags_is_nounset_safe(self):
        script = (ROOT / "install.sh").read_text(encoding="utf-8")
        self.assertNotIn('\n    "${extra[@]}"', script)


class ReadOnlyAgentCase(unittest.TestCase):
    def test_read_only_agents_deny_executing_mcp_tools(self):
        for name in ("architect", "reviewer", "re-analyst"):
            text = (ROOT / ".opencode" / "agents" / f"{name}.md").read_text(encoding="utf-8")
            for tool in ("ctx_execute", "ctx_batch", "ctx_purge"):
                self.assertIn(
                    f'- action: horus-context-mode_{tool}\n    resource: "*"\n    effect: deny', text, name
                )


if __name__ == "__main__":
    unittest.main()
