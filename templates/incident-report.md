# Bug and incident report

Submit one report per assigned service through the organizer's private channel. Report the **bug** (the weakness) separately from the **incident** (what the evidence shows happened). A bug can exist without evidence that anyone used it. Never include flags, credentials, session values, or personal data.

## 1. Identification

| Field | Value |
| --- | --- |
| Title (service + unexpected behavior) | |
| Team / round / assigned service | |
| Reporter and contact | |
| Environment and version or build ID | |
| First observed (UTC) | |
| Status (suspected / confirmed / fixed / unable to verify) | |
| Related defense submission or diff | |

## 2. Expected vs. observed behavior

- **Expected:** What should the service allow or deny? Describe the user role, ownership, or other relevant precondition.
- **Observed:** What did the service return or do instead? Include the visible outcome and relevant status. Label whether you observed it directly or inferred it from organizer-provided evidence.
- **Scope:** Which users, records, or functions could be affected? What did you check that was *not* affected?

## 3. Evidence and timeline

| Time (UTC, or labeled estimate) | Event or observation | Source / reference | What it establishes |
| --- | --- | --- | --- |
| | | | |

For each reference, give a log source and request ID, a short redacted excerpt, an authorized screenshot, or a code location and revision. If you cite organizer-provided evidence, say so. If no incident was observed, state that explicitly. If sources disagree or timestamps are uncertain, explain the gap.

## 4. Root cause and impact

- **Affected code:** File, function, and revision. Explain which check or assumption failed and what should enforce it.
- **Observed impact:** What actually happened, according to the evidence?
- **Potential impact:** What else could be affected, under what conditions? Mark this as an inference, not an observed outcome.
- **Severity (low / medium / high):** Justify the rating using impact, affected scope, and relevant prerequisites. Note what could change the rating.

## 5. Response and follow-up

- **Containment:** What should the organizer do now, if anything? Note any impact on legitimate use.
- **Proposed fix:** Summarize the change and link to the private [defense submission](defense-submission.md).
- **Verification:** Name the legitimate behavior and defensive checks to run after the fix. Record results or label them as pending.
- **Open questions:** List missing evidence, remaining risks, and who should follow up if known.
