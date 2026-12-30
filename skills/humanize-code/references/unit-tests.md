# Unit tests

## What to cover

For each function with logic, go through this list and write a test for every line that applies:

| Case | Example |
|---|---|
| Normal use | A typical input gives the expected result |
| Limits | Exactly at the threshold, one below, one above |
| Nothing | Empty list, empty text, zero, missing value |
| Wrong input | Bad format, impossible date, unknown name |
| Failure | The network, file or service it depends on fails |
| Order and repeats | Unsorted input, duplicates, the same call twice |
| Old bugs | Every bug found in the code or its history that is already fixed |

Test what the function promises, not how it does it. A test that breaks whenever the inside is
tidied up gets in the way of the next refactor.

Unit tests do not use the network, real time or the user's files. Pass those in, or replace them
with a small fake in the test. They should all finish in seconds, or people stop running them.

## Where they go

One test file per source file, with a matching name, in the order of the boxes in the README. If
the project already has another layout, follow that.

## Comments

The name says what is promised, as a sentence. The comment says why it matters, or what would go
wrong without it. Lay each test out as prepare, do, check, with a blank line between them.

```python
def test_reminder_is_not_sent_twice(self):
    # The script runs every morning. Without this check the customer would get
    # the same reminder every day until they pay.
    invoice = make_invoice(number=7, days_overdue=3)

    overdue = find_overdue([invoice], already_sent={7}, today=TODAY)

    self.assertEqual(overdue, [])


def test_invoice_due_today_is_not_overdue(self):
    # Limit case: the customer still has the whole day to pay.
    invoice = make_invoice(due=TODAY)

    overdue = find_overdue([invoice], already_sent=set(), today=TODAY)

    self.assertEqual(overdue, [])
```

- Start the file with a comment: what it tests, how to run it, what is faked and why.
- Write expected values out by hand. Computing them with the same formula as the code proves
  nothing, because both would be wrong together.
- One reason to fail per test. When it goes red, the name alone should say what is broken.

## README section

Add "Tests" right after "How the program works":

````markdown
## Tests

```bash
python3 -m unittest
```

Takes about a second and needs no network. CI runs them on every pull request.

| File | What it checks |
|---|---|
| `tests/test_reminders.py` | Which invoices are overdue, limits of the due date, no repeated reminders |
| `tests/test_mail.py` | Text of the e-mail, what happens when sending fails |

**Not covered:** delivery through the real mail server. Check it by hand with `--dry-run`.
````

Run the command exactly as the README gives it before committing. Always fill in "Not covered":
the reader needs to know where the tests stop protecting them.
