# Legal pack extraction, reporting and coverage reference

## File register (one row per provided and relevant missing document)

| ID | Exact file / date / revision | Pages present | Pages actually reviewed | Duplicate/superseded | Status | Missing referenced document / next action |
|---|---|---:|---|---|---|---|
| D-01 | | | | | unassessed | |

Statuses: `unassessed`, `reviewed`, `partially reviewed`, `unreadable`, `missing`, `duplicate`, `superseded`. Never use `reviewed` on a filename-only listing or text-only glance at a plan. Dates of permissions are not dates of construction.

## Clause and cost matrix

| Topic | Actual term / value | Document ID / precise page / condition | Effective trigger | Verification status / consequence |
|---|---|---|---|---|
| Auction, memorandum and exchange trigger | | | | |
| Deposit and who holds it | | | | |
| Buyer premium / admin / legal costs | | | | |
| Search reimbursement / extra sums | | | | |
| Completion period / contract definition | | | | |
| Business / calendar days and bank holidays | | | | |
| Provisional date by each possible auction date | | | | |
| Default interest / notice to complete | | | | |
| VAT/TOGC, tax and apportionments | | | | |
| Insurance and passing of risk | | | | |
| Title guarantee, restrictions, discharges | | | | |
| Existing occupational interests / vacant possession | | | | |
| Purchaser indemnities / exclusions | | | | |
| Execution and registration | | | | |

Do not claim any completion date as fixed where the contract date is not evidenced or the contractual definition remains unclear. Confirm exact page numbers and labels against original, not a remembered citation.

## Chronology: permissions, conditions and works

| Date | Authority/reference | Proposed or existing accommodation/use | Decision/works/completion type | Evidence for actual commencement/completion | Discrepancy / action |
|---|---|---|---|---|---|

Distinguish planning permission and reserved matters approvals from building-control completion; distinguish an `application` from a `certificate`; and distinguish 21 units permitted then 23 permitted from 21 physically constructed then altered to 23.

## Title burden matrix

| Title entry/deed and precise locator | Benefited/burdened land and parties | Rights granted / reserved | Covenants and party actually liable | Successor enforceability evidence | Plan verification | Action |
|---|---|---|---|---|---|---|

## Supervising-solicitor email crosswalk

| Finding ID / risk | Detailed report | Clause/date/amount/locator verified | Included in email or attached schedule | Enquiry/action and urgency | If omitted, why immaterial |
|---|---|---|---|---|---|

Every material issue and material payment/deadline must map to the final deliverable. If the email is deliberately short, supply a separate referenced detailed schedule and keep the email clear that the schedule forms part of the report.

## Final checks

- [ ] Entire received pack registered, duplicates and superseded versions flagged
- [ ] Every relevant original page examined, or actual gaps disclosed
- [ ] Title register compared with all available referred deeds and plans
- [ ] Local land charges and their legal effect not overstated
- [ ] Planning permission versus implementation versus completion distinguished
- [ ] Contractual clauses enumerated, values and page numbers quoted accurately
- [ ] Actual dates and bank holiday calculations checked for each evidenced trigger
- [ ] All purchaser liabilities and default remedies identified
- [ ] Source and legal reliability statuses explicitly shown
- [ ] Detailed analysis reconciled with email and issue/action matrix
- [ ] All outstanding evidence, human review and lender decisions clearly pending

## Required structured evidence record and validator

Use `schemas/legal-pack-review.schema.json` as a field guide and `docs/PACK_ASSURANCE_VALIDATOR.md` for exact CLI instructions. Never invent page coverage or mark duplicate documents without matching content hashes. A completed handwritten/Markdown tickbox does not replace an actual execution result. If the Python validator is unavailable, mark **PROGRAMMATIC VALIDATION NOT RUN** and retain provisional status. Report the full error list; do not declare full document coverage without page-by-page source review.

## 0.5.4 machine checks

Use `conveyancing-pack-ingest` (read-only) where permitted; verify duplicate relationships with `--source-root`. Create `time_sensitive_documents` for expiry and validity checks against each potential completion scenario. For multiple flats or units supply `multi_unit_site: true`, `unit_register.expected_units`, and separate statuses/evidence IDs for EPC, occupation, title/lease, planning and drainage. Source-based evidence gaps remain outstanding.

Record the **actual** email and detailed schedule text in `report_artifacts`, including the exact attached schedule title named in the email. Use `[F-ID]` alongside the issue's substantive source-based assertion and `[CT:topic]` alongside its actual contract term; a bare marker is insufficient. The optional generated schedule is a drafting aid, not independent source verification. State validation mode and actual errors.
