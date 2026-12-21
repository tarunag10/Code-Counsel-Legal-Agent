# HM Land Registry, Land Charges and corporate security filings

**Load when:** TR1, TP1, AP1, FR1, DL, CH1, DS1, DS2, K15, OS1/OS2, restrictions, prescribed forms, requisitions and charge registration.

For any electronic execution method, first use `knowledge/practice/ELECTRONIC_SIGNING.md`. Do not conflate a deed executed through Mercury/CCES under PG82 with a non-deed Notice 2 QES dispositionary document under LRA 2002 s91 or with the separate Notice 1 digital mortgage service. Keep HMLR eligibility, lender requirements and internal approval as separate evidenced gates.

For title numbering, especially on a lease closure or AP1 based on a historic deed, apply the filed-deed reconciliation in `knowledge/practice/TITLE_REGISTERED.md`. A filed-copy cover title may identify only the registry file. Validate the draft title against the official register, plan and operative instrument for the estate actually affected; leave any unsupported title field blank and flag a wrong-title draft for correction before filing.

## Form control

Current official HMLR index is `https://www.gov.uk/government/collections/hm-land-registry-forms`. All form names and listed update dates in `knowledge/forms/catalogue.json` were checked against publisher index on 27 October 2026; that is NOT independent binary form revision verification. Retrieve the latest original Word/PDF and matching instructions when actually preparing a form. Check Land Registration Rules 2003 and HMLR PG8 (updated 14 September 2026) for prescribed execution.

Use official original form; do not rebuild an imitation and submit it as prescribed. Fill only verified fields and retain every instruction, annotation, prescribed clause and panel. Record fields changed and supporting evidence. If user supplies a PDF only, an accessible editable derivative should be labelled working copy and visually/digitally verified against original before signature/submission.

For AP1 preparation and changes to registered titles, use [the AP1 panel and register amendment guide](AP1_REGISTER_AMENDMENTS.md) and [evidence and validation workflow](../../docs/AP1_PREPARATION.md). The AP1 entry records its independently checked November 2026 revision. Existing stage, evidence and supervising-solicitor approval controls apply.

Use the [common forms workflow](../forms/COMMON_HMLR_FORMS.md) for the verified TR1, TP1, CH1, DS1, OS1, OS2, FR1 and AS1 references, panel evidence and worked examples.

## Common workflows

- Transfer of whole registered estate: TR1, signed as deed where applicable, date on completion, tax compliance proof where needed and AP1. TR1 panel 7 must not be changed, including in templates. For panel 6, validate each transferee separately: maximum three service addresses, at least one postal (UK or overseas); a care-of address is permitted as a postal address; additional addresses can be postal, UK DX (subject to HMLR's provider arrangements) or email. See `knowledge/forms/TR1_PANEL6_VALIDATION.json` and the TR1 checklist.
- Transfer of part: TP1, sufficient plan, granted/reserved easements, retained land risks and possible discharge/release of part; AP1 and certified copies.
- First registration: FR1 + DL in duplicate, title documents/plan, class of title, registration fee and ancillary applications. Refer PG1; originals needed for first registration subject to updated guidance.
- Mortgage discharge: confirm actual e-DS1/DS1/DS3, cancellation and registration acceptability; check all-moneys and further charges, not just redeemed amount. Use PG31 (updated 21 December 2026; new execution routes effective 1 January 2027).
- Priority: OS1 whole, OS2 part, obtain official search result and calculate actual 30 **working day** expiry from relevant receipt/day-list rules; do not equate local spreadsheet date to statutory cut-off without details.
- Restrictions/notices: read every operative register entry and PG19; choose RX1/RX3/RX4/RXC etc only for the specific legal event. Consent by beneficiary is distinct from cancellation or withdrawal.
- Unregistered Land Charges: K15 full search and K16 bankruptcy-only as appropriate. Verify names, search periods and results. Search only from 1855 per April 2026 K15 guidance.

## Identity verification and counter-fraud certificates (PG67 / PG19)

Source review 15 December 2026; proposed guidance pending qualified practitioner approval. Recheck the live sources and actual restriction at point of use.

- [PG67 sections 3.1–3.2, 8 and 9](https://www.gov.uk/government/publications/evidence-of-identity-conveyancers/practice-guide-67-evidence-of-identity-conveyancers): verify the person's current professional status and route separately. ID1/ID2 may be verified by authorised conveyancers, Chartered Legal Executives (including those without conveyancing authority), Scottish solicitors and CLC-regulated licensed probate practitioners. PG67 also provides narrow overseas lawyer/notary and serving-officer routes. Paralegals acting as such cannot verify identity; permission to sign application forms for a firm does not confer that authority. ID3 is limited to its six listed practising professions and all route conditions, including independence. Check current form, evidence, date, exceptions and any ID5/video evidence.
- [PG19 sections 3.1.5.6 and 3.1.6.8](https://www.gov.uk/government/publications/notices-restrictions-and-protection-of-third-party-interests-pg19/practice-guide-19-notices-restrictions-and-the-protection-of-third-party-interests-in-the-register) and [LRR 2003 rule 217A(2)](https://www.legislation.gov.uk/uksi/2003/1417/rule/217A): Form LL and company counter-fraud certification requires an individually authorised conveyancer or qualifying public officer; CILEX practitioners must have the relevant conveyancing authority and use the exact designation CILEX Conveyancing Practitioner or Chartered Legal Executive (Conveyancing). Generic CILEX designation is insufficient. Scottish solicitor, probate practitioner, ID3 verifier or staff status alone does not establish certificate authority.
- Record the actual register wording, signed certificate, identity/authority evidence, certifier's name/designation and individual professional authority at the relevant time. The certifier must sign personally and in their own name, using first-person certification; no delegated, firm-name or per-pro signature. Review whether the wording and date satisfy PG19; check the additional company/officer requirements where relevant. If using RXC, check panels 3 and 5, option B for Form LL or C for company counter-fraud. Where a different lawful restriction compliance/removal route applies, evidence that route separately.
- From 14 December 2026 a qualifying simple electronic signature may be used instead of wet ink; see PG19 and PG82 section 7. This changes the signature method, not the qualification. Review earlier certificates and transitional uncertainty separately. Do not extrapolate to deed execution or identity forms.
- The workbench records optional `registration.identity_verifications` and `registration.restrictions[].counter_fraud_certificate`; the legacy matter review uses the equivalent root `identity_verifications` / `restrictions`. See the issue #47 technical review for fields. Classify actual register entries with kind `form_ll` or `company_counter_fraud`; wording detection is only a backstop. A missing finding is not a verified restriction or approval to file.

## Requisitions

For each HMLR requisition record application ID, reference/dated request, deadline, exact question, evidence, reply prepared, whether an extension requested/approved, and final acceptance. Never say registration completed because the application was lodged or an acknowledgement received. Escalate cancellation risk to supervising solicitor and lender.

## Companies House

For company-created registrable charge identify creation date under actual instrument, correct company and charge, MR01, certified redacted instrument and fee. Check statutory 21-day clock, error/late filing remedies and actual accepted certificate; separately perfect Land Registry security. Companies House registration alone does not establish correct legal property charge registration.

## Building society deed and discharge checks (review pending)

Record the actual execution date, separate from the registration application date. For execution on or after 1 January 2027, a building society may execute without seal by two authorised signatories (directors or secretary), or one director whose signature is witnessed and attested; identify both signatories and their capacities and ensure the deed expresses execution by the society. Confirm execution and delivery separately: delivery is presumed on execution unless contrary intention is proved. Check any conditional delivery. A person signing for more than one society signs separately in each capacity.

Before commencement do not apply the new routes retrospectively. For any date, check the applicable common seal route, power of attorney or other permitted constitutional route and evidence; refer unresolved or missing dates, authority and delivery to a qualified practitioner. For DS1 and DS3, PG31 2.7 also accepts certain board-authorised signatures, with or without a countersigned seal, as proof of satisfaction under its stated receipt practice. Do not equate that acceptance with a general deed-execution route. Check the correct whole/part release, lender identity, current form, lender instructions, electronic discharge channel and registration evidence. Preserve prescribed wording and human approval; no automated clearance.

Sources: [SI 2026/1115](https://www.legislation.gov.uk/uksi/2026/1115/made), articles 1–2 and inserted Schedule 2 paragraphs 19B–19D; [PG8 section 5.3](https://www.gov.uk/government/publications/execution-of-deeds/practice-guide-8-execution-of-deeds); [PG31 section 2.7](https://www.gov.uk/government/publications/discharge-of-charges-pg31/practice-guide-31-discharges-of-charges). Recheck at point of use.

For structured screening, add `building_society_executions` to the matter JSON and run `conveyancing review`, or run `conveyancing building-society-execution` with one record. See `examples/building-society-execution.json`. Findings remain blockers pending practitioner judgment and are not proof of execution.
