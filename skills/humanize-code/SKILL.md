---
name: humanize-code
description: Refactor existing code so a person can follow it from top to bottom, the way programmers worked when they designed on paper first. Reads the code, draws the program's logic tree in the README, annotates it, refactors to match the tree, comments the code generously (what, why, purpose), proves that behaviour and performance have not changed, then adds commented unit tests in their own pull request and merges. Use when the user asks to humanize code, make code readable, logical or well commented, clean up messy or AI-generated code, or document a program's structure. Czech triggers - "humanize code", "zlidšti kód", "udělej ten kód čitelný", "okomentuj a zrefaktoruj", "ať to vypadá jako od programátora".
---

# Humanize code

Make the code logical and readable for a human. The goal is not to disguise who wrote it:
never add fake typos, fake history or invented author notes.

Programmers used to design on paper before typing. They drew the whole program as one box,
split it into a few smaller boxes, split those again, and stopped when each box was simple
enough to write down. The code was then a transcript of the drawing. Work the same way: the
README holds the drawing, and the code follows it box for box.

Do the eight steps in order. Each one depends on the one before it.

**Scope:** the files the user named. If they named none, use the program's own source code and
leave out generated files, vendored code, lock files and data. If the program is too large for
one reviewable change, tell the user which part you are starting with and do that part.

## 1. Read the code

Read every file in scope in full, plus whatever calls it: other modules, CI workflows, scripts,
templates. Find out:

- what goes in, what comes out, and what it touches on the way (files, network, environment)
- what others rely on: function names, CLI arguments, file formats, exit codes, log lines
- which odd-looking lines are there for a reason; check `git log` and `git blame` before
  calling something pointless

**Record the baseline now, before any edit.** Once the code has changed, there is nothing left
to compare it with. In a temporary directory outside the repository, save:

- a copy of the original source
- the result of the existing tests, including the ones that already fail
- real outputs for real inputs, including at least one error or edge case
- run time of the main path, several runs, and peak memory if the program handles a lot of data

If the program needs a network, secrets or a database, replace those at the edge with a small
fake and run the real logic against it. Never test against production.

**Check the baseline itself.** Read the saved outputs and confirm each run reached the path it
was meant to test; if a broken fake makes everything fail, old and new will match for the wrong
reason. Run the original twice and note what differs by itself (times, random values), so it is
not mistaken for a change later.

## 2. Draw the scheme in the README

Read `references/readme-scheme.md` for the format and a worked example. Add a "How the program
works" section to the project's existing README and leave its other sections alone. Create a
README only if there is none.

Draw a better structure for the *same* behaviour. The README must be true: if the program has a
bug, do not draw the behaviour it was meant to have. Good boxes:

- each box does one job, and you can name it with a verb and a noun ("Download photos")
- a box splits into about two to six smaller ones; more means a level is missing
- boxes read top to bottom in the order things happen
- every decision and loop is visible, with what happens on each branch
- names come from the problem ("issue", "price"), not the machinery ("handler", "data2")

## 3. Annotate the scheme

Go through the drawing with a pencil, still without touching the code. For every box, note its
purpose and which function will hold it. For every decision, note why it is made that way.

Separately, list what will change against today's code and why, for example "`main()` does
five jobs, split into five". This list is working material for you and the final report. It
does not go in the README, which describes the program as it is and not its history.

Then check the drawing against the code: every branch, error path and side effect found in
step 1 needs a place in it. Something missing means the drawing is wrong. Fix it now, while
that is cheap.

## 4. Refactor to match the scheme

Transcribe the drawing, in the same order, so a reader can hold the README beside the file and
follow both. A box normally becomes one function named after it; a box with two distinct parts
may have two. Small helpers used by several boxes go into one "Shared helpers" section and are
not drawn in the tree.

- Work in small moves and run the checks after each one.
- The main function should read like the top level of the drawing.
- Handle special cases early and return, so the normal path stays unindented.
- Name constants that carry a meaning. Leave `0`, `1` and `""` alone.
- Follow the project's existing style, language and tools. Add no dependencies.
- Do not add layers, classes, options or patterns the drawing does not need. Three plain lines
  are easier to read than a clever abstraction. A short function that is already clear stays.
- Keep everything others rely on (step 1) unchanged.
- Before retyping a line, look for characters you cannot see, such as non-breaking spaces. Write
  them out (`\u00a0`) with a comment, so that the next person does not lose them either.

If the code shows that the drawing was wrong, correct the drawing first, then the code.

**Bugs you find:** a refactor must not change behaviour quietly. Keep the behaviour, and report
the bug with its file and line. Fix it only if the user asked for fixes, as a separate change.
If the bug would surprise a reader, a comment may state what the code really does. Removing
unused code is fine; if that changes even an unlikely case, say so in the report.

## 5. Write the comments

Comment generously: someone new to the project should be able to read the comments alone and
understand the program. Use the language the project's comments already use.

| Where | What to say |
|---|---|
| Top of file | What the program is for, who runs it and when, what it reads and writes |
| Section of a file | A heading matching the box in the README |
| Function | Its purpose, what it takes and returns, how it fails, side effects |
| Constant | What it controls, its unit, why it has this value |
| Block inside a function | What this step achieves, before the step |
| Unusual line | Why it is there and what would break without it |

Many comments, but each must tell the reader something the line itself does not:

```python
# BAD: repeats the code
# Increase the page by one
page += 1

# GOOD: gives the purpose and the reason
# GitHub returns at most 100 issues per page, so a shorter page is the last one.
if len(batch) < 100:
    return issues
```

Write a reason only if you know it from the code, history, documentation or the user. If you
cannot find out why something is there, say so in the comment ("Reason unknown; removing it
changes X") instead of inventing one. Keep existing comments that are still true, and correct
the ones that are not. Do not write comments about the refactoring itself ("moved from main").

## 6. Test that it still works

Run this on the final code, after the comments are in, because small edits slip in with them.
Compare against the baseline from step 1:

1. **Tests:** the existing tests give the same result as before. Never weaken a test to pass.
2. **Outputs:** the same inputs give identical outputs. Use `diff` or `cmp`, not your eyes.
3. **Edges:** error paths and empty input behave as before, including messages and exit codes.
4. **Performance:** measure run time and peak memory of old and new the same way, on the same
   machine, alternating runs. A difference within the noise is fine. If it is worse beyond
   that, find out why and fix it.
5. **Scheme:** walk through the README box by box. Each box has its function, each function
   outside the shared helpers has its box, and names and order agree.

Before trusting a comparison, compare the old version with itself. Whatever differs there (times,
random ids, half-loaded pictures) is noise; remove it from the capture or know how big it is.
Then explain every other difference. Do not wave one through because it looks harmless.

If the source is compiled or downloaded at run time (JSX in the browser, big scripts), its length
itself costs time. Measure the whole load, not just the functions.

Keep the comparison script out of the repository and describe it in the report. It compares old
with new, so it is worthless once the old version is gone. The lasting tests come next.

## 7. Write the unit tests

Now that every box is a separate function, each can be tested alone. Be thorough, like a
programmer who does not trust their own code. Read `references/unit-tests.md` for what to cover,
how to comment tests and what the README says about them.

- Every function with logic gets tests. Functions that only display or pass data on do not need
  their own; one test that the whole thing runs is enough for those.
- Use the project's test framework. If it has none, use the one built into the language
  (`unittest`, `node --test`, `go test`, …) so that nothing new has to be installed.
- **Prove that each test can fail:** break the code it covers, see the test go red, restore it.
- If CI does not run the tests, add them to it. A test nobody runs is only decoration.
- The tests describe today's behaviour. If one shows a bug, report it as in step 4; do not
  write a test that quietly declares the bug correct.

## 8. Pull requests and merge

Make two pull requests, so that each can be read for what it is:

1. **Refactor:** README scheme, code and comments. The description says what was compared.
2. **Unit tests:** tests, the README section about them and the CI change. Nothing else. Start
   it from the refactor, and keep any change to the code itself out of it.

Read your own diff once more, as a stranger would, before opening each one. Then merge the
refactor first and the tests second, each only when its checks are green and it has no
conflicts. After the merge, run the tests once more on the main branch.

Do not merge if the user asked you not to, if the repository requires a review you cannot give,
or if someone else has changed the same code meanwhile; say what it is waiting for. If merging
deploys the project, tell the user, and check afterwards that the live version works.

## Report

Tell the user briefly:

- what is different in the structure and why
- what was compared and the result, with old and new run time and memory
- how many unit tests there are, what they cover and how to run them
- both pull requests and whether they are merged
- what could not be tested, stated plainly
- bugs found and left alone, with file and line in the new version
