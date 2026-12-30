# The scheme in the README

Put the section after the introduction and usage, before deployment and other reference
material. If the repository holds several programs, give each its own section and put the file
name in the heading: "How the program works: `import.py`".

The section has four parts, in this order. Drop a part that would be empty.

1. **One sentence**: what the program does, for whom.
2. **In and out**: what it reads and what it produces.
3. **Logic tree**: the drawing. This is the main part.
4. **Decisions**: why the non-obvious branches are the way they are.

Use a plain text tree in a code block. It looks the same in an editor, a terminal and on GitHub.
Add a Mermaid flowchart only when the flow really jumps around (state machines, retries across
components) and a tree cannot show it.

## Notation

| Mark | Meaning |
|---|---|
| `1.`, `1.1` | Steps in the order they run. Use the same numbers in section headings in the code |
| `FOR EACH x` | Loop; the steps below it repeat |
| `IF … ?` with `yes ->` and `no ->` | Decision; show both branches |
| `ON ERROR ->` | What happens when the step fails |
| `[function_name]` | Where the step lives in the code |

Stop splitting when a box is a few obvious lines. The tree should fit on about one screen. If it
does not, keep the top level here and give each large part its own smaller tree below it.

Do not write line numbers in the README, because they go stale with the next edit. Function
names are enough.

## Worked example

A script that sends reminders for unpaid invoices:

````markdown
## How the program works

Every morning, sends one reminder to each customer with an overdue invoice.

**In:** `invoices.csv`, `sent.json` (reminders already sent)
**Out:** e-mails, updated `sent.json`

```
SEND REMINDERS                                         [main]
|
+-- 1. Load data                                       [load_invoices, load_sent]
|      IF sent.json is missing?
|         yes -> start with an empty list (first run)
|         no  -> read it
|
+-- 2. Pick overdue invoices                           [find_overdue]
|      FOR EACH invoice
|         IF paid, not yet due, or already reminded?
|            yes -> skip
|            no  -> keep
|
+-- 3. Send reminders                                  [send_reminder]
|      FOR EACH overdue invoice
|         send the e-mail
|         ON ERROR -> log it, go on with the next one
|         record it in sent.json
|
+-- 4. Report                                          [print_summary]
       print the number sent and failed
```

**Decisions**

- `sent.json` is written after every e-mail, not once at the end. If the script crashes halfway,
  the next run does not send the same reminders again.
- One failed address does not stop the run, because the other customers still need theirs.
````

The code then follows the drawing:

```python
def main():
    # 1. Load data
    invoices = load_invoices(INVOICES_FILE)
    sent = load_sent(SENT_FILE)

    # 2. Pick overdue invoices
    overdue = find_overdue(invoices, sent, today=date.today())

    # 3. Send reminders. One bad address must not stop the others.
    failed = []
    for invoice in overdue:
        try:
            send_reminder(invoice)
        except MailError as error:
            failed.append((invoice, error))
            continue
        # Saved after every e-mail so that a crash cannot cause duplicates.
        sent.add(invoice.number)
        save_sent(SENT_FILE, sent)

    # 4. Report
    print_summary(sent_count=len(overdue) - len(failed), failed=failed)
```
