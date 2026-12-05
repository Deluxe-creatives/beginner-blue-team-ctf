# Local defensive review

These six replicas implement intended protections from the start. They contain no event targets, flags, weaknesses planted for exploitation, or production data. Use them to review defensive controls and improve regression coverage, not to find an event flag. Do not expose this local teaching server to a network or use it as production infrastructure.

## Run from the repository root

Requires Python 3.10 or later, with no dependencies to install.

```sh
python3 -m starter.app
```

Open <http://127.0.0.1:8765>. Use the exact address; the server rejects other hosts. All six apps open without passwords. Invoice Desk opens as Alex (member), and Staff Portal opens as Sam (staff). Use the **Practice views** links on either page to switch between them. These are synthetic views for testing ownership and role checks, not real accounts or authentication. The apps are read-only; the feedback form previews text without saving it.

Run the baseline from another terminal:

```sh
python3 -m unittest starter.test_app -v
```

## Review assignments

| Team | Service | Invariant to verify | Legitimate behavior to preserve |
| --- | --- | --- | --- |
| Blue A | `/supply` | Search terms are data, not query structure | Case-insensitive search returns matching names |
| Blue A | `/invoices` | Only the simulated owner view can read an invoice | A member can list and open their own invoices |
| Blue A | `/backups` | Maintenance status does not serve archives | Visitors can read public status |
| Blue B | `/documents` | Only registered public documents are served | The welcome document opens as plain text |
| Blue B | `/staff` | The server enforces the staff role for the selected practice view | Staff can open the dashboard |
| Blue B | `/feedback` | Feedback is displayed as literal text | Ordinary punctuation is preserved in the preview |

## What to submit

For each assigned app, identify the code enforcing the invariant and explain what the current tests establish and what they miss. Add at least one meaningful regression check not already covered, and show that the outcome is correct for both permitted and restricted behavior. Run the full suite after changes.

Submit the diff and a [defense submission](../templates/defense-submission.md) privately. In the report link field, use a coverage gap or review finding if no bug was observed. Use the [bug and incident report](../templates/incident-report.md) only when you have an actual finding or trainer-supplied incident evidence. Don't invent an incident or claim you fixed a weakness the starter didn't have. The organizer will say which exercise and scoring rules apply; local work does not affect live availability scores.
