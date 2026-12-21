# Technical source review: issue #55 — `hmlr-notice-2-s91`

Review date: 19 December 2026 (UTC). Jurisdiction: England and Wales.
Issue: https://github.com/tarunag10/ew-conveyancing-legal/issues/55 — open; no comments.
Technical disposition: page timestamp changed on 15 December 2026; the current Notice 2 text matches the repository's 2 December 2026 source review, and no substantive change to Notice 2 was identified.
Qualified practitioner decision: pending; reviewer and approval date unassigned. This is not legal approval or a solicitor's sign-off.

## Alert and current baseline

- Pinned `main` reviewed: `5cc18f4e97e10ca47c9a776e0674be52278d1294` (tree `d59c7f472acdee81c5163a7321b0e8829b8452e3`).
- Source ID: `hmlr-notice-2-s91`; official URL: https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003/notice-2-under-rule-54c-of-the-land-registration-rules-2003-documents-in-electronic-form-purporting-to-effect-registrable-dispositions .
- Alert observed: 18 December 2026 at 00:29:39 UTC. Earlier fingerprint: `govuk-content-v1:56f30064bfdcf0d6404d2b1dc13d748f0931d0c52ac5cb2eb7829ba38edb8d85`. Latest fingerprint: `govuk-content-v1:9e8679ef88c40783ee0bd57346ef69a1c91b2d2fc6e640fcb209c2dc49027c20`.
- Technical check URL: https://www.gov.uk/api/content/government/publications/notices-under-the-land-registration-rules-2003/notice-2-under-rule-54c-of-the-land-registration-rules-2003-documents-in-electronic-form-purporting-to-effect-registrable-dispositions . Fetched 19 December 2026; HTTP 200, mode `govuk-content-v1`, and fingerprint matched the issue's latest fingerprint.
- No issue comment, closure, source-index edit or rule change was made by this review.

## Comparison with the official notice

The current GOV.UK Content API record shows `public_updated_at` and `updated_at` of 15 December 2026 at 15:00 UTC (updated 02 seconds later), and the HTML page displays “Updated 15 December 2026”. No notice-specific change note appears on the page.

The parent collection, https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003 , was also updated on 15 December 2026 at 15:00 UTC. Its visible update history for that date says: “Publication of new notice 29 which deals with electronic applications to remove the name of a deceased joint proprietor from the register.” Notice 29 is effective 16 December 2026 and was added to the same publication collection. There is no change note saying that Notice 2 was amended.

The current Notice 2 text was checked in full. It still:

- gives the notice under rule 54C of the Land Registration Rules 2003 and makes it current on and after 06:30 on 1 June 2026, replacing Notice 2 of 20 May 2025;
- requires a transfer of a registered estate or charge to use the appropriate rule 58 or rule 116 form with the stated Date and Execution panel changes and the Schedule signature block;
- requires a CH1 legal charge to replace the Date and Execution panels as stated and retain the stated borrower/lender execution wording;
- requires a prescribed clauses lease to replace clause LR1 with “Date and time when this document takes effect” and use the appropriate Schedule signature block;
- requires any other registrable disposition to state the date and time when it takes effect and use the appropriate Schedule signature block;
- requires all signatures to be qualified electronic signatures with embedded timestamps and long-term validation enabled, and the disposition to be effected by a single document signed by all parties by whom it purports to be authenticated;
- requires the application to be delivered through the Digital Registration Service or Business Gateway;
- retains the Schedule blocks A–D for an individual, UK or unregistered company, overseas company and limited liability partnership, and retains the 28 May 2026 signature of Nicola Muir.

This matches the Notice 2 summary and requirements recorded in `knowledge/practice/ELECTRONIC_SIGNING.md`, `knowledge/legislation/rules.json` and `docs/source-verification/2026-12-02-pg85-electronic-signing.md` (checked 2 December 2026). No new condition, effective date, form modification or signature block was found in the current text.

The repository source-index entry (last verified 2 December 2026) remains consistent with the current text. The source watch hashes the API record, including `public_updated_at`, so the collection-level timestamp change would change the fingerprint even without a change to the notice body. The earlier API snapshot was not available, so this record does not claim a byte-level body diff; it records the checked current text and the absence of any page-specific change note.

## Effect and repository impact

- No substantive legal change to Notice 2 was identified. The likely trigger is the 15 December 2026 parent-collection update that added Notice 29, not an amendment to Notice 2.
- No repository change is proposed by this review. If the reviewer confirms no legal change, only the source-index verification date need be refreshed under the normal review process.
- The current text remains unapproved pending qualified solicitor review; the related QES rules remain marked `official_source_checked; solicitor_review_pending` and `legal_reviewer_approved: false`.

## Remaining qualified-reviewer decisions

- Confirm with HMLR or an authoritative source whether Notice 2 was intended to change on 15 December 2026, or whether the page update was only a collection republish for Notice 29.
- Confirm the current Notice 2 text, currency and scope, including paragraph 4–10 requirements, the Schedule blocks, QES conditions and any transitional treatment.
- Decide whether any practice guidance, rule or source-index wording needs updating. If no legal change occurred, record that decision with reviewer name and date and close issue #55. Issue #55 remains open.
