# Seller freehold sale worksheets

Copy the relevant sections into approved LEAP matter notes, firm precedents or tasks. Use the firm's own document and task naming conventions. These original internal worksheets can also be used without LEAP. Store client data only in the approved matter workspace. Use genuine official or licensed forms for the legal documents and approved firm precedents for any communication.

## Contract pack assembly

1. Create a matter index. Identify every title and check the sale memorandum against the seller's authority and the register. Obtain official registers, plans and the relevant deeds. Keep complete originals in the matter file.
2. Prepare the contract from the authorised precedent; align price, title guarantee, possession, contents and extent with the title and instructions. Identify incorporated conditions and index each attachment.
3. Collect the signed applicable seller forms, obtain permission to disclose, and gather certificates and any documents mentioned in replies. Include applicable EPC evidence, management or estate documents and applicable occupational evidence.
4. Compare title numbers, names, boundaries, page ranges, versions, dates, attachments and representations. Identify missing items explicitly. Confirm material defects and the disclosure approach with the supervisor. Keep identity, lender payoff details, bank instructions and privileged records out of the distribution copy. Make any approved redactions in a separate copy.
5. Record review, package version and actual dispatch via the approved channel. For each subsequent supplement or correction log the superseded version and verify the new version is reflected in agreed exchange papers.

| Order | Filename/version | Document ID and page/entry | Requirement and applicability | Status | Reviewer | Dispatch record |
|---|---|---|---|---|---|---|
| 1 | | | Draft contract and all schedules | Outstanding | | |
| 2 | | | Official register/plan of each title and relevant filed deeds | Outstanding | | |
| 3 | | | Applicable licensed seller forms and statements | Outstanding | | |
| 4 | | | Supporting evidence and specialist documents | Outstanding | | |

### Draft pack covering note

Subject to contract

Dear Sirs,

We enclose the draft contract pack for the above property. The enclosed papers are listed in the accompanying index. Please send any enquiries by reference to the relevant document and entry.

Yours faithfully

Use only accurate enclosure details. If a key item follows, identify it and give an anticipated delivery date only if supported.

### Enquiries and undertakings records

| Enquiry ID | Exact question | Source locator | Answer and supporting evidence | Seller confirmation | Reviewer and date | Actual issue/version | Open action |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

| Promise ID | Exact approved wording reference | Promisor and beneficiary | Charge/title | Resources, triggers and due date | Owner | Approval and actual issue | Performance evidence and closure |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

### Completion statement worksheets

**Buyer balance**  
Contract price [ ] less deposit credited [ ] plus/minus agreed adjustments [ ] = completion balance payable by buyer [ ]. Record sign, period, contract references and VAT treatment for each adjustment.

**Seller client account**

| Line | Receipt/held funds £ | Outgoing £ | Evidence and actual funds status |
|---|---:|---:|---|
| Buyer completion balance | | | |
| Deposit or later release credited separately | | | |
| Any other authorised money in (including shortfall funding if needed) | | | |
| Redemption, one row per lender or facility as applicable | | | |
| Estate agent fee | | | |
| Legal fees and applicable VAT | | | |
| Disbursements and other authorised payments | | | |
| Total | | | |
| Net to client or unpaid shortfall | | | |

Separate expected receipts, cleared balances, held deposits and sums still due. Reconcile to the ledger. Record date, basis, version, reviewer, verified payee record and payment authorisation separately.

## LEAP readiness checklist

Keep one row per evidence item when a row covers multiple documents. Set each verification to **Outstanding** initially. Record the matter document ID, its LEAP reference or link, and page/entry/clause. Use verified, outstanding, rejected, approved waiver or reviewed not applicable with rationale. A task tick does not by itself prove approval, payment or legal completion. Review exchange and completion separately. Record reviewer, decision and time, and re-open affected items if evidence changes.

| Gate | Task | Usual owner | Evidence expected | LEAP reference and locator | Actual deadline | Status / decision / reviewer |
|---|---|---|---|---|---|---|
| Exchange | Confirm title, capacity and authority | Seller conveyancer | Official title and authority record | | | Outstanding |
| Exchange | Clear restrictions, consents and other material title risks | Seller conveyancer | Clearance schedule and approvals | | | Outstanding |
| Exchange | Confirm final agreed pack and replies | Seller conveyancer | Approved contract version and enquiry log | | | Outstanding |
| Exchange | Confirm possession, chain, insurance, date and deposit | Seller conveyancer | Instructions and agreed terms | | | Outstanding |
| Exchange | Confirm all charges and affordable redemption or approved release | Seller conveyancer | Lender evidence and feasibility calculation | | | Outstanding |
| Exchange | Obtain signed contract and seller and solicitor authority | Supervising solicitor | Signatures and recorded decisions | | | Outstanding |
| Completion | Confirm executed deed and ancillary documents | Seller conveyancer | Approved TR1, execution and consents | | | Outstanding |
| Completion | Confirm requisitions, discharge promises and handover | Supervising solicitor | Approved requisitions, undertaking register and possession evidence | | | Outstanding |
| Completion | Check current redemption and verify payment routes | Seller conveyancer and accounts | Lender statement(s) and bank-check reference | | | Outstanding |
| Completion | Reconcile statements, cleared buyer funds and any shortfall | Accounts and supervising solicitor | Ledger and authorisation record | | | Outstanding |
| Completion | Record actual completion, transfers and key/handover instruction | Seller conveyancer | Timed matter note, deed and dispatch/payment evidence | | | Outstanding |
| After completion | Prove redemption and track discharge and other promises | Seller conveyancer | Payment records, lender/HMLR evidence, follow-up log | | | Outstanding |
| Closure | Reconcile final balances, tax referral and residual actions | Seller conveyancer and supervisor | Final report and closure decision | | | Outstanding |

For manual task handoff, the existing CLI can render the sale workflow and export action rows to CSV. Use the checklist for evidence and approval fields. Confirm your firm's LEAP import process before any import. The CSV is a manual handoff to an authorised user.

```sh
PYTHONPATH=src python -m conveyancing_skill.cli workflow registered-freehold-sale --output /approved/private/seller-workflow.json
PYTHONPATH=src python -m conveyancing_skill.cli export-actions /approved/private/seller-workflow.json /approved/private/seller-actions.csv
```

The existing completion calculator takes buyer-side figures. Use the seller worksheet with the firm's ledger and approved statement precedent.
