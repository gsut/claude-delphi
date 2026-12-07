# Claude Code SessionStart hook: one-time project checks at the start of a session.
#   1. Binary DFM files. Claude, the hooks and the tools can only read and edit text DFMs, and a "text" rule in
#      .gitattributes would corrupt a binary one.
#   2. Are the hook smoke tests (/smoke) current? Claude Code updates itself, and a hook that no longer starts or no
#      longer gets the input it expects fails without any error. /smoke records what it passed on (Claude Code version,
#      Python version, the two settings files); a note is printed when one of them differs or nothing was recorded.
# Claude Code adds a SessionStart hook's plain stdout to Claude's context, so Claude tells the developer in its first
# answer. Nothing is printed when all DFMs are text and the smoke tests are current.
# As a hook it never changes a file. Run by hand (the /smoke skill does it) with --record-smoke it writes
# .claude/smoke-test.local.json (per machine; not committed).
# Settings: $CLAUDE_PROJECT_DIR/.claude/claude-delphi.json ("warn_binary_dfm", "warn_smoke_test", default true).
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True   # no __pycache__ next to the hooks in the user's project
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python -I leaves the script's folder off sys.path
import hook_common  # noqa: E402

DEFAULTS = {"warn_binary_dfm": True, "warn_smoke_test": True}
SKIP_DIRS = {".git", ".svn", ".hg", "__history", "__recovery", "node_modules"}
TIME_LIMIT_SEC = 20                  # a very large tree is cut short rather than delaying the session
SHOW = 10
SMOKE_FILE = os.path.join(".claude", "smoke-test.local.json")
SMOKE_SETTINGS = ("settings.json", "claude-delphi.json")    # in .claude/; settings.local.json changes with every
                                                            # "always allow" and holds no hook of this package
VERSION_TIMEOUT_SEC = 5


def is_binary_dfm(head):
    # same rule as tools/dfm_text_check.py (hooks do not import from tools/)
    return head.startswith(b"TPF0") or (head[:1] == b"\xff" and b"TPF0" in head[:512])


def binary_dfms(root):
    found, start, complete = [], time.time(), True
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.lower().endswith(".dfm"):
                path = os.path.join(folder, name)
                try:
                    with open(path, "rb") as f:
                        head = f.read(512)
                except OSError:
                    continue
                if is_binary_dfm(head):
                    found.append(os.path.relpath(path, root))
        if time.time() - start > TIME_LIMIT_SEC:
            complete = False
            break
    return sorted(found), complete


# --- smoke test record ---
def claude_version():
    """the installed Claude Code version ("2.1.337"), or None when it cannot be read (not on the path, too slow)"""
    exe = shutil.which("claude")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, timeout=VERSION_TIMEOUT_SEC,
                             stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    except Exception:
        return None
    m = re.search(r"\d+(?:\.\d+)+", out)
    return m.group(0) if m else None


def file_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None                  # a missing file is a state too: creating it later counts as a change


def smoke_state(root):
    return {"claude_version": claude_version(),
            "python_version": "%d.%d.%d" % sys.version_info[:3],
            "settings": {name: file_hash(os.path.join(root, ".claude", name)) for name in SMOKE_SETTINGS}}


def read_smoke_record(root):
    try:
        with open(os.path.join(root, SMOKE_FILE), encoding="utf-8-sig") as f:
            record = json.load(f)
        return record if isinstance(record, dict) else None
    except (OSError, ValueError):
        return None                  # unreadable counts as "not recorded": the note asks for /smoke either way


def smoke_differences(record, state):
    """what changed since the record was written, as short phrases; [] = the record is current"""
    diffs = []
    now, then = state.get("claude_version"), record.get("claude_version")
    if now and now != then:          # a version that cannot be read today is not compared (limit, see the guide)
        diffs.append("Claude Code is %s, the tests passed on %s" % (now, then or "an unrecorded version"))
    now, then = state.get("python_version"), record.get("python_version")
    if now != then:
        diffs.append("Python is %s, the tests passed on %s" % (now, then or "an unrecorded version"))
    old = record.get("settings")
    old = old if isinstance(old, dict) else {}
    for name in SMOKE_SETTINGS:
        if state["settings"].get(name) != old.get(name):
            diffs.append(".claude/%s changed" % name)
    return diffs


def smoke_note(root):
    record = read_smoke_record(root)
    tail = ("The hooks can stop working without any error (a hook that does not start lets the command through). "
            "Tell the developer in your first answer and offer to run /smoke.")
    if record is None:
        return "claude-delphi session check: the hook smoke tests have not been recorded on this machine. " + tail
    diffs = smoke_differences(record, smoke_state(root))
    if not diffs:
        return None
    return ("claude-delphi session check: the hook smoke tests are not current (%s; last recorded %s). %s"
            % ("; ".join(diffs), record.get("date") or "on an unknown date", tail))


def record_smoke(root):
    state = smoke_state(root)
    state["date"] = datetime.date.today().isoformat()
    path = os.path.join(root, SMOKE_FILE)
    try:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, indent=2)
            f.write("\n")
    except OSError as e:
        print("smoke test record NOT written: %s (%s)" % (path, e))
        return 1
    print("smoke test recorded in %s: Claude Code %s, Python %s, %s" % (
        SMOKE_FILE.replace(os.sep, "/"), state["claude_version"] or "version unknown", state["python_version"],
        state["date"]))
    if not state["claude_version"]:
        print("`claude --version` could not be read: a Claude Code update will not be noticed at session start.")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--record-smoke" in sys.argv[1:]:             # run by hand / by the /smoke skill: no hook input on stdin
        return record_smoke(hook_common.project_root())
    try:
        data = hook_common.read_input()
    except ValueError:
        data = {}
    root = (os.environ.get("CLAUDE_PROJECT_DIR") or hook_common.installed_root() or data.get("cwd") or os.getcwd())
    s, problem = hook_common.load_settings(DEFAULTS, root)
    if problem:
        print("claude-delphi session check: %s. Tell the developer in your first answer: the hooks refuse every shell "
              "command until it is fixed." % problem)
    if s.get("warn_smoke_test", True):               # before the DFM scan: that one may use up the hook's time
        note = smoke_note(root)
        if note:
            print(note)
    if not s.get("warn_binary_dfm", True):
        return 0
    found, complete = binary_dfms(root)
    if not found:
        if not complete:
            print("claude-delphi session check: the binary DFM scan was cut short after %d s and found none so far; that "
                  "does not mean there are none. Run python tools/dfm_text_check.py once." % TIME_LIMIT_SEC)
        return 0
    lines = ["claude-delphi session check: the project has %d binary DFM file(s)%s. Tell the developer in your first answer, "
             "before any other work: binary DFMs cannot be read or edited as text by Claude or the tools, and a text "
             "rule in .gitattributes would corrupt them. Ask them to convert them to text (IDE: open the form, right-click "
             "> Text DFM, save; or Delphi's bin\\convert.exe -i -t <file.dfm>). Do not change these files yourself. "
             "Full list: python tools/dfm_text_check.py" % (len(found), "" if complete else " (scan cut short)")]
    lines += ["  " + p for p in found[:SHOW]]
    if len(found) > SHOW:
        lines.append("  ... and %d more" % (len(found) - SHOW))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
