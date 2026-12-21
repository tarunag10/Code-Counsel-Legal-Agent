# Source review: PG85, PG82 and electronic dispositions

**Review date:** 2 December 2026
**Jurisdiction:** England and Wales
**Status:** Official texts checked; qualified solicitor review and approval pending
**Scope:** Proposed skill/plugin guidance, deterministic preflight and regression coverage. No matter-specific signing decision or solicitor approval is recorded.

## Official sources checked

| Source | Current publisher status checked | Point reviewed |
| --- | --- | --- |
| [PG85](https://www.gov.uk/government/publications/dispositionary-documents-and-qualified-electronic-signatures-pg85/practice-guide-85-dispositionary-documents-and-qualified-electronic-signatures) | Published 30 November 2026 | Sections 1–5: s91 dispositions, Notice 2 QES conditions, witnessing, single document, corporate/agent limits, blocks and registration safeguards |
| [PG82](https://www.gov.uk/government/publications/electronic-signatures-accepted-by-hm-land-registry-pg82/practice-guide-82-electronic-signatures-accepted-by-hm-land-registry) | Updated 30 November 2026 | Mercury, conveyancer-certified e-signatures, mixed signing/company rules and current signature table; QES section moved to PG85 |
| [LRA 2002 s91](https://www.legislation.gov.uk/ukpga/2002/9/section/91) | Current revised text | Conditions and effects; subsection (8) exclusion of LPA 1925 s75 attestation right; subsection (9) company signing route |
| [LRR 2003 rr54A–54D](https://www.legislation.gov.uk/uksi/2003/1417/data.html#rule54A) | Current revised text | Disposition scope, Notice conditions and currency, notice variability and permitted limits |
| [PG8](https://www.gov.uk/government/publications/execution-of-deeds/practice-guide-8-execution-of-deeds) and [LP(MP)A 1989 s1](https://www.legislation.gov.uk/ukpga/1989/34/section/1) | PG8 updated 14 September 2026; current Act text | Conventional deed signature, attestation, prescribed execution blocks and delivery; Mercury/CCES remain deed routes |
| [Notice 1](https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003/notice-1-hm-land-registry-network-services-creation-and-registration-of-digital-mortgages) | Effective 1 June 2026 | Restricted digital mortgage/API, signer, identity, making-effective and application process |
| [Notice 2](https://www.gov.uk/government/publications/notices-under-the-land-registration-rules-2003/notice-2-under-rule-54c-of-the-land-registration-rules-2003-documents-in-electronic-form-purporting-to-effect-registrable-dispositions) | Effective 1 June 2026 | Form and block modifications, QES timestamp/LTV, single-document rule and permitted application channel |
| [Companies Act 2006 s44](https://www.legislation.gov.uk/ukpga/2006/46/section/44) and [s46](https://www.legislation.gov.uk/ukpga/2006/46/section/46) | Current revised text | Conventional company deed routes and deed delivery context |

The new wording records the changes and process requirements stated by the official sources. PG85 does not itself create a lender waiver or a firm's professional approval. It is guidance and must be read with the operative statute, rules and applicable Notice.

## Material review findings

1. PG85 was published 30 November and addresses the Notice 2 QES route. A qualifying dispositionary document is an electronic document that is not a deed, but is treated as a deed for legislation under s91; witnessing is therefore not required under that route.
2. Notice 2 requires a single document, signed by all persons who authenticate it, with QESs bearing embedded timestamps and LTV enabled, the effective date/time and correct form/signature blocks. A post-signature change invalidates the QES for this purpose. PG85 says the actual date/time will likely be added just after the effective event; the solicitor and provider must confirm a process that satisfies that requirement without invalidating the QES. Do not assume a manual edit is safe. Do not combine deed counterparts or wet-ink signatures with the QES document.
3. Under s91(9) and PG85, a company uses two authorised signatories (two directors or a director and secretary). A director-plus-witness block is not accepted for the Notice 2 document. This does not displace conventional Companies Act deed execution routes when the parties choose a deed route.
4. Notice 1 digital mortgages remain a distinct API/template and service. Its eligibility restrictions and completion workflow must not be generalized to standard CH1 charges, Mercury or CCES.
5. PG82 was updated 30 November. Its former QES section has been removed; current sections continue to cover Mercury, conveyancer-certified electronic signatures, mixed signing, companies and document-specific acceptance. The applicable PG82 table/process remains necessary for deed routes.
6. A class of electronic signature being acceptable to HMLR is not conclusive that the lender, chargee, client/party, instrument or firm accepts it. The workbench returns distinct issues for HMLR conditions, lender instructions and internal approval; no legal sign-off is automated.

## Proposed implementation record

- Add monitored sources for PG85, amended PG82, Notices 1 and 2, LRA 2002 s91, LRR 2003 rr54A–54D and LP(MP)A 1989 s1; retain the existing monitored Companies Act 2006 ss44 and 46 entries.
- Add a dedicated practical workflow and integrate it into the canonical skill and ChatGPT project instructions.
- Add fail-closed execution preflight issues for Notice 2 scope, company method, single-document/integrity, QES evidence, separate Notice 1 limits, PG82 process evidence, lender approval and internal approval.
- Add synthetic regression cases. No client information, real signer identity, QES certificate, or lender proprietary instructions are included.

## Solicitor decision record

| Decision field | Record |
| --- | --- |
| Reviewing qualified solicitor | Pending |
| Decision and approved scope | Pending independent legal review |
| Decision date | Pending |
| Matters requiring further source check | Confirm current Notice wording/forms and the signing platform/QTSP details at point of use. In particular, verify the provider's effective date/time capture process against QES validity and document integrity. Check any lender's bespoke requirements. |
| Implementation status | Implemented in the repository review branch; separate private ChatGPT plugin synchronization and qualified solicitor approval remain pending |
| Issue #16 | Open; no comment or closure made |

## Local verification results

- `PYTHONPATH=src python -m unittest tests.test_electronic_signing tests.test_workbench -q`: **62 tests passed**.
- `PYTHONPATH=src python -m conveyancing_skill.cli validate`: **PASS**; merged package counts are 78 sources, 63 rules, 100 forms, 15 stages and 39 profiles. The validator expressly does not verify individual legal propositions, signed originals, lender instructions or live form revisions.
- JSON parsing of both registries and `git diff --check`: **PASS**.
- Full suite at this review: **254 tests run, one failure** in the pre-existing `test_law_society_form_guidance.LawSocietyFormGuidanceTests.test_rule_has_exact_transition_and_no_legal_approval`. It expects the literal substring `not new-build`, while the unchanged baseline rule reads `not intended for new-build purchases`. `git show HEAD:knowledge/legislation/rules.json` confirms that wording predates this change. The failure is unrelated to electronic signing; it remains open and was not altered as part of this work.
