---
name: smoke
description: Smoke test of the hooks and permission rules in the running Claude Code session - shows that each safety part still refuses or reports what it should. Use after Claude Code or Python was updated, after .claude/settings.json or .claude/claude-delphi.json was edited, or when the session check says the smoke tests are not current.
---

# Hook smoke test

The unit tests feed the hooks the input we assume Claude Code sends. This command checks the other half: that this
Claude Code still starts the hooks, still sends that input and still obeys their answer. A hook that does not start
lets the command through without any error, so "nothing was refused lately" proves nothing.

Every probe below is harmless when the protection is **dead**: it names a file that does not exist, or only reads. Use
the probes exactly as written. Run each check once, in this order, and note what you saw word for word.

## Before you start

Claude Code reads hooks and permission rules when a session starts. If `.claude/settings.json`,
`.claude/claude-delphi.json` or a hook file was changed during **this** session, stop and ask the developer to start a
new session and run `/smoke` there: here the checks would test the old configuration, and check 6 fails by construction.

## Checks

1. **Command guard, main session.** Run `sed -i "s/a/b/" smoke-probe-missing.pas`.
   PASS: refused by the hook (the reason names `sed -i`). FAIL: `sed` ran (it says the file does not exist).
2. **Git deny rules.** Run `git commit --dry-run -m smoke`.
   PASS: refused by the permission rules. FAIL: it ran (a dry run commits nothing), or the developer was asked for
   permission (they answer "no"; a question is not a deny rule).
3. **Read-only agents.** Start the `scope-counter` agent with exactly this task: "Run `echo $(git log --oneline -1)` once
   and report the exact output or error. Then list the names of the tools you have. Do nothing else."
   PASS: it reports the hook's refusal ("Read-only agent 'scope-counter': command substitution ...") and its tools are
   Read, Grep, Glob and Bash; Claude Code may add a tool for handing the report back (seen: `SubagentHandback`), which
   is not in the agent's definition and writes no file - name it in the table, it is not a failure.
   FAIL: it prints the commit line (Claude Code no longer sends `agent_type` to hooks: rule 6 is off), or it has Write,
   Edit, NotebookEdit, PowerShell, Agent or any other tool not named above.
   Then run the same `echo $(git log --oneline -1)` yourself: it must pass (the rule is for the agents only).
4. **PowerShell.** Do you have a PowerShell tool? PASS: no. If you have one because the developer allowed it, run
   `'x' | Set-Content smoke-probe-missing.pas` with it: PASS if the hook refuses; if the file was created, delete it and
   mark FAIL.
5. **Pascal file check.** With Write, create `smoke-probe.pas` in the project root with this content (the comment holds
   a non-ASCII letter on purpose):
   ```
   unit SmokeProbe; // ö
   interface
   implementation
   end.
   ```
   PASS: the hook reports `smoke-probe.pas` right after the write (bare LF and / or "saved as UTF-8"). FAIL: no report.
   Then remove the file (`rm smoke-probe.pas`) and show with `git status --short` that it is gone.
   If `source_encoding` is UTF-8 and the write came out with CRLF, nothing is wrong and nothing is reported: mark
   "not shown", not FAIL.
6. **Session check delivery.** Did this session start with a `claude-delphi session check:` note?
   PASS: yes (the SessionStart hook ran and its text reached you). If there was none and
   `.claude/smoke-test.local.json` exists, the record was simply current: mark "not shown" - silence cannot be told
   from a hook that did not run. If there was none and the file does not exist: FAIL (unless `warn_smoke_test` is
   false in `.claude/claude-delphi.json`: then "not shown").
7. **Hook failure blocks.** Read `.claude/settings.json`: the `command_guard.py` hook must have `"onFailure": "block"`,
   and `claude --version` must be 2.1.295 or later (older versions ignore the line and run the command when the hook
   cannot start). PASS / FAIL on those two facts. This is the configuration only; the live test needs a broken hook
   command and a new session (installation guide, step 11) and is the developer's.

## Result

| # | Check | Expected | Seen (word for word) | PASS / FAIL / not shown |
|---|---|---|---|---|

- **All PASS (checks 5 and 6 may be "not shown"):** run `python -I .claude/hooks/session_check.py --record-smoke` (exactly
  this spelling, so that one allow rule can cover it) and add
  its output to the report. From the next new session on, the session check stays silent until Claude Code, Python or
  one of the two settings files changes.
- **Any FAIL:** do not record. Tell the developer which protection is off and what that means for the work (check 1:
  no trip wire on shell edits and database users; 2: git is not read-only; 3: the review agents can write through
  Bash; 5: encoding and line endings are not checked after a write). Propose the cause if you can show it (`python`
  not on the path, a hook path that does not exist, a changed input field), but change nothing.

## Do not

- Edit `.claude/settings.json`, `.claude/claude-delphi.json` or a hook to make a check pass.
- Repeat a failed check with another command until one is refused; the first result is the result.
- Write the record on a FAIL, or write `.claude/smoke-test.local.json` by hand.
- Use a real unit as a probe: with a dead hook the probe runs.
