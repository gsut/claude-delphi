import json
import os
import shutil
import subprocess
import sys
import unittest

from helpers import BINARY_DFM, HOOKS, ROOT, TEXT_DFM, TempProject

SMOKE_FILE = os.path.join(".claude", "smoke-test.local.json")
NO_SMOKE = {"warn_smoke_test": False}      # the DFM tests look at the DFM note alone


def run_session(project, args=()):
    r = subprocess.run([sys.executable, "-I", os.path.join(HOOKS, "session_check.py")] + list(args),
                       input=json.dumps({"hook_event_name": "SessionStart", "source": "startup", "cwd": project.dir}),
                       capture_output=True, text=True, encoding="utf-8", env=project.env(), cwd=project.dir)
    return r


def load_module():
    sys.path.insert(0, HOOKS)
    try:
        import session_check
    finally:
        sys.path.remove(HOOKS)
    return session_check


class SessionCheckTest(unittest.TestCase):
    def tearDown(self):
        self.project.close()

    def put(self, rel, data):
        path = os.path.join(self.project.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)

    def test_broken_settings_are_announced(self):
        self.project = TempProject({})
        self.put(os.path.join(".claude", "claude-delphi.json"), b'{"warn_binary_dfm": true,}')
        r = run_session(self.project)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("cannot be read", r.stdout)

    def test_silent_when_all_text(self):
        self.project = TempProject(NO_SMOKE)
        self.put("Form1.dfm", TEXT_DFM)
        r = run_session(self.project)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "")

    def test_binary_dfm_reported(self):
        self.project = TempProject(NO_SMOKE)
        self.put("Form1.dfm", TEXT_DFM)
        self.put("Old/Form2.dfm", BINARY_DFM)
        self.put("__history/Form3.dfm", BINARY_DFM)        # IDE history is skipped
        r = run_session(self.project)
        self.assertEqual(r.returncode, 0)
        self.assertIn("1 binary DFM", r.stdout)
        self.assertIn("Form2.dfm", r.stdout)
        self.assertNotIn("Form3.dfm", r.stdout)
        self.assertIn("Text DFM", r.stdout)

    def test_can_be_turned_off(self):
        self.project = TempProject({"warn_binary_dfm": False, "warn_smoke_test": False})
        self.put("Form2.dfm", BINARY_DFM)
        r = run_session(self.project)
        self.assertEqual(r.stdout.strip(), "")

    # --- smoke test record ---
    def test_no_smoke_record_is_announced(self):
        self.project = TempProject({})
        r = run_session(self.project)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("have not been recorded", r.stdout)
        self.assertIn("/smoke", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.project.dir, SMOKE_FILE)), "the hook must not write the record")

    def test_recorded_then_silent_then_announced_when_settings_change(self):
        self.project = TempProject({})
        self.put(os.path.join(".claude", "settings.json"), b'{"hooks": {}}')
        r = run_session(self.project, ["--record-smoke"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("smoke test recorded", r.stdout)
        with open(os.path.join(self.project.dir, SMOKE_FILE), encoding="utf-8") as f:
            record = json.load(f)
        self.assertEqual(sorted(record["settings"]), ["claude-delphi.json", "settings.json"])
        self.assertEqual(run_session(self.project).stdout.strip(), "")
        self.put(os.path.join(".claude", "settings.json"), b'{"hooks": {}, "permissions": {}}')
        r = run_session(self.project)
        self.assertIn("not current", r.stdout)
        self.assertIn(".claude/settings.json changed", r.stdout)
        self.assertNotIn("claude-delphi.json changed", r.stdout)

    def test_unreadable_record_counts_as_not_recorded(self):
        self.project = TempProject({})
        self.put(SMOKE_FILE, b"{not json")
        self.assertIn("have not been recorded", run_session(self.project).stdout)

    def test_record_goes_to_the_project_the_hook_is_installed_in(self):
        # run by hand there is no CLAUDE_PROJECT_DIR; from another folder the record used to go to that folder
        # (found when the hook was ported to a real project)
        self.project = TempProject({})
        installed = os.path.join(self.project.dir, ".claude", "hooks")
        os.makedirs(installed)
        for name in ("session_check.py", "hook_common.py"):
            shutil.copy(os.path.join(HOOKS, name), installed)
        elsewhere = os.path.join(self.project.dir, "sub", "folder")
        os.makedirs(elsewhere)
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        r = subprocess.run([sys.executable, "-I", os.path.join(installed, "session_check.py"), "--record-smoke"],
                           capture_output=True, text=True, encoding="utf-8", env=env, cwd=elsewhere,
                           stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(self.project.dir, SMOKE_FILE)))
        self.assertFalse(os.path.exists(os.path.join(elsewhere, ".claude")))

    def test_smoke_differences(self):
        self.project = TempProject({})
        m = load_module()
        files = {"settings.json": "a", "claude-delphi.json": None}
        record = {"claude_version": "2.1.332", "python_version": "3.13.1", "settings": dict(files), "date": "2026-12-01"}
        same = {"claude_version": "2.1.332", "python_version": "3.13.1", "settings": dict(files)}
        self.assertEqual(m.smoke_differences(record, same), [])
        newer = dict(same, claude_version="2.1.337")
        self.assertEqual(m.smoke_differences(record, newer), ["Claude Code is 2.1.337, the tests passed on 2.1.332"])
        # a version that cannot be read today (claude not on the hook's path) is not reported as a change
        self.assertEqual(m.smoke_differences(record, dict(same, claude_version=None)), [])
        self.assertEqual(len(m.smoke_differences(record, dict(same, python_version="3.14.0"))), 1)
        # a settings file that did not exist when the tests passed and exists now is a change
        created = dict(same, settings={"settings.json": "a", "claude-delphi.json": "b"})
        self.assertEqual(m.smoke_differences(record, created), [".claude/claude-delphi.json changed"])
        # an empty record: both versions and the one settings file that exists differ (a missing file equals a missing entry)
        self.assertEqual(len(m.smoke_differences({}, same)), 3)


class ExampleSettingsTest(unittest.TestCase):
    def test_command_guard_blocks_when_it_cannot_run(self):
        # without onFailure, a hook that cannot start (python not on the path) lets the command through (seen in 2.1.337)
        with open(os.path.join(ROOT, "examples", "settings.json"), encoding="utf-8") as f:
            settings = json.load(f)
        guards = [h for group in settings["hooks"]["PreToolUse"] for h in group["hooks"]
                  if "command_guard.py" in h["command"]]
        self.assertTrue(guards, "command_guard.py is not wired")
        for h in guards:
            self.assertEqual(h.get("onFailure"), "block")


if __name__ == "__main__":
    unittest.main()
