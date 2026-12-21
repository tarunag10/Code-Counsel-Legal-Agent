# Technical source review: issue #54 — `hmlr-notice-1-digital-mortgages`

Review date: 19 December 2026 (UTC). Jurisdiction: England and Wales.
Issue: https://github.com/tarunag10/ew-conveyancing-legal/issues/54 — open; no comments.
Technical disposition: page timestamp changed on 15 December 2026; the current Notice 1 text matches the repository's 2 December 2026 source review, and no substantive change to Notice 1 was identified.
Qualified practitioner decision: pending; reviewer and approval date unassigned. This is not legal approval or a solicitor's sign-off.

## Alert and current baseline

- Pinned `main` reviewed: `5cc18f4e97e10ca47c9a776e0674be52278d1294` (tree `d59c7f472acdee81c5163a7321b0e8829b8452e3`).
- Source ID: `hmlr-notice-1-digital-mortgages`; official URL: https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003/notice-1-hm-land-registry-network-services-creation-and-registration-of-digital-mortgages .
- Alert observed: 18 December 2026 at 00:29:39 UTC. Earlier fingerprint: `govuk-content-v1:890e2e937e9e1bea14962a13bb50d6284e22adebcdc2f2709d2959818a0d137c`. Latest fingerprint: `govuk-content-v1:6b6e131b222f50057b418962ba1048fc40a5e49d6c1ed403d30d459c6c41f160`.
- Technical check URL: https://www.gov.uk/api/content/government/publications/notices-under-the-land-registration-rules-2003/notice-1-hm-land-registry-network-services-creation-and-registration-of-digital-mortgages . Fetched 19 December 2026; HTTP 200, mode `govuk-content-v1`, and fingerprint matched the issue's latest fingerprint.
- No issue comment, closure, source-index edit or rule change was made by this review.

## Comparison with the official notice

The current GOV.UK Content API record shows `public_updated_at` and `updated_at` of 15 December 2026 at 15:00 UTC (updated 02 seconds later), and the HTML page displays “Updated 15 December 2026”. No notice-specific change note appears on the page.

The parent collection, https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003 , was also updated on 15 December 2026 at 15:00 UTC. Its visible update history for that date says: “Publication of new notice 29 which deals with electronic applications to remove the name of a deceased joint proprietor from the register.” Notice 29 is effective 16 December 2026 and was added to the same publication collection. There is no change note saying that Notice 1 was amended.

The current Notice 1 text was checked in full. It still:

- gives the notice under rule 54C of the Land Registration Rules 2003 and makes it current on and after 06:30 on 1 June 2026, replacing Notice 1 of 17 January 2019;
- preserves the saving for digital mortgages completed before 1 June 2026 and the transition for mortgages prepared before that date;
- limits creation to a person with Business Gateway access using the HMLR digital mortgage API, instructed by a lender with an eMD reference;
- limits making effective to a subscriber with a current full network access agreement, using the API, as lender or a person nominated by the lender or its agent;
- keeps the conditions in paragraphs 11–27: approved counter-fraud network membership, whole of a single registered title, no body corporate borrower or joint borrower, remortgage with discharge of an existing charge, first charge, borrower(s) as registered proprietor(s), authentication through HMLR's “Sign your mortgage deed” service, personal authentication after identity checks, notification making the charge effective, and Business Gateway registration;
- retains the same execution, notification, evidence and application requirements.

This matches the Notice 1 summary and conditions recorded in `knowledge/practice/ELECTRONIC_SIGNING.md`, `knowledge/legislation/rules.json` and `docs/source-verification/2026-12-02-pg85-electronic-signing.md` (checked 2 December 2026). No new condition, effective date or form requirement was found in the current text.

The repository source-index entry (last verified 2 December 2026) remains consistent with the current text. The source watch hashes the API record, including `public_updated_at`, so the collection-level timestamp change would change the fingerprint even without a change to the notice body. The earlier API snapshot was not available, so this record does not claim a byte-level body diff; it records the checked current text and the absence of any page-specific change note.

## Effect and repository impact

- No substantive legal change to Notice 1 was identified. The likely trigger is the 15 December 2026 parent-collection update that added Notice 29, not an amendment to Notice 1.
- No repository change is proposed by this review. If the reviewer confirms no legal change, only the source-index verification date need be refreshed under the normal review process.
- The current text remains unapproved pending qualified solicitor review; the existing rule `r-hmlr-notice1-digital-mortgage` stays marked `official_source_checked; solicitor_review_pending` and `legal_reviewer_approved: false`.

## Remaining qualified-reviewer decisions

- Confirm with HMLR or an authoritative source whether Notice 1 was intended to change on 15 December 2026, or whether the page update was only a collection republish for Notice 29.
- Confirm the current Notice 1 text, currency and scope, including the rule 54C conditions and any transitional treatment for mortgages affected by the 15 December update.
- Decide whether any practice guidance, rule or source-index wording needs updating. If no legal change occurred, record that decision with reviewer name and date and close issue #54. Issue #54 remains open.
