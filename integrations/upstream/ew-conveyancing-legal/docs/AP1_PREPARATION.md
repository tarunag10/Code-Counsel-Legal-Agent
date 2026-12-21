# Prepare an AP1 and its evidence log

Start with the [panel guide and route decision](../knowledge/practice/AP1_REGISTER_AMENDMENTS.md). Use approved private matter storage for inputs and outputs. This workflow prepares a draft. The supervising solicitor reviews and records the decision under the existing registration workflow.

## Source version

Checked 8 December 2026 against [the HMLR AP1 publication](https://www.gov.uk/government/publications/change-the-register-ap1), which records the 23 November 2026 change to the panel 9 side note. Both official files were retrieved. The seven-page PDF footer reads **LR/HO 11/26** and the converted Word original displays the same footer. The internal Word save counter is distinct from the published form revision.

| File | SHA-256 |
| --- | --- |
| [Official Word .doc](https://assets.publishing.service.gov.uk/media/6afc4dc3bbb9d6dfe1745bd7/AP1__2026-11-23_.doc) | `2ddd3de16dd70b5192767d89cf55a2dede0c149e9271cd0545ffbe3f58219521` |
| [Official PDF](https://assets.publishing.service.gov.uk/media/6afc4ddbc8c31a0a6a745bd0/AP1__2026-11-23_.pdf) | `003fe5b4d6d6a476c333d2f60f49fc7ac97d8f4709bf7f0930de9a1f32fcd304` |

Download from the current publisher page each time. If the binary changes, review the new form and instructions before updating the mapping and tests. Use manual completion when automated mapping for the new revision is pending.

## Input and validation

Copy the [blank JSON template](../templates/AP1_EVIDENCE_INPUT.json). For each source supply a stable document ID, document name, specific page or clause locator and status. Use `reviewed` only after verifying the source against the original. For each value supply text and the IDs supporting it. Split entries by title, transaction and purpose. Keep a more detailed matter record of basis, parties and capacities, affected rights, dependency, execution, dates, fees, identity, lender decision and unclosed actions. In the template’s `checks` entries record each decision or why the check is inapplicable and cite its evidence. An unsupported assertion remains open even if its text is known. Use null for an unsupported or inapplicable form entry. Keep different persons’ addresses identifiable and verify each under PG55.

- Supply `channel` as an evidenced object (`drs`, `business_gateway` or `post` as its value). `titles` is the list of affected titles, with independent evidence for current and requested entries and extent. For part, cite an evidenced plan or instrument reference in `3.plan_reference`. Each ordered application needs separate evidence objects for classification (`kind`), affected `titles` as comma-separated title numbers, wording, price/value and fee as plain GBP amounts, and fee basis. Older bare metadata is unresolved rather than silently used. Supply evidenced `applicant_type`, `representation`, and `chargee_type` where relevant to assess service addresses, identity and company or LLP particulars. `documents` lists actual enclosures as individually sourced titles. Where none are needed leave the array empty and document why.
- The validator checks evidence IDs, citations and review status, title links, whole/part scope and plan references, fee inputs, document and identity prompts, conditional fields, manual continuation and the outstanding review checklist. It records blank, unsupported, manually reviewed or eligible draft entries. The program checks the structure of a cited review and does not authenticate originals, select the legal procedure, calculate applicable legal fees, decide eligibility, certify copies or approve a filing.
- Panel 3 accepts `whole` or `part`. Panel 4 payment accepts `cheque_or_postal_order` or `direct_debit`. Panel 9 accepts `property`, `instrument`, `current` or `specified`. The descriptions are in the panel guide. Omit the payment choice when no payment is due or the digital channel handles it.
- Keep the resulting JSON with the draft. It shows the source per populated field, the calculation inputs for the fee total, deliberately blank fields and matters for human review. Put approvals, signatures and filing evidence in the existing matter record.

From an installed checkout, or with `PYTHONPATH=src`:

```bash
python -m conveyancing_skill.ap1 examples/ap1/two-title-name-change.json /approved/private/ap1-log.json
python -m conveyancing_skill.ap1 examples/ap1/two-title-name-change.json /approved/private/ap1-worked --official-word /approved/private/AP1.doc
```

Use a new output name outside every Git checkout, even for synthetic inputs. Automatic output requires a POSIX owner-only parent directory (mode 0700) protected against writes by other accounts. This intentionally fails closed on platforms where these permissions cannot be verified; use approved manual storage there. With `--official-word` the output is a new directory containing `evidence-log.json` and `review.docx`, published together after validation. Without it the output is a new JSON file. Word generation needs the existing Python `documents` extra, LibreOffice (`soffice`) and Poppler (`pdftotext`). The optional `review.docx` is made from the official Word binary using LibreOffice, inserting supported text and checking existing form controls. It retains layout settings and verifies seven pages and identical rendered positions of prescribed text against the converted blank, applies a conservative per-cell token-length gate, and rejects overlapping rendered text. These are not a substitute for a full visual layout review. The publisher PDF and converted blank use slightly different line wrapping in panel 14. Visually compare the entire draft with the current official form before relying on it and use the genuine supplied .doc or digital route where required. If conversion, field mapping, overflow or rendering fails, regenerate the evidence log alone and complete the applicable official route manually. Use form CS for overflow where appropriate. The converter never inserts identity declarations or signatures. Panels 11–15 have deliberate manual handling. Panels 9 and 10 can be manually completed from the log where multiple parties or address lines do not fit.

## Worked examples

| Scenario | Draft and expected review |
| --- | --- |
| [Same company, two titles](../examples/ap1/two-title-name-change.json) | Both fictional registered titles need a B-register update. Put both in panel 2, whole in panel 3, “Change of name” and £0 in panel 4, the certificate in panel 5 and the company’s current legal name and continuing number in panel 6. Support the old-to-new link on both titles. Postcode is unspecified and stays blank. |
| [Register misquotes a filed instrument](../examples/ap1/register-error.json) | The fictional C2 entry cites clause 12.3 while the source of the existing burden is clause 12.2. Draft “Correction or alteration of register” and cross-reference exact old/new wording and supporting excerpts. Illustrative DRS fee £20 subject to confirmation of any HMLR waiver/refund. Confirm the effect on the title and affected persons before treating it as a simple correction. |
| Alley shown inside two title plans | Compare both fictional plans, grants, survey and occupation evidence. If the requested correction would remove a strip from a proprietor’s title or impair security, record prejudice and possession per title. Review PG77/83, relevant notice and objection procedures, and Schedule 4 protections. Give the proposed plan and exact edits or leave scope open. If the parties intend to transfer the strip, assess TP1 and disposition route. For precise line determination assess DB. |
| Leasehold transfer with charge and restriction | Match the leasehold title’s existing charge, TR1, new lender charge and management company restriction. Include evidenced paper discharge or check electronic discharge, place the transfer before the incoming charge and obtain the restriction evidence required for the applicable disposition(s). Add the freehold title only if its register requires an entry. Confirm tax, priority and identity. A withdrawn restriction goes through RX4 where legally justified; a certificate of compliance, potentially on RXC, supports the application that must comply with the restriction. |

All examples are synthetic and intended for review and training.
