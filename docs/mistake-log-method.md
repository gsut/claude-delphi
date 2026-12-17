# Mistake log — method

How the mistake log (`mistake-log.md`) is kept. This document is not loaded into the session; the log itself carries
only a short summary of these rules, so that the text loaded every session stays short.

## Why a separate log

Adding a sentence to `CLAUDE.md` after every mistake soon stops working: the file grows, rules repeat each other, and
"be careful" sentences change nothing. The log avoids this with four rules:

1. **Every item is a rule + a check.** A check is a concrete step whose execution can be seen ("show it with `grep`",
   "run this query", "ask this"). "Be careful" is not a check.
2. **It stays short.** The log is loaded at the start of every session (`@docs/mistake-log.md` from `CLAUDE.md`). The
   story behind each item — date, job, what happened, who found it — lives in a separate source file that is not
   loaded.
3. **Merge before adding.** A new repeatable mistake is first compared with existing items: if it fits one, that
   item's check is strengthened; otherwise it is added as one rule + one check. A one-off accident is not added.
4. **A mistake a pattern can catch goes into a hook, not the log;** a job with known steps goes into a skill. The log
   is only for mistakes that need judgement.

Review it monthly with the developer; delete items that turned out to be useless. Item numbers never change (other
documents refer to them); merged items keep their old numbers in square brackets. The AI only **proposes** deleting an
item or loosening a check; the developer decides at the monthly review. A check shown wrong by a measurement is fixed
in the same turn and reported to the developer separately.

## Item template

```
**[n] <Rule: one sentence, imperative.>** <Optional one or two sentences of reasoning.>
*Check:* <step(s) whose execution can be seen>.
```

## The starter items

The items in `mistake-log.md` are the parts of a log that grew over months in a legacy Delphi + database project which
are not specific to that project. When you take them into your own log, make them concrete with your project's names.

Number 17 is not used: its two traps (nested `{ }` comments, E2555 in anonymous methods) are caught by the build check
and are described in `delphi-pitfalls.md` §26.
