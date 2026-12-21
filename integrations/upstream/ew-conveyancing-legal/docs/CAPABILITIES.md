# Capability and validation matrix

This matrix describes the current source, not legal approval, live deployment or suitability for a particular matter. See [validation and limitations](VALIDATION_AND_LIMITATIONS.md), [feature inventory](FEATURE_INVENTORY.md) and [practitioner handoff](PRACTITIONER_HANDOFF.md) for detail.

| Capability | Status | Evidence and limits |
|---|---|---|
| Conveyancing workflows and specialist skills | Instruction and reference package | Stage templates, transaction profiles and skills support supervised work; current law, matter facts and legal decisions require human review. |
| Forms and source records | Indexed reference | Listings and dated source checks are not verification of every form binary, amendment, commencement or current applicability. See [limitations](VALIDATION_AND_LIMITATIONS.md). |
| CLI and calculations | Implemented, bounded | Validates structured inputs and supports selected deadlines, completion reconciliations and illustrative tax calculations. Results depend on supplied facts and assumptions; complex matters and legal decisions require review. |
| Document extraction and OCR | Implemented, bounded, optional dependencies | Text extraction and explicitly requested local OCR yield candidates; review originals. Extraction does not authenticate signatures, plans or completeness. |
| Word drafting | Implemented, bounded | Original reports and authorised same-run placeholder replacement have change logs; protected forms, tracked changes and layout fidelity need separate handling and review. |
| Matter workbench | Supervised beta | Local records and exports are not a secure multi-user DMS, live case-management integration or legal approval. |
| Lender checks | Evidence-led triage | Actual offer, lender-specific instructions, waivers and certificates require verification; no automatic lender or solicitor sign-off. |
| Source watch | Technical monitoring | [Coverage and failure modes](SOURCE_WATCH_COVERAGE.md); changes and failed checks require review. A green workflow does not establish current law. |
| Agent roles and handoffs | Definitions, planner and synthetic grading | Real host delegation and independent review are not established by role definitions. A trusted host must supply model calls. See [agent team](AGENT_TEAM.md). |
| Formal verification | Experimental, narrow | [LeanConvey](../formal/README.md) models selected evidence and deadline properties; proof of the model does not validate current law, input facts or the implementation as a whole. |
| Evaluations | Fictional research cases and grader tests | [Evaluation programme](AGENT_EVALS.md) describes 44 fictional matters and a human rubric. Offline synthetic tests do not establish live-model performance or independent solicitor approval. |
| Platform integration | Adapters and manifests supplied | Host discovery, UI availability and private-plugin sync must be checked for the actual environment and version; a source commit does not update an installed plugin. |
| Signing, filing, sending, payment | Not automated | The package cannot confer authority, certify title or authorise completion; an authorised human acts through approved systems. |

Tests check software and documented invariants, not the correctness of advice on a live matter. Keep client information in approved private systems and review current law, lender instructions and original evidence.
