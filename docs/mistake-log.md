# Mistake log

A list of **repeatable** mistakes the AI makes in how it works; pitfalls of the code base live in `delphi-pitfalls.md`.
Every item is a rule + a check whose execution can be seen ("be careful" is not a check). When adding: merge into an
existing item first; a one-off accident is not added, and a mistake a pattern can catch goes into a hook. Only the
rule and the check go here; the story goes into the separate source file. Item numbers never change. Deleting an item
or loosening a check is only proposed to the developer; a check shown wrong by a measurement is fixed in the same turn
and reported separately. Why and how: `mistake-log-method.md` (not loaded).

## Starter items

### Diagnosis and measurement

**[1] Measure first, then fix; show the experiment that tells the hypotheses apart.** A consistent story built from
code and "the numbers add up" are not evidence. Read the symptom word for word ("cannot be selected" ≠ "is not
visible").
*Check:* if the diagnosis rests on code, propose a measurement line or a single-variable experiment before fixing. It
must not change the measured variable as a side effect, and it measures the user's path: a documented command is tried
exactly as written (redirection and pipe included) and its output fed to the next step (`delphi-pitfalls.md` §27).
"Slow because of X" with no counter or experiment that tells it apart → add that measurement first. "Coincided with
X" → read both events' times (file time, log, event log) and write them side by side.

**[2] Before interpreting a stored value, verify who wrote it and when.**
*Check:* before calling a value "corrupt" or repairing it, list every writer of the column
(`grep -n "<Field>.Value :="`, stored procedures, triggers), including assignments on the opening path of the screen
that reads it. When the row was written: PostgreSQL — `xmin` (shared within a transaction; compare with rows of known
date); SQL Server — a `rowversion` column, if any; MySQL / MariaDB, Firebird — no general equivalent: a "modified at"
column, a trigger or the binary log / trace. Before a script or procedure deletes rows because "no screen shows them",
search the screens showing the table for paths that create the missing link themselves (`OnNewRecord`, "insert if
missing" blocks: `grep -rn "<Dataset>\.\(Append\|Insert\)"`); if linking makes the row visible, add the link instead.
Try the deletion on a customer's file: mark the rows to be deleted by id, compare after the run.

**[3] Old–new comparisons are made only with exes built from the same source and run the same way.**
*Check:* before taking a baseline, ask which exe it is and compare its build time with the last commit. Before acting
on "the old one does not do it / the new one does", ask whether both were run the same way (IDE or standalone; same
parameters, database, steps).

**[4] Each symptom is measured separately in the data.**
*Check:* in the close-out report, each symptom on its own line: which measurement explains it? One without a
measurement is marked "explained from code, not verified in data".

**[5] Verify "none" and "this many" results.**
*Check:* before reporting absence, repeat the search case-insensitively and search the same way for a name known to
exist (0 there too = the method is broken). Output backing "none" or "only these" must not be cut by `head`: `| wc -l`
first; over the limit, narrow the search and read it all. Before reporting a number, check for duplicate lines
(`sort | uniq -d` prints nothing); when counting code, drop comment lines and open three results by hand. A query
counting the rows a stored procedure will touch copies its conditions from the procedure body, earlier steps' filters
included (temporary tables, status columns), and names the step it mirrors. When "this cannot happen" rests on a count
taken from one snapshot (highest number, row exists), list the user actions that change that count (delete, undo, reset,
re-import) and read the conclusion again for each.

**[6] A claim in a sub-agent's report is not presented to the developer as fact until you have verified it yourself.**
The report is another model's output: wrong things arrive with the same confidence.
*Check:* for every "the code does X" sentence carried from the report to the developer, open the file:line yourself
(is the call in a comment; what does the file on disk say; for "X is hidden / called", which branch or flag runs it).
An unverified claim is marked "reported by the review, not verified by me". Before saying "you can ship / commit this",
check whether a review that covers the change is still running; if so, write "do not ship before the review ends".

**[7] Analysis does not start without searching our own documents.**
*Check:* `grep -rn -i "<name>" docs/*.md` with the relevant unit / routine / table names; read the documents found and
mark each finding "already documented / new".

### Screens, paths and tests

**[8] Find the form, the button and its name from the opening path and the DFM; do not guess from names in code.**
*Check:* from the user's action (`OnClick` / `OnExecute`) find which form is `Create`d; check for a second form with a
similar name. Search run-time `Caption :=` / `Visible :=` assignments. For a test step, read the object's parent chain
in the DFM (form → tab → panel), its `Caption` **and** its `Visible`; if a sibling covers the same area (two
`alClient` controls, same position), show in code which one is hidden on that path — the one later in the DFM is drawn
on top. Where a test step or plan sentence expects a click or mouse behaviour, read the object's `On…` binding in the
DFM and the event body; a condition comparing coordinates (`PtInRect`, `ScreenToClient`) needs both sides in the same
parent's coordinates. Clicking an already checked radio button or an already selected node fires no event: the step
first moves to another option. For a step with Enter / Esc / Tab in a grid, read the grid's options and the columns'
`ReadOnly`: with "Enter as Tab" and one writable column, Enter moves to the next row and posts; Esc undoes nothing.

**[9] Before asking for a test, build a reachability table; show that the branch really runs on the test record.**
*Check:* for every button / menu that calls the changed routine, read the `Visible` / `Enabled` assignments; state
what a condition flag means from where it is assigned, not from its name (`grep -n "<Flag> *:="`). "Same output" is
accepted only after showing that the changed line runs for that record. If nothing sets the triggering flag, the path
is "unreachable". Read the event body of every intermediate button / menu a test step names: if it starts the very
calculation under test, it leaves the step; if the step edits a cell, show that the cell is unlocked on the test
record and that the value given changes the result (from the formula, with the expected new figure). The expected figure
is taken from the field the named window shows (net after deductions, rounded), not from an intermediate total. A change that opens a new write path (an editable cell, a menu or window that writes data) adds a
row for the project's read-only / protected modes: what happens on that path, and does the neighbouring screen's
protection apply the same rule? If screen behaviour was tried in a small test program, list the real program's state at
that moment and build it into the trial (active form, off-screen / hidden windows, number and position of monitors,
maximized state); every condition left out is reported as "not tried" when the developer is asked to test.

### Scope and generalisation

**[10] Before generalising a finding or stating a count, search the whole source; show every place with its line.**
*Check:*
- "The same pattern is also in X" → quote the line in X; "N copies" → the pattern is searched in the whole source.
- "Dead code" → list every call line with its branch, and show which body each is in by matching `begin`/`end` (in
  Pascal, nested routines can start at column 0). `tools/pas_callers.py` does this and lists code references, other
  `{$IF}` branches, DFM bindings, name strings and comments separately.
- Comments made stale by a behaviour change → open every call line of the function and the lines **above its
  declaration**; read the comment above each.
- Before a bulk fix, show the path that reaches each copy (DFM event binding or call); that list is the edit script's
  input. Copies with no path are reported as dead, not fixed.

**[20] Before removing, narrowing or conditioning a call, or choosing where a fix goes, read the caller side and
everything the old call did.**
*Check:*
- The plan has a table: each removed / narrowed / conditioned call → what the old call also did (when the condition is
  **not** met, before an early `exit`; side effects of `Close` or a cleanup) → test step. When a delete is narrowed to
  "only my rows", re-read the loops and queries that read the same table next. After the change, list the call names in
  the diff's removed lines (`grep "^-"`) and add the ones the table lacks.
- Before putting a fix next to one call, list all callers of the routine; if all share the defect, the fix goes inside
  the routine. Before changing a form's event handler, find every place that creates the form.

**[11] If an object's meaning will change, count the scope on four axes:** (1) calls — all spellings of the name;
(2) field accesses in the same routine after a call that changes position; (3) DFM bindings (`DataSource` /
`MasterSource` / `DataSet`); (4) places carrying the name as a string (`FindComponent`, templates, `FieldByName('…')`).
*Check:* confirm the count with a second method (`tools/pas_callers.py`, another pattern or `/review`). After every
change to a DFM `DataSource`, run `tools/dfm_field_check.py`. When a `Locate` / query is changed to read a different
row, list **every** field read from that row (the routine's return value included) and compare its value in the old
and the new row in the data. For every line that writes to a dataset (`.Edit` / `.Post`), show the call above it that
positions **that** dataset; rebuild this list when a dataset is split in two or a positioning call is removed. Before
saying what a component (a menu, a data source) is bound to, search the DFM by the
object's name, not by a property name (`grep -n "= <Name>$" <form>.dfm`: `PopupMenu`, `DropDownMenu`, `DataSource` …
all show up); every binding found goes into the plan.

**[12] In a "when did it break" range, look at your own changes first.**
*Check:* list all of your own changes in the range with files and dates (`git log --author`), then other people's;
first count the behaviour's counter in the logs day by day.

### The team's vocabulary and business rules

**[13] Do not guess the team's vocabulary or business rules.**
*Check:* if you are not sure what a field / state used in a decision means, ask; do not derive business rules from
data. Before writing a decision question, list who reads the field and what the old code does today; ask only if the
old behaviour cannot be kept. When the plan lists a deviation from the request, the delivery report says which note
has to go on **that** ticket, so the tester does not judge the work by the old text.

### Data and where the fix goes

**[14] Tie a lasting side effect to the commit point; enforce assumptions in code.**
*Check:* for a fix that changes data, find the form's save / apply point and compare the old value with the stored one
(tie it to a real difference, not to a click). An assumption written in a comment ("the table is unique", "the field
is filled") is also enforced in code (`LIMIT 1`, a constraint, a condition). An unmeasured assumption in the plan's
Assumptions section that a deleting / terminating / writing condition depends on ("a client opens one session") is
measured before the code; if postponed, the plan says "not measured, this condition depends on it" and the measurement
is the first test step. A condition that picks or sums rows by a flag (`is_leaf = 1`) is counted both ways on all the
data at hand: do all wanted rows carry the flag, and is every row with the flag a wanted one. A data-fix script writing to several tables first lists each target's triggers (`pg_trigger`,
`pg_get_triggerdef`); if a trigger writes to another target, order the statements and their conditions around it (a
condition also accepts the half-fixed state) and end with one query that shows all targets together. Before any script
(a trial script too) is handed over, **every** statement in it goes through `EXPLAIN` with the read-only user, and the
number tried equals the number in the script ("permission denied" = valid): column names in a PL/pgSQL body are only
checked when that line runs, so a script that parses is not a script that works.

**[15] Fix the source of a derived column BEFORE the derivation runs.**
*Check:* verify, in code order, who reads the field being fixed and whether that read comes before or after the fix.
When work moves to another moment (say from "theme is applied" to "window is resized"), search for assignments that
change each global / field it reads between the two moments (`grep -n "<Name> *:="`); if there is one, store the value
at the old moment and read it from there. When a **write** (saved state, a cache) moves to a less frequent moment, list
every place that reads what it writes and read what each does when the saved value is stale (does restoring a selection
fire an event that overwrites a global?). When an event handler calls a new routine that reads a dataset field, find
where the handler opens / positions that dataset (`grep -n "<DataSet>\.\(Open\|Locate\)"`) and put the call after it:
a field of a closed dataset raises no error, it reads as False / 0. Before saying what a loop over a dataset
(`while not eof`) writes, or adding code that relies on it, read the dataset's `Filtered`, `OnFilterRecord` and
`MasterSource` in the DFM and show the value the filter's flag has on that path: a filter can hide every row.

**[21] An index is not "only speed": it can change which row an unordered statement finds, in the old program too.**
*Check:* before adding an index, search the procedures and queries that read the table for unordered single-row picks
(`update … from` with several matches, `limit 1` without `order by`, `select … into`); compare the row each one picks
with the new index and without it (disable it with `column + 0`). If they differ, the new index also carries the
ordering columns of the index used today. To find out which row the program's statement picks, run the statement as it
is: an added `limit` or a shorter column list changes the order of rows that tie.

### Delphi and component behaviour

**[16] Innocent-looking reads, copies, locks and temporary changes in VCL / components have side effects.**
*Check:*
- Temporarily changed state (`Filtered`, `Enabled`, a global): save the previous value and restore it in
  `try … finally` (to the state it was found in, not to its default). List every property and dataset the routine
  changes: switching `Filtered` off leaves the `Filter` text, and the next `Filtered := True` applies it.
- `Edit` on an empty dataset calls `Insert` (`Data.DB` `TDataSet.Edit`); code that "only edits" can add a row.
- Before adding a lock (`BeginUpdate`, `DisableControls`), search the component source for the conditions it is used
  under.
- A cell lock given in a grid's `OnGetCellParams` (`Params.ReadOnly`) must also be given when `EditMode = True`: that
  is how EhLib asks for edit permission (`TAxisBarEh.CanModify`). `if EditMode then Exit` is only for colour and text.
  Test step: "double-click a locked cell and try to type".
- When a cell's background colour is turned into a font colour, check at every place that the cell has text at all (a
  field-less marker column has none; under a custom-drawn theme a checkbox or key-list column may have none either)
  and that no later assignment in the same event overrides the font colour; search both forms together
  (`Params.Background`, `Canvas.Brush.Color`).
- When you clear or change a component property, or wire an event, check in the component source whether the part's
  visibility depends on that property (an EhLib column's `EditButton` without an explicit `Visible` is shown only if
  the column has a drop-down form, `DefaultVisible`). A button you wired goes into the test instructions only after
  you saw it on screen.

### Writing to files and documents

**[18] Rules for writing Pascal — the tools check most of them.**
- Pascal / DFM files are changed with `tools/pas_edit.py`: it keeps the code page and CRLF, refuses an anchor that
  does not occur exactly once, can limit the search to one routine (copies of a routine carry the same anchor) and,
  with `additions_only`, refuses a change that would remove or alter an existing line. An anchor that ends with a line
  break matches only at the start of a line, so one that starts mid-line must not end with `\n` (the first thing to
  check when it refuses with "occurs 0 times").
- *Manual check:* before rewriting a file the developer has fixed on disk, read the on-disk version. After the edit,
  `git diff --ignore-cr-at-eol -- <file>` shows only the intended lines; the written text is verified with `grep`.
- *Git commands handed to the developer:* first find out who converts line endings (`git ls-files --eol`: `i/lf w/crlf`
  with no `.gitattributes` means the developer's Git client does it, not the command line). `git add` / `commit -a` on
  the command line then stores CRLF, the whole file counts as changed and a cherry-pick conflicts; use
  `git -c core.autocrlf=true add <files>`. Rehearse the sequence on copies **without** stripping line endings, and put
  a visible check with its expected output (`git log -2 --oneline`) before every tag, delete or push.

**[19] Close-out: is the fix active in the code, are the documents current?**
*Check:* show the fix line in today's source with `grep`; find other documents mentioning the subject with `grep -ln`
and list each in the report as "updated / not affected" (`/close-out`).
