---
name: test-guide
description: Writes a test guide for a finished fix that someone who uses the program but does not read code can follow (steps with what to see, plus a short note for the customer). Only when the developer asks for it or said yes to the question at the end of /close-out; never start it on your own. Usage /test-guide <ticket id>.
---

# Test guide for a non-programmer

Job: $ARGUMENTS (if empty, the job closed in this session).

**Only with the developer's yes.** This command runs when the developer typed it, or answered the question at the end of
`/close-out` with a clear yes in this session. If you cannot point at that yes, stop and ask once; no answer, an unclear
answer or a change of subject means no.

The plan file's test steps are the developer's notes: record type, menu path, routine names. This guide is for the
person who tests the build before release — they know the program's screens, not its code — and for the customer. Nobody
runs the program while it is written: every step is derived from the code and the DFMs, so every name on screen is read
from the DFM or from the code line that sets it, never from memory (mistake log [8]).

## 1. Read the job

From the plan file (`<personal folder>/plans/<id>-plan.md`): the symptoms in the user's words (`plan:request`), what
changed (`plan:items`), the test steps of the removed-calls table (`plan:removed-calls`), the commit point
(`plan:commit-point`) and the developer's test steps (`plan:tests`). Without a plan file, write from the work done in
this session and say so in the report.

## 2. Screen facts from the DFM

For every menu item, tab, button and window the guide will name:

- the `Caption` in the DFM, exactly as written (non-ASCII letters are `#nnn` escapes there: decode them); when the
  caption is set in code (a menu built in code, a shared window that gets its title as a parameter), the evidence is
  the code line that assigns the constant;
- its parent chain (form → page → panel), which gives the path the tester clicks through;
- `Visible` / `Enabled` in the DFM, and run-time assignments that change them or the caption
  (`grep -n "<Name>\.\(Caption\|Visible\|Enabled\) *:="`);
- for the record type the test needs: that the changed line really runs for it (mistake log [9]).

Keep this as an evidence table for the report, **not** in the guide:

| Name on screen | Kind (menu / tab / button / window) | `file:line` | Visible when |
|---|---|---|---|

A name you cannot find in a DFM or in a code line that assigns it is not written into the guide as a name, not even
marked "unverified". This happens with text built at run time (tree nodes, list rows) and with controls that carry no
text (an icon button), also when a screenshot in the ticket or the team's own word for it seems to give the name.
Describe the thing by where it is and what it does ("the drop-down button at the top left of the list"), list it in
the report and ask the developer what it is called on screen. When only part of a caption changes at run time (a
letter or number added to a column title), write the part that stays.

## 3. Write the guide

Copy `.claude/templates/test-guide.md` to `<id>-test.md` next to the plan file and fill it in, in the developer's
language. If the project's `CLAUDE.md` names another format or place for the guide (HTML, because the text is pasted
into a ticket system that shows Markdown marks as plain characters), follow that; the checks of step 4 then count the
same things in that format.

Rules for the text:

- Every step is **one action** and then **what you should see**, under "Steps" and under "Also check" alike. A step
  with nothing to see is not a step. Pick one fixed phrase for "You should see:" in the guide's language and use it in
  every step; step 4 counts it.
- Every step also says what was seen **before** the fix, when the two differ.
- Names on screen exactly as on screen, in bold; in a path every name is bold on its own (**Menu** > **Submenu** >
  **Item**), so that each one can be matched to its evidence row.
- A text the program shows (a message, a hint) is copied from the code as it is, in quotation marks and not bold; it
  is not a name and gets no evidence row.
- No routine, table, field, flag or file name. A technical word is used only if it is written on the screen.
- The team's and the customer's words are not guessed (mistake log [13]): if you do not know what the users call a thing,
  ask.
- Part A names the **kind** of record and how to find one on screen; no record number, customer name or row content
  read from the database. Part B has none of these either, and no internal term.
- "Also check" comes from the removed-calls table and the other callers of the changed routines: what must still work.
- The guide never says "tested" or "works": it says what to do and what to see.
- A change the tester cannot see (copies merged, an internal clean-up) gets no step of its own; its "Also check" steps
  are the behaviour that must not have changed.

## 4. Check your own text

Show each of these, do not assert them:

- **No code words left:** search the guide for words that look like identifiers and for file and SQL words, e.g.
  `grep -n -E "\bT[A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*\b|\bT[a-z]+[A-Z][A-Za-z0-9]*\b|[A-Za-z0-9]_[A-Za-z0-9]|\.(pas|dfm|dpr|sql)\b|:=|\b(SELECT|UPDATE|INSERT|DELETE|WHERE)\b" <id>-test.md`
  (the class-name part wants a lower-case letter, so abbreviations in capitals that start with T do not hit). Add the
  project's own prefixes for units, data modules and database names. Every hit is either rewritten or kept with the
  reason "written like this on the screen" and its row in the evidence table.
- **Every name has evidence:** the number of distinct bold names in Part A equals the number of rows in the evidence
  table; list any that differ.
- **Every step can be judged:** the number of steps under "Steps" plus those under "Also check" equals the number of
  "You should see:" lines, counted by the fixed phrase.

The same session wrote and checked the text; that is a limit, not a second reading. Say so in the report.

## 5. Report

1. The path of the guide.
2. The evidence table of step 2.
3. **For the developer to look at once on screen before handing the guide out:** every button, menu item, column or
   window this job added or made visible (mistake log [16]) — the code says it is there; nobody has seen it.
4. Changes the tester cannot observe, and which "Also check" steps stand in for them.
5. Words you asked about, or still need the developer to confirm; and every thing the guide describes instead of
   naming, with why no name was found.
6. The results of step 4, as counts.

## Do not

- Write the guide into a document in the repository, a ticket or a message: the developer hands it out.
- Change the plan file's Test steps section; the guide is derived from it.
- Add steps to make the guide look thorough; a short guide someone follows beats a long one nobody does.
- Run the program or the build output.
