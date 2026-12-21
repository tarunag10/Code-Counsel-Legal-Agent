# UK Finance Handbook and lender requirements review

**Review date:** 28 November 2026  
**Repository issue:** [#9 – Manual verification required: uk-finance](https://github.com/tarunag10/conveyancing-legal-skill/issues/9)  
**Decision:** source-backed scope and practice review completed; matter-specific lender requirements remain subject to current offer and lender confirmation. Issue #9 remains open for qualified solicitor review. No issue comment or closure is made by this change.  
**Reviewer status:** no qualified solicitor approval recorded.

## Issue #9 and access limitation

The automated source monitor recorded HTTP 403 at `2026-11-24T22:35:00.617045Z`. The issue was open, had no comments, and requested publisher-approved current text plus a manual reviewer checklist when checked on 28 November. The Handbook FAQ states conveyancers must register to view/search the site and directs queries about instructions to the instructing lender. This review used public official homepage/FAQ material, publicly indexed official Part 1/Part 2 answers and direct public lender guidance. No authenticated lender account or case was accessed; no access control was bypassed. The complete current Part 1 and all product/case-specific Part 2 instructions therefore remain to be confirmed by an authorised conveyancer.

UK Finance's [public Handbook terms of use](https://lendershandbook.ukfinance.org.uk/Terms-of-use-Public) were also checked on 28 November. They restrict professional use without express prior permission and prohibit automated extraction/crawling without prior written consent. Accordingly, the Handbook monitor is disabled in `source-index.json`; re-enable it only after written permission or confirmation of a publisher-authorised monitoring feed. This technical safeguard does not replace current lender verification through permitted firm access or direct lender instructions.

## Verified scope propositions

| Proposition | Official evidence | Application to the skill |
|---|---|---|
| Handbook participation is voluntary; lenders not listed should be contacted directly. | [UK Finance Handbook homepage](https://lendershandbook.ukfinance.org.uk/) | Do not state that every lender/product is governed by the Handbook. Treat product and case instruction scope as an input. |
| Part 1 is general, Part 2 lender-specific. In England and Wales, Part 3 is the standard instruction for separate lender representation and is read with Parts 1 and 2. | [UK Finance Handbook homepage](https://lendershandbook.ukfinance.org.uk/) and [FAQ on separate lender representation](https://lendershandbook.ukfinance.org.uk/faq/my-lender-client-wants-me-act-them-alone-residential-conveyancing-transaction-using-handbook) | Expand `r-lender-parts`; ask representation and product-specific scope; apply Part 3 only to the relevant England/Wales separate-representation instruction. |
| Missing or blank Part 2 and an instruction query must be referred to the lender. | [UK Finance FAQ](https://lendershandbook.ukfinance.org.uk/faq) | 403, login wall or blank Part 2 is an access gap, not proof a condition does not apply. |
| Part 1 §5.4 differentiates local search adverse entries, property-specific searches, environmental reports, personal searches and search insurance. Part 2 determines whether additional environmental reports are wanted and whether search insurance is accepted. | [UK Finance England and Wales Part 1 indexed text](https://lendershandbook.ukfinance.org.uk/lenders-handbook/englandandwales/?srch=2025) | Separate environmental-report need from local-search findings; do not generalise search-insurance acceptance. Retain the ability to certify good and marketable title and adequate lender protection. |
| Part 1 §§10.1–10.3 address qualified CoTs, the advance request and lender-specific deductions; §§10.7 and 10.9 address holding/return of funds on trust and immediate notice of delay. | [UK Finance England and Wales Part 1 indexed text](https://lendershandbook.ukfinance.org.uk/lenders-handbook/englandandwales/?srch=2025) | Add CoT authority, reconciliation, delay contact, return instructions and timing prompts. Do not assume a generic deduction, grace period, return destination or time. |
| OS1/OS2 priority ordinarily ends at midnight at the end of the 30th working day after receipt; registration must be delivered within the period, with noon on day 30 the guaranteed deadline. A second search supplies a second period and does not extend the first. | [HM Land Registry Practice Guide 12, §5.2](https://www.gov.uk/government/publications/official-searches-and-outline-applications/practice-guide-12-official-searches-and-outline-applications) | Add a separate priority diary and delay refresh check; do not equate policy cover with HMLR priority. |

## Lender-specific public examples checked

### Santander UK plc

The official indexed England and Wales Part 2 answer to §5.4.4, last updated 4 March 2026, says Santander does not require an environmental/contaminated-land report unless the valuer requests enquiries. Its §5.4.6 answer says it will not accept search insurance instead of Land Registry searches, but may accept it for other required searches at the conveyancer's own risk. Source: [Santander Part 2 question list](https://lendershandbook.ukfinance.org.uk/lenders-handbook/englandandwales/santander-uk-plc/question-list/?pdf=true). This is a dated residential Part 2 public snapshot, not verification of the exact remortgage, second-charge or product instruction. Recheck through the authorised current portal/offer.

The directory/research log separately records Santander's Lender Exchange route for UK Finance residential CoTs; that route does not establish search or facility conditions. The live offer and case instructions remain controlling.

### Together

The official UK Finance §9.1 answer index identifies Together Personal Finance Limited and says a copy of an indemnity policy need not be sent, but insurer address, policy number and indemnity limit must be supplied. Source: [UK Finance Part 2 indemnity-policy answer index](https://lendershandbook.ukfinance.org.uk/lenders-handbook/englandandwales/question-list/1962/). This supports a narrow Part 2 fact; it does not show that every Together brand/product or every bridging facility uses the Handbook.

Together's official [Personal Finance lending criteria](https://togethermoney.com/intermediaries/lending-criteria/personal-finance-lending-criteria) and [application checklist](https://togethermoney.com/applying-with-us/application-checklist) refer to consent from the first mortgage lender where applicable for a proposed second charge. They are public product/application materials, not a substitute for solicitor conditions in a particular facility letter. The public [Legal Representation and Independent Legal Advice page](https://togethermoney.com/-/media/5772dce7a7f8479b8cd57cf216d710c4.ashx) and [resource hub](https://togethermoney.com/intermediaries/chalk/your-resource-hub) confirm representation/process resources exist, but the exact lender-solicitor request, deadline, Report on Title, advance deductions, search scope and delay/return procedure must be checked in the current case pack or confirmed directly. The historical packaging guide in the existing research log is not elevated into a universal rule.

## Changes prepared for review

- Expanded `r-lender-parts` to distinguish general, lender-specific and separate-representation instructions, state voluntary participation, and name product/case access limits.
- Updated the UK Finance source-index date, scope and access status without claiming authenticated lender-instruction review.
- Added practical controls for priority and bankruptcy searches, environmental reports, search indemnity, CoT/RoT, separate representation, gross-to-net deductions, second-charge consent, delayed completion, and post-completion duties in `knowledge/lenders/README.md`.
- Added a transaction-specific template, `templates/LENDER_TRANSACTION_CHECKLIST.md`, suitable for purchase, auction, remortgage, second-charge and bridging checklists.
- Updated the lender-certificates skill to load the template, distinguish product categories, and preserve the evidence-gated remortgage calculation.
- Added offline regression tests for the new scope and checklist requirements. Existing synthetic remortgage reconciliation code and tests are unchanged.

## Outstanding lender confirmation / authorised access

An authorised firm user must check the current, product-specific UK Finance Part 1/2 or direct lender terms in the logged-in system and the offer/case portal. Raise written lender queries for any of these that the current documents do not settle:

- whether the exact Together bridging facility and legal entity relies on UK Finance instructions, the correct lender's Part 2, and who issues the lender's Report on Title;
- lender/borrower search scope, any environmental follow-up, search insurance conditions and required policy data;
- CoT/RoT form, notice/cut-off, deductions, funds destination, second-charge consent and priority conditions;
- how long an advance can be held after delay, exact return instructions, fees/interest, and re-draw process;
- post-completion evidence and time limits for tax, registration, policies, deeds and lender reporting;
- any Santander second-charge consent or remortgage condition, plus the precise product-specific deductions/delayed-advance terms.

The repository should not store restricted portal extracts, confidential case conditions, bank details or client evidence. Record matter-specific terms in the approved case-management system.

## Test record

On 28 November 2026, `PYTHONPATH=src python -m unittest discover -s tests -v` passed: **168 tests, no failures**. This includes the five new offline lender instruction review checks and the unchanged remortgage reconciliation tests. The test suite's CLI validation also returned `PASS` with 0 errors, 52 source records, 33 rules, 98 forms, 15 stages and 28 profiles. It emitted existing scope warnings that software validation does not verify legal propositions, source freshness, lender Part 2 or form binaries. Passing tests demonstrate data and software behaviour only, not legal sign-off, lender acceptance, portal access or a live matter's suitability.
