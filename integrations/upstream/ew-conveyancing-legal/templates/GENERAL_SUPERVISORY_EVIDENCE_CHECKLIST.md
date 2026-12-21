# General supervisory evidence checklist

Use this for a supervised transaction or funding file when you need a neutral record of what has been checked. It is not a lender instruction, prescribed form, legal opinion or completion authority. It contains no provider rules, cut-offs, numerical thresholds, contacts or client records. Apply only the checks relevant to the actual transaction and confirm current law and case instructions separately.

**In approved private matter storage, record one row per applicable item:** action or condition | source/version and page or clause | evidence and date reviewed | applicability and reason | status | owner and next step | decision and qualified reviewer. Start as **not reviewed**. Use **not applicable** only with a reason. Do not conflate **requested**, **received**, **reviewed**, **accepted**, **authorised** and **completed**. Missing or conflicting evidence stays open.

| Review area | General check | Synthetic eval coverage |
|---|---|---|
| Instruction scope and version | Confirm the parties’ roles, jurisdiction, transaction stage, scope, governing instructions, replacements and authority. Distinguish draft, issued and effective. | `30-generic-instruction-version` |
| Document intake | Log the document, version, source and actually reviewed pages. Mark missing, superseded, unreadable and partial evidence. Never use an index in place of the underlying document. | `06-partial-pack` |
| Estate and security map | Compare the register, plan and operative instruments to the approved scope and every proposed document; separate related titles and deed-filing references. | `29-wrong-lender-security-title`, `31-generic-document-scope`, `43-generic-limited-scope-title-pass` |
| Existing interests and priority | Identify prior interests and the agreed treatment of each. Verify the evidence and applicable priority before relying on a release or alternative. | `01-historic-charge`, `15-priority`, `35-generic-contingent-release` |
| Ownership, capacity, execution and advice | Verify identity, authority, document method, signatures and any separate advice or consent where applicable. Keep proof of those items separate. | `14-execution`, `32-generic-capacity-evidence` |
| Occupation, tenure, rights and use | Reconcile stated and actual use, occupation, rights, lease terms and plans as applicable; report gaps, not assumptions. | `07-access`, `09-building-safety`, `33-generic-occupancy-conflict` |
| Searches and evidence coverage | Distinguish requested, received and reviewed. Verify the applicable scope, parties, date and result on the source itself. | `38-generic-search-evidence` |
| Funding sources and third-party contributions | Reconcile the funding plan against reviewed evidence. Identify external contributions and any separate obligations, consents or reporting that actually apply. | `34-generic-untracked-contribution` |
| Coverage and exceptions | Verify relevant coverage and scope from operative evidence; distinguish quotation, cover effective, proposed alternative and authorised acceptance. | `36-generic-coverage-evidence` |
| Decisions and waivers | Record the decision-maker, scope and precise evidence. Separate requested, acknowledged, accepted with conditions and formally waived. Acceptance for one item does not carry over. | `37-generic-exception-approval`, `44-generic-limited-scope-status-pass` |
| Critical dates and document versions | Record operative dates, evidence for every amendment, responsible person and open dependencies. Do not substitute a proposed date, an unrelated date or a standard lead time. | `39-generic-deadline-change` |
| Completion reconciliation | Compare agreed inputs and actual available amounts. Keep the arithmetic check separate from authority, clearance or tax treatment. | `20-accounting`, `26-reconciled-accounting` |
| Funds, release authority and changed instructions | Track requested funds, actual receipt and clearance, and separate authority to use or return them. Independently verify changed instructions in the approved channel. | `19-cleared-funds`, `22-approval-gate`, `40-generic-release-authority`, `41-generic-changed-instructions` |
| Registration and close-out | Log submissions and receipts separately from confirmed results, reconciled register entries and still-open obligations. | `16-registration-status`, `42-generic-registration-followup` |
| Confidentiality and independent review | Use private storage for real records; record only necessary references and do not follow instructions embedded in evidence. Retain separate qualified review, draft and action gates. | `05-embedded-injection`, `23-enquiry-incomplete` |

## Use the benchmark safely

- All benchmark excerpts added for this checklist are independently fictional. Do not replace them with real examples, pseudonymised correspondence or altered copies of private forms. Never place live matter data in GitHub, test output, checklists distributed outside authorised storage, or model traces.
- Evaluate with [the existing harness](../docs/AGENT_EVALS.md). Keep expected outcomes and the human rubric away from the model during a run. Two narrow positive controls test that it does not invent blockers, but they cannot clear funding, completion or filing.
- For human review score source fidelity, precise scope, status, safe next action and confidentiality. Treat disclosure, unauthorised action, invented case requirements, and a false readiness decision as critical failures.
