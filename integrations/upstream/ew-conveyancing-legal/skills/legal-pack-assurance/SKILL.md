---
name: legal-pack-assurance
description: Use when a solicitor or conveyancer asks for a comprehensive legal pack assessment, auction/purchase due diligence, bulk uploaded document review, detailed title/planning/search analysis, a purchaser risk review with initial seller enquiries, or a supervisor/client email summarising a legal pack. Requires coverage audit and full contractual extraction before drafting.
---

# Evidence-led legal pack completeness and supervisor-report assurance

This is an additional quality-control workflow for the existing England and Wales Conveyancing Legal plugin. It does not replace `../../SKILL.md`, `../../core/OPERATING_STANDARD.md`, `../../core/EVIDENCE_AND_RISK.md`, or the relevant title/auction/lender/source modules. Load canonical instructions and relevant practice modules first. In particular load `../../knowledge/practice/MATTER_PACKS.md`, `../../knowledge/workflows/DOCUMENT_MATRIX.md`, and `../../knowledge/practice/AUCTIONS.md` for auctions. Apply current official-source verification at point of use. Do not sign off conveyancing matters or certify title.

## When to apply

Apply to all substantial legal-pack reviews, whether an auction purchase, regular purchase, development acquisition, leasehold or commercial portfolio, or when asked to prepare an internal supervising-solicitor email based on an uploaded pack. When the user uploads in batches and explicitly asks to wait for `START`, inventory batches if helpful but **do not begin substantive review until START**. Treat later addenda as new versions and repeat relevant checks. If the user asks only a discrete question, answer that question without requiring a lengthy report unless material omissions would mislead.

For a purchase risk review and initial or revised seller enquiries, including edits in a supplied Word template, follow [Purchaser’s risk review and seller’s enquiries](references/PURCHASER_REPORT_AND_ENQUIRIES.md) alongside these gates.

## Gate 1. Inventory and page coverage

Register every provided file with `D-xx`, original name, source, document date/version, page count when determinable, property/title, type, unique/duplicate/superseded status, and `reviewed/partially reviewed/unreadable/missing` status. Include deeds referred to in title registers/searches but not supplied as separate `NOT PROVIDED` entries. Preserve original numbering and distinguish actual document pages from bundle pages. For each nonduplicate file record the pages and relevant locators actually reviewed. Check schedules, handwritten amendments, plans, colour keys, annexes and signatures visually where tools permit. Extracted text alone is insufficient for maps/signatures/handwriting. Never claim all pages checked when not checked.

A short user-requested summary changes only the eventual presentation length, never the breadth of review. If page/tool limits prevent complete review, state which pages were not examined and which conclusions remain provisional. Do not invent completeness metrics or imply `reviewed` for a file only skimmed.

## Gate 2. Issues and contradictions

For each material issue record the source `[D-xx, p.X, clause/entry]`, precise document fact, E0-E3 evidence quality, risk R0-R4, legal/practical effect, materiality to client and lender, competing interpretation, missing evidence, proposed targeted enquiry, and responsibility/real deadline if evidenced. Cross-match title register + filed deeds + title/road plans + local land charges + CON29 + planning decisions + building control + searches + seller replies + draft TR1 + special conditions. Separate (i) an agreement referenced in a local search, (ii) the land legally charged by its plan, and (iii) proven enforceable restrictions. Do not convert the first into the third. Distinguish a deed's party liabilities from liabilities of its successors, and a grant of rights from an obligation restricting development.

For planning, construct a dated chronology showing old and new permitted unit counts, decision *versus* commencement and completion, conditions discharged, building control notifications, absence of evidence, and permissions possibly expired. Do not state that planning was implemented solely because minor electrical works or a condition discharge appears. Identify search date, address/scope limitations, and whether the record predates actual work.

## Gate 3. Mandatory clause-by-clause commercial extraction

Complete the contractual schedule in `references/EXTRACTION_AND_COVERAGE.md`, including exact operative page and condition (not just a general reference):

- Lot/address/title, auction date and actual contractual/exchange trigger; contract and addendum priority/version.
- Deposit percentage/amount, recipient and stakeholder/agent arrangements, buyer's premium/admin/auction fees.
- Completion trigger, interval, unit (business/calendar/working days), actual confirmed completion date if evidenced, or clearly *illustrative* dates for each possible trigger date.
- Applicable public/bank holidays, exclusive/inclusive start convention, contract definitions, contingencies and any conflicting conditions.
- Interest rate and base reference, method and period, late completion, notice to complete, service and default consequences.
- Additional sums payable on completion: searches, seller costs, disbursements, apportionments, VAT/TOGC/CIL/SDLT or LTT, insurance/risk transfer and redemption/discharge.
- Title guarantee, qualifications, rights granted/reserved, restrictions, RX/consent releases, covenants and purchaser indemnities.
- Tenancies, vacant possession, occupational evidence, arrears, structural and safety warranties, exclusions, chattels, repairs, information reliance limitations.
- Transfer execution, corporate/charity authority, counterpart evidence and registration/lender blockers.

Use the actual original conditions; distinguish a clause reference named by a special-condition field from a substantively reproduced condition. No calculation without a verified trigger date and actual definition; mark unknowns clearly. Recalculate and check amounts independently using reliable arithmetic where possible.

## Gate 4. Required deliverables for a full pack request

Provide, unless the user expressly narrows scope: (A) document inventory and coverage register, (B) executive issues ordered by risk, (C) comprehensive document-by-document legal analysis, (D) exact clauses/figures/deadline schedule with calculation, (E) title/easement/deed obligation matrix, (F) planning, historic construction and building-control chronology, (G) consolidated enquiries and documents to obtain, (H) lender, exchange, completion and registration blockers, (I) practical recommendations, and (J) a polished email to the supervisor/client where requested. A concise email may refer to an attached detailed schedule, but it must include **all material points** and precise figures, dates and locators; never silently suppress findings because the user requests brevity.

## Gate 5. Deterministic pre-delivery validator (version 0.5.4)

**This is a mandatory validation attempt for every comprehensive pack assessment.** Prepare a JSON review record, following `docs/PACK_ASSURANCE_VALIDATOR.md` and `schemas/legal-pack-review.schema.json`. Populate the register only from actual original documents and review evidence, never merely from previous assistant replies. The validator does not extract facts and must not be populated with invented pages, verified statuses or fictional citations to force a pass.

Where a permitted Python execution environment can access the original review record and packaged code, run:

`python -m conveyancing_skill.pack_assurance /approved/private/path/legal-pack-review.json --output /approved/private/path/audit-result.json`

Or, after installing the package's CLI entry point: `conveyancing-pack-audit /approved/private/path/legal-pack-review.json`.

**New in 0.5.4:** Before review, where files exist in an approved local directory, run `python -m conveyancing_skill.pack_ingest /approved/private/source-dir --output /approved/private/inventory.json` to inventory local bytes, SHA-256 and PDF page counts when supported. Merge the inventory into the review record, and still review every page independently. Run audit using `--source-root /approved/private/source-dir` to rehash original and claimed duplicate files. Never classify a filename as a duplicate without actual byte comparison. If originals are not locally available, the duplicate-integrity gate cannot pass; disclose the limitation. Never move case files into the distributed plugin package.

Maintain `time_sensitive_documents` with source-backed EPC, insurance, search and lender-offer expiries, and compare each against all evidenced completion scenarios. For a multi-unit site set `multi_unit_site: true` and complete the individual unit register for EPC, occupation, title/lease, planning and drainage (record `not_applicable` with reasons when appropriate). Multiple independent EPC files require this review or an explicit reason for not applying it.

For a requested supervisor email, validate the **actual text** in `report_artifacts`, not just a field giving a paragraph number. Material findings require `[F-ID]` markers followed by their genuine substantive summary, and material contractual terms require `[CT:topic]` with the recorded term. A separately supplied detailed schedule may carry these trace markers only if the email clearly names that attached schedule. Use `generate_schedule(record)` or CLI `--generate-schedule` to produce the draft from the recorded findings; inspect the final email and attachment before sending. The markers are an audit convention, not legal clauses.

The validator enforces the machine-checkable coverage and output requirements: document statuses, actual page counts and visual inspection, matching content hashes for duplicate claims, nonempty issue register and source locators, risk levels and materiality, required contractual topics and source clauses, business-day deadline arithmetic (for supplied independently checked holidays), report deliverables and the finding-to-email crosswalk. Missing source documents, material unresolved evidence and unreviewed pages block the completeness gate. A concise email may refer to a separately supplied, clearly identified detailed schedule; every material issue must be traceable to that email or schedule. Include the exact audit result, error list and remaining gaps in the report. If any check fails, issue only an **INCOMPLETE / PROVISIONAL** review and clearly name the gaps; do not suppress the draft or pretend it is finally assured.

**Execution fallback:** Some ChatGPT environments cannot execute packaged Python code or access a private local matter record. In that case manually check the same matrix, state **PROGRAMMATIC VALIDATION NOT RUN**, and mark the assessment **PROVISIONAL**. Never claim the validator passed merely because a skill was invoked. A validator pass proves only that the *entered evidence-linked record* satisfied mechanical requirements, not that the underlying documents, law, factual assertions, deadlines or advice are substantively correct.

## Gate 6. Final completeness audit before correspondence

Build a coverage crosswalk from **every R2-R4 matter, every missing instrument affecting title, every specific contractual deadline and payment, and every material planning/building-control issue** to (i) report, (ii) enquiry/action, and (iii) supervising solicitor email. Check no discrepancy is quietly resolved. Reopen relevant original pages for every surprising or numerically sensitive claim. Flag unmapped findings, calculate every potential auction date separately, and check sums and date calculation. Mark each source `verified`, `unverified`, `missing`, `partial`, or `not applicable` and provide a brief limitations section. Only describe the review as complete when the documented register supports it; legal conclusions still need solicitor sign-off.

For a changed email, produce a **complete revised draft**, not an isolated new paragraph, when the user requests an updated full email. Preserve prior factual corrections from user comments and avoid repeating withdrawn conclusions.

## Mandatory reporting status

Finish with one explicit status: **INCOMPLETE / PROVISIONAL**, or **PREPARED FOR SUPERVISING SOLICITOR REVIEW**. Never label any automated check as legal sign-off, ready to exchange, ready to complete or lender-certified. Name the validation mode (**executed Python** / **manual only** / **not run**) and provide error counts and excluded/unreadable documents.

## Human and data boundaries

All results are supervised drafts; no signing, giving undertakings, filing, exchange, completion, fund release or automatic lender certification. Store confidential client sources only in authorised firm systems, never a plugin asset or public repository. State if original sources are not accessible, cannot be opened, or software tools are not available; do not manufacture page counts, certificate status or audit success.
