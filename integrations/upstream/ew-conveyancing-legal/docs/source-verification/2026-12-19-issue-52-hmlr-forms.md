# Technical source review: issue #52 — `hmlr-forms`

Review date: 19 December 2026 (UTC). Jurisdiction: England and Wales.
Issue: https://github.com/tarunag10/ew-conveyancing-legal/issues/52 — open; no comments.
Technical disposition: publisher change confirmed in the forms collection; it is a reclassification and service change for the deceased joint proprietor (DJP) form, not a confirmed statutory amendment.
Qualified practitioner decision: pending; reviewer and approval date unassigned. This is not legal approval or a solicitor's sign-off.

## Alert and current baseline

- Pinned `main` reviewed: `5cc18f4e97e10ca47c9a776e0674be52278d1294` (tree `d59c7f472acdee81c5163a7321b0e8829b8452e3`).
- Source ID: `hmlr-forms`; official URL: https://www.gov.uk/government/collections/hm-land-registry-forms .
- Alert observed: 18 December 2026 at 00:29:39 UTC. Earlier fingerprint: `govuk-content-v1:3d3239c199e12414e7376ea9711553e9575490726ef093ae30620dfd7fc7999a`. Latest fingerprint: `govuk-content-v1:f6bc7f0da0a5ab4554e60e9b496cf973e4e9896cf3f3a5ad53be7980d8ccb29b`.
- Technical check URL: https://www.gov.uk/api/content/government/collections/hm-land-registry-forms . Fetched 19 December 2026; HTTP 200 and fingerprint matched the issue's latest fingerprint.
- No issue comment, closure, source-index edit, catalogue edit or rule change was made by this review.

## Comparison with the official collection

The collection API shows `updated_at` 17 December 2026 at 15:10 UTC, while `public_updated_at` and the visible change history still show 18 March 2026. The current collection has the same four groups: Where to send completed forms (1 document), Land registration forms (100), Land Charges forms (17), and Agricultural Credits forms (7).

A comparison with an archived copy of the collection from 5 December 2026 (Internet Archive snapshot `20261205152618`) found one listed item difference:

- **Before:** title “Deceased joint proprietor (DJP)”, dated 18 August 2026, type “Form”, linked to `/government/publications/deceased-joint-proprietor-djp`.
- **Now:** title “HM Land Registry: Deceased joint proprietor (DJP)”, dated 16 December 2026, type “Guidance”, linked to `/guidance/hm-land-registry-deceased-joint-proprietor-djp` in the current collection page's structured data. The old publication URL redirects to the new guidance URL.

Official DJP guidance checked 19 December 2026: https://www.gov.uk/guidance/hm-land-registry-deceased-joint-proprietor-djp . It was first published on 16 December 2026 at 10:00 UTC. It describes:

- an online application for members of the public to remove a deceased joint owner's name where a surviving owner remains;
- evidence of death (for example a death certificate scan or photograph, Maritime and Coastguard Agency death certificate or coroner's notice), a certified English or Welsh translation if needed, and a UK postal address for the updated official copy;
- no fee and about 20 minutes to use the online service;
- continued availability of the paper DJP form, sent with evidence of death to the standard HMLR address;
- professional customers being directed to HMLR digital services for business customers;
- an indicated processing time of around 6 months, with a possible request to fast-track (expedite);
- English and Welsh Word and PDF attachments.

Current English DJP attachments checked 19 December 2026:

| Attachment | URL | Size | SHA-256 |
|---|---|---:|---|
| Word | https://assets.publishing.service.gov.uk/media/6b1c1110aa474bcabefc4684/Deceased_joint_proprietor__DJP_.doc | 101,888 bytes | `c31b3ce624f0ae475cf0ab7fbf29a3a5cbaa31818790b108f3ce470f2cb65b63` |
| PDF | https://assets.publishing.service.gov.uk/media/6b1c111d32c9f5eec411ee73/Deceased_joint_proprietor__DJP_.pdf | 164,649 bytes | `b7e35cf55df7910fa8d51ba3d8d80a6e0447006fe00557800da13d3a6e4ee67d` |

The old publication URL now redirects, so the previous form binary was not compared with these current files.

Related official source checked: Notice 29, “Electronic application to remove the name of a deceased joint proprietor from the register (effective 16 December 2026)”, at https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003/notice-29-electronic-application-to-remove-the-name-of-a-deceased-joint-proprietor-from-the-register-effective-16-december-2026 . It was published 15 December 2026 and is made under rule 14 of, and Schedule 2 to, the Land Registration Rules 2003. It authorises an electronic digital DJP application on GOV.UK from 16 December 2026 and says the existing postal DJP form continues to be accepted. It sets service availability (09:00–17:00 each day, with next-business-day processing outside those times) and conditions for citizen customers.

## Effect and repository impact

- The change is a publisher restructuring: the DJP item moved from a publication listed as a form to guidance published 16 December 2026, alongside a new optional online route. Notice 29 says the paper DJP form still continues. This does not itself amend the Land Registration Rules 2003 or the prescribed form wording. No commencement or transitional provision changing existing DJP applications was identified in the checked guidance or Notice 29.
- In the repository, `knowledge/forms/catalogue.json` still lists DJP with `publisher_listed_date` `2026-08-18`, `status` `publisher_listing_checked_only`, `official_form_page_url` null and `practice_guide_source_id` `hmlr-pg8`. `docs/SOURCE_VERIFICATION_REPORT.md` and `knowledge/legislation/source-index.json` still show the earlier forms collection check (source index: 27 November 2026). No repository change was made by this review.
- Proposed follow-up after approval: update the DJP catalogue entry to the guidance date and URL, record the current attachment URLs and hashes, check whether the form wording/layout changed from the earlier binary, and decide whether to add guidance or Notice 29 material to the skill. A qualified reviewer must first confirm the legal and practice effect.

## Remaining qualified-reviewer decisions

- Confirm that the DJP change is a guidance and service update and does not alter the prescribed or designated form requirements, statutory deadline or procedure.
- Confirm the scope of the new online DJP route and the continued validity of the postal route, including who may use each route and any evidence conditions.
- Approve or reject the proposed catalogue/source-index updates and decide whether Notice 29 and the DJP guidance need new practice guidance or rules in the skill.
- Verify the current form binaries against the previous revisions before marking any form revision checked. Retain the evidence in approved private storage.
- Record the decision, reviewer name and date; only then update the legal review register and close issue #52. Issue #52 remains open.
