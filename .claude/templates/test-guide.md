<!--
Test guide template (/test-guide). Copy next to the plan file: <id>-plan.md -> <id>-test.md (same folder, not
committed). Written for someone who uses the program but does not read code. Headings and text in the developer's
language; no tool reads this file, so there are no marker comments.
Part A goes to the person who tests; Part B is a short text the developer may send to the customer.
Delete this comment in the copy.
-->

# <id> — <title in the user's words>

## Part A — for the person who tests

### What was reported

One or two sentences, in the words of the person who reported it.

### What changed

What the program does differently now, as the user sees it. No routine, table, field or file names.

### Before you start

- **Version:** which build to test (the developer fills this in when handing it over).
- **Data:** which database / company / period.
- **What you need:** the kind of record the test needs and how to find or create one on screen.
- **Write down first:** a value to note before step 1, if the steps compare with it.

### Steps

One action per step. After each action, what you should see — and what you would have seen before the fix.

1. Open **Menu** > **Submenu** > **Item**.
   You should see: ...
   Before the fix: ...
2. ...

### Also check

Things next to the change that must still work as before, each as one action and what you should see.

1. ...
   You should see: ...

### If something is different

Stop at that step and note: the step number, what you saw instead (a screenshot helps), and which record you used.
Send it to <who>.

### Result

| Step | OK / not OK | Note |
|---|---|---|
| 1 | | |

## Part B — short note for the customer

Three to six sentences: what was wrong, what is different now, how to see it in two or three steps. No record numbers,
no names, no internal terms.
