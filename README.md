# Beginner CTF: Blue Team

Your job is to investigate suspicious activity, fix the underlying problems, and keep the services working for legitimate users.

## Assignments

| Team | Owned services |
| --- | --- |
| Blue A | Supply Desk, Invoice Desk, Old Backups |
| Blue B | Document Desk, Staff Portal, Feedback Wall |

The organizer will privately provide your team assignment, round times, approved service links, starter materials, relevant log excerpts, and a submission channel. You do not need access to the organizer's host. Only the organizer reviews and deploys changes.

## Starter logs

Use your team's sample log pack to practice before live traffic is available:

- [Blue A — Supply Desk, Invoice Desk, Old Backups](evidence/blue-a-starter-logs.jsonl)
- [Blue B — Document Desk, Staff Portal, Feedback Wall](evidence/blue-b-starter-logs.jsonl)

Each pack mixes gateway traffic and selective app audit events. For each owned app, build a short UTC timeline, cite request IDs from both sources, and explain one plausible false lead. Distinguish the outcome you can verify from any impact you can only infer. A `200` alone does not prove a successful incident, and a shared IP does not establish identity.

These are simulated examples, not live Azure logs or evidence of actual incidents. The organizer shares redacted live excerpts privately when available.

## Run the six apps locally

The [defensive starter](starter/REVIEW.md) includes runnable source and regression tests for all six apps. It uses synthetic data and includes defensive checks to review. All six replicas open without passwords; Invoice Desk and Staff Portal use selectable practice views to demonstrate access rules. This is not the live event stack.

From the repository root, run `python3 -m starter.app` and open <http://127.0.0.1:8765>. Run the checks with `python3 -m unittest starter.test_app -v` (Python 3.10+).

## How to take part in a live round

1. **Establish normal behavior.** On your assigned services, record what legitimate requests should return. Use only organizer-approved access and lab data.
2. **Investigate.** Review the supplied source and logs. Record times in UTC, keep facts separate from hypotheses, and identify the affected code and root cause.
3. **Propose a fix.** Submit a focused diff against the version you were given. Explain why the change fixes the problem and show that normal behavior still works. Identify any limitations or checks the organizer needs to perform. Do not deploy or restart a service yourself.
4. **Submit privately.** For each owned service, send one [defense submission](templates/defense-submission.md), one [bug and incident report](templates/incident-report.md), and the diff. Label revisions and submit before the organizer's announced deadline. If you have no direct evidence of an incident, say so rather than inventing it.

## Scoring

Blue has its own ranking. Each team can earn **275 points**: up to **50** per defense, **25** per incident report, and **50** for functional availability across its three owned services during the scored window. A defense must preserve legitimate behavior to qualify. Availability means the service works as intended, not just that it responds.

## Scope and evidence handling

- Work only on your assigned services in the event environment. No scanning, credential attacks, denial of service, destructive testing, or automated brute force. Keep requests below one per second; automation requires organizer approval. Stop testing at ceasefire.
- Do not open public issues or pull requests for submissions. Keep source supplied for the round, logs, incident details, diffs, access URLs, and credentials in the organizer's approved private channel. Redact flags, credentials, and session values before submitting evidence.
- If you encounter data outside the exercise, stop and tell the organizer privately.
