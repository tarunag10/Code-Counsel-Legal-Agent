# Legal review register

This register tracks outstanding professional-verification work. An entry is **not** a legal opinion, approval or confirmation of current law. Complete an entry only with a named qualified reviewer, the actual source/version checked, the transaction scope and the decision.

**Status values:** `pending`, `in_review`, `approved_with_limits`, `rejected`, `not_applicable_with_reason`.

| Area | Source / evidence to verify | Scope | Status | Reviewer | Decision date | Notes |
|---|---|---|---|---|---|---|
| Prescribed form binaries and revisions | Current official publisher forms and hashes | Per form and panel | pending |  |  | 23 November TR1 guidance and hashes are selectively checked; most binaries remain unverified |
| Lender Part 2 and bespoke instructions | Current offer, UK Finance Part 2, lender portal | Per lender and product | pending |  |  | No password-protected or proprietary lender material is bundled |
| England and Wales jurisdictional split | Current legislation, commencement and transitional provisions | Per proposition | pending |  |  | Welsh LTT and occupation-contract rules are separate |
| Building safety certificates and liability | Current Building Safety Act guidance and certificates | Per building/lease | pending |  |  | Certificate evidence and remediation liability require document review |
| SDLT/LTT eligibility and reliefs | FA 2003, current HMRC/WRA guidance | Per purchaser and transaction | pending |  |  | The calculator is illustrative and refuses complex cases |
| PG85/PG82 electronic dispositions | Current HMLR guides, notices and rules | Per execution method | pending |  |  | Provider timestamp process and lender acceptance need confirmation |
| PG67/PG19 identity and counter-fraud certification | Current HMLR PG67, PG19 and PG82 guidance and Land Registration Rules 2003 rule 217A | Per identity check, restriction and certificate date | pending |  |  | Proposed guidance from the 15 December 2026 review; qualified practitioner approval pending and issue #47 remains open |
| TA6/TA7 applicability | Current Law Society editions and guidance | Per instruction date | pending |  |  | Licensed form binaries and question-level provisions remain unverified |
| Legal-pack assurance findings | Actual pack documents and local originals | Per matter | pending |  |  | Machine checks do not certify semantic legal correctness |
| Source-watch changes | Publication snapshot and direct source | Per changed source | pending |  |  | A hash change is a review trigger, never an approval |
| Registered freehold seller workflow | Standard conditions of sale, TA forms, HMLR PG31/TR1, HMRC CGT and EPC guidance, undertakings | Per sale and instruction date | pending |  |  | Public guidance checked 5 December 2026; licensed form binaries and matter conditions need review |
| AP1 preparation and register amendments | Current HMLR AP1 and practice guides, Land Registration Rules | Per title and requested entry | pending |  |  | AP1 Word and PDF hashes checked 8 December 2026; route, priority, notice, fee and authority decisions need review |
| Common HMLR forms preparation and Word review copies | Current HMLR TR1, TP1, CH1, DS1, OS1, OS2, FR1 and AS1 forms and guides | Per form, panel and channel | pending |  |  | Word and PDF revisions and hashes checked 8 December 2026; completion mapping and layout need review |
| Priority search subsisting dates (OS1/OS2) | Current HMLR guides and Land Registration Rules on register date | Per application | pending |  |  | Date checks are structural; actual priority and search validity need review |
| Commercial property enquiries (CPSE) | Current CPSE.1–7, RQ, STER and SCR forms and publisher conditions | Per instruction and publisher version | pending |  |  | Publisher listings checked 4 December 2026; direct downloads and licence terms not confirmed |
| Supervised agent team and benchmark | Role prompts, handoff gates, fictional eval cases and human rubric | Per deployment and host | pending |  |  | Offline graders and mock benchmark runs do not show live-model or solicitor-reviewed performance |
| Structured PDF extraction | Local originals and candidate output | Per document | pending |  |  | Candidate tables and headings need visual inspection; resource limits are engineering defaults |
| Formal verification (LeanConvey) | Formal models and rule mapping | Per modelled property | pending |  |  | A proof about the model does not validate current law, input facts or the whole implementation |

## Recording a decision

1. Identify the exact proposition, form, lender instruction or document.
2. Record the direct source URL, provision/paragraph, jurisdiction, effective/commencement date and the date checked.
3. State limits: matter type, product, building, lease or execution route covered.
4. Name the reviewer and retain the evidence in approved private storage.
5. Update the relevant source-verification record and this register; do not mark a whole module approved because one item passed.
