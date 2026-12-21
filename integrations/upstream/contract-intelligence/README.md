# Contract Intelligence

An evidence-led commercial contract toolkit for supervised drafting, review, negotiation, comparison, execution preparation and lifecycle tracking. It combines portable AI skills with practical checklists, reusable working records and small offline utilities.

## Start here

1. Read [the router skill](skills/contract-intelligence/SKILL.md), [operating rules](core/OPERATING_STANDARD.md) and the relevant practice module.
2. Provide the complete authorised documents, role, objectives, jurisdiction, version and requested output in an approved private environment. Use [intake](templates/INTAKE.md) and [document inventory](templates/DOCUMENT_INVENTORY.md) to record gaps.
3. Use the specialist skills for review, drafting, negotiation, comparison, execution and lifecycle management. Record findings using the [issue register](templates/ISSUE_REGISTER.md) and the [execution checklist](templates/EXECUTION_CHECKLIST.md).
4. Run the optional offline checks in [validation guidance](docs/VALIDATION.md); a qualified human reviews the source, law, drafting and decisions.

## Capabilities and boundaries

The skills guide a review of legal and commercial terms, source-linked risk assessment, negotiation alternatives, drafting and changes, version comparison, signing-readiness checks and post-signature obligations. The included Python tools optionally inventory a PDF pack, extract a PDF text layer or run explicit local OCR with page references, validate structured records, evaluate narrow fictional cap and interval models, check source-to-decision references, flag recorded review gaps and produce an HTML visual comparison of UTF-8 text files. An optional Word utility creates native tracked changes for text edits in matching paragraph and table structures, including changed run boundaries; it rejects unsupported structural changes and complex content. A non-writing preflight checks whether a pair is supported; see [Word redlining](docs/WORD_REDLINING.md) for the bounded tool and manual Microsoft Word and LibreOffice Writer routes. The tools do **not** perform legal review, support general DOCX comparison, sign, send, file or verify execution. Do not claim comprehensive review when evidence or coverage is incomplete. Check current law and local professional rules for each matter. Human approval is required.

## Layout

- `skills/` — router and specialist task skills.
- `core/` — LEAN rules, evidence and risk standards.
- `knowledge/playbooks/`, `knowledge/clauses/`, `knowledge/precedents/`, `knowledge/transactions/` — contract-type guidance, illustrative drafting and deal workflows.
- `knowledge/practice/` — contract practice modules and source register.
- `knowledge/agents/`, `agents/`, `.codex/agents/` — supervised handoffs and host-specific role definitions; no independent agent is implied.
- `formal/` — a narrow research model and proof pilot, separate from legal conclusions.
- `templates/` — blank records, not legal precedents or prescribed forms.
- `contract_intelligence/`, `tests/`, `examples/` — offline utilities, checks and fictional fixtures.
- `docs/` — platform setup, architecture and limits.

See [capability matrix](docs/CAPABILITIES.md), [fictional NDA walkthrough](examples/nda/README.md), [fictional worked trace](examples/fictional-trace.md), [evaluation rubric](evaluations/RUBRIC.md), [PDF intake](docs/PDF_INTAKE.md), [pack inventory](docs/PACK_INTAKE.md), [implementation plan](docs/IMPLEMENTATION_PLAN.md), [agent workflows](docs/AGENT_WORKFLOWS.md), [platform setup](docs/PLATFORMS.md) and [validation](docs/VALIDATION.md). Keep confidential contracts and outputs in approved private storage, never in this public repository. AI assistance does not replace legal advice or professional judgment.

## Permissions

All rights reserved; no general use, modification, distribution or model-training licence is granted. See [LICENSE](LICENSE), subject to applicable law and hosting-platform terms. Contact the rights holder for permission. This is not an open-source licence.
