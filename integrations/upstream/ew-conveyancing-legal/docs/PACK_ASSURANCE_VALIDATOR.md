# Deterministic legal pack completeness audit (0.5.4)

## Purpose and limits

This is a mandatory **record-level** pre-delivery audit for substantial conveyancing legal packs, auctions, development acquisitions, or a source-based supervising solicitor email. It checks record structure and internal consistency. It **does not read or authenticate the original pack**, check whether a page was *truly* read, decide whether a covenant binds land, establish the current law, or replace human legal supervision. The legal professional remains responsible for verifying all documents and conclusions.

No client file, identity document, personal data, lender credential or privileged content may be stored in the distributed plugin package, committed to a public repository or provided in a test fixture. Use the firm's approved private workspace for matter records and output.

## Workflow

1. Register **all** uploaded files in `documents` with unique IDs and actual page coverage. Add outstanding referenced deeds as `status: missing`. Review schedules, scanned annotations, plans, signature and execution pages visually and record those page numbers.
2. Use local ingestion where permitted: `conveyancing-pack-ingest /approved/private/pack --output /approved/private/inventory.json`. It computes SHA-256 directly and optionally determines PDF page counts with `pypdf`. It **never marks pages reviewed**, determines legal significance or replaces visual inspection. `source_path` must be relative to that approved pack root. For duplicate verification invoke `conveyancing-pack-audit ... --source-root /approved/private/pack`: it rehashes bytes of the duplicate and registered canonical original, rejects self/circular/invalid targets, mismatched hashes and inaccessible files. Without `--source-root`, a duplicate claim blocks completeness. Byte-identical files can still represent distinct evidential roles, while distinct hashes do not necessarily imply different legal substance.
3. Extract each material issue to `findings` with exact original source locator, risk, evidence status, action, enquiry and mapping to detailed report and final email or numbered attachment.
4. For auction work, populate **every** `AUCTION_CONTRACT_TOPICS` field; use `evidenced`, `not_applicable` with reason, or `unverified` with action. A genuinely unverified contractual term blocks completion of the review, although an explicitly qualified provisional email may still be produced.
5. Populate every operative completion scenario in `deadline_calculations`. The local calculator uses an **exclusive** triggering date and excludes Saturdays, Sundays, and only those bank holidays supplied in `excluded_bank_holidays`. Verify holiday lists and contractual counting definitions against applicable authoritative sources. Do not use arithmetic output as evidence that an actual exchange occurred.
6. For each material unit in a multi-unit property, populate `unit_register.expected_units` and `entries`: each of `epc`, `occupation`, `title_or_lease`, `planning` and `drainage` requires evidenced document IDs or an explicit reason for inapplicability. Mark gaps missing/unverified. Register each actual EPC and other time-sensitive source in `time_sensitive_documents` with supported expiry dates, original page locators and resolution evidence when necessary. Expiry on or before an illustrative completion date is flagged for review; it is **not automatically** a legal completion prohibition.
7. Record actual email body and referenced schedule in `report_artifacts`. A mere email paragraph pointer or `[F-xx]` tag is insufficient. The tag must be followed by the registered source-based substantive assertion. For auction terms use `[CT:topic]` next to the term; an attached schedule must be specifically identified in the email. Draft an exhaustive referenced schedule with `--generate-schedule`, then review and append the actual final attachment text to the record.
8. Reconcile numerical schedules using `financial_checks` with signed decimal-string `amounts` and `expected_total`. The validator checks exact arithmetic with `Decimal`; source figures still require manual verification. Populate the nine required report section locators and the email section if requested; append explicit `limitations` even when empty.
9. Run the CLI, inspect errors and correct original document **evidence or report omissions**, not merely the record. Record the actual result and provide it with the final assessment.

Run in a Python environment with the plugin installed, or with `PYTHONPATH` set to the plugin's `src` directory:

```bash
python -m conveyancing_skill.pack_ingest /approved/private/pack --output /approved/private/inventory.json
python -m conveyancing_skill.pack_assurance /approved/private/review.json --source-root /approved/private/pack --generate-schedule /approved/private/draft-schedule.md --output /approved/private/audit.json
# If installed via the package entry point:
conveyancing-pack-audit /approved/private/review.json --source-root /approved/private/pack --output /approved/private/audit.json
```

Exit codes: `0` means **mechanical record checks passed**; `1` means incomplete record or substantive review gaps explicitly recorded; `2` means invalid input or inaccessible file. A pass results in `PREPARED FOR SUPERVISING SOLICITOR REVIEW`, *not* legal sign-off.

## Limitations of machine checking

- Required fields and page count evidence are attested by the reviewer, not independently validated against the original file. A fabricated or incorrectly entered record can falsely pass.
- With --source-root it recomputes file hashes from the approved directory and checks claimed duplicate files against their actual originals. The separate ingestion command can compute hashes; neither tool authenticates signatures or establishes that file contents are legally complete.
- It does not verify that extracted contractual values are accurate or that the local authority planning history is complete.
- Its business-day arithmetic cannot determine the contractual meaning of "business day", time-of-day effects, agreed extensions or the correct holiday list. These must be established separately.
- It compares the actual email and schedule text against registered finding markers and matching substantive excerpts. This is only mechanical text correspondence, not a semantic/legal correctness check; an inaccurate source record can still produce a superficially complete schedule.
- An incomplete pack can still support a clearly qualified provisional report. Do not hide findings simply because this gate fails.
- When code execution is unavailable, include the words **PROGRAMMATIC VALIDATION NOT RUN** and do not claim the pack was fully assured.

## Synthetic non-client tests

`python -m unittest discover -s tests -v`

Tests cover the previous 20 scenarios plus real-file duplicate SHA verification, false/circular duplicates, path traversal, expiry conflicts, multi-unit omissions, superficial correspondence markers and read-only ingestion. All tests use synthetic data. Do not mistake passing synthetic tests for a successful review of any real matter.

An auction with more than one possible contract date must list **every** `possible_trigger_dates` value and a corresponding scenario in `deadline_calculations`. Material contractual fields also require an `email_location` or `attachment_location`.
