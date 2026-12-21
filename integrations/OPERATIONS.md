# Specialist integration operator guide

## Profile inspection and knowledge lookup

```bash
python -m codecounsel.specialists profiles conveyancing
python -m codecounsel.specialists plan conveyancing --profile registered-freehold-purchase
python -m codecounsel.specialists plan litigation --profile part8
python -m codecounsel.specialists plan contract --profile NDA
python -m codecounsel.specialists lookup conveyancing TR1
python -m codecounsel.specialists lookup litigation cpr.6.14
python -m codecounsel.specialists search contract renewal --limit 10
```

Lookup and plan outputs retain pinned source links and original verification status. They are historical research references, not legal determinations. Profile selection is an operator choice: the runtime recognises an exact, unique profile tag in core matter intake, otherwise prompts for explicit selection. Configure additional specialist domains explicitly for a multi-practice matter:

```bash
python -m codecounsel.specialists --db private/matters.sqlite configure MATTER-1 conveyancing registered-freehold-purchase
python -m codecounsel.specialists --db private/matters.sqlite run
```

New documents are screened on the practice specialist queue, preserving local exact quotes and document version/hash citations. Superseded document tasks are skipped or blocked as appropriate. The source reference corpus is separate from private matter evidence.

## Import supported upstream handoffs

The envelope contains format, matter_id, payload and optional bindings (plus optional extractions for contract trace). Supported formats:

| Format | Contract |
|---|---|
| conveyancing-handoff | Pinned `schemas/agent-handoff.schema.json` |
| litigation-evidence-handoff | Pinned `schemas/evidence-handoff.json` |
| contract-trace | Pinned `contract_intelligence/traceability.py` |
| contract-handoff | Pinned `contract_intelligence/assurance.py` |

The payload's matter ID must exactly match the existing local matter ID. JSON schemas use Draft 2020-12 and date/URI format validation. Contract structural validators are loaded only from their two pinned, hash-checked public source modules. Duplicate IDs, dangling references, schema errors and invalid extraction structures are rejected as applicable.

```json
{
  "format": "contract-trace",
  "matter_id": "SYNTHETIC-1",
  "payload": {
    "matter_id": "SYNTHETIC-1",
    "documents": [
      {"id":"D1","version":"v1","sha256":"<source SHA256>","page_count":1,"coverage":"partial"}
    ],
    "issues": [
      {"id":"I1","document_id":"D1","page":1,"quote":"Exact words in source","status":"open"}
    ],
    "changes": [],
    "decisions": []
  },
  "bindings": {
    "D1": {"doc_id":"LOCAL-D1","version":"v1","sha":"<local text SHA256>"}
  }
}
```

The placeholders above are not an executable live handoff. Import the corresponding original documents through the existing trusted core inbox before importing the handoff. For each explicitly supplied binding, the adapter checks the current matter-local document/version, text SHA-256, quote and locator. Litigation page/paragraph anchors require supplied offsets; paragraphs are blank-line separated and text pages form-feed separated. Contract trace original-file hashes must equal the local text hash for directly linked evidence; a PDF's raw-byte hash is not its extracted-text hash. Mismatches remain review blockers, not guessed matches. Conveyancing upstream quote locators do not encode version/hash: binding is a supplied attestation and current local quote match, not proof of original upstream source identity. Contract handoff records without quotes remain non-projectable. An operator must verify source authenticity, extracted page completeness, authority, context and applicable law.

```bash
python -m codecounsel.specialists --db private/matters.sqlite import-handoff private/upstream-handoff.json
python -m codecounsel.specialists --db private/matters.sqlite run
python -m codecounsel --db private/matters.sqlite show SYNTHETIC-1
```

Instead, place envelope files in `private/handoffs` using atomic rename, with integrated serve running. The inbox processes original core intake/document events before handoffs. A file moved to processed means accepted, not legal approval. Duplicates derive identical queue IDs; original handoff and extracted fields are retained privately. Incompatible or missing assertions, risk levels, unresolved authority IDs and role checks remain visible rather than silently upgraded. The role plan does not demonstrate independent execution by those upstream roles.

## Reviewer-controlled handoff to core agents

Once a specialist source-linked draft has passed structural QA and a trusted reviewer has reviewed it via existing `python -m codecounsel ... review ARTIFACT_ID approve --reviewer ... --note ...`, a separate explicit step can project a new **candidate** core deadline, condition or obligation. The reviewer chooses the local evidence indices and supplies the actual label and date/status; the extension refuses stale sources or unreviewed artifacts.

```json
{
  "artifact_id": "ARTIFACT_ID",
  "event_kind": "deadline.observed",
  "citation_indices": [0],
  "payload": {"key":"candidate-review","label":"Asserted due date requiring legal verification","due_date":"2027-01-15"}
}
```

```bash
python -m codecounsel.specialists --db private/matters.sqlite forward private/projection.json \
  --reviewer "Authorised reviewer" --note "Candidate record only; legal deadline to verify"
```

This neither verifies the due date nor approves a condition or obligation. Core review controls still apply. No upstream approval status is imported as local clearance.

## Operations, testing and retry

Use `status`, existing core status, private records and audit verification. Specialist jobs retry three times and roll back on failure; explicitly requeue repaired failures using `retry JOB_ID --reason "..."`. Integrated worker should be the single process used for both queues. It rescans persisted matter/document events idempotently; a large-volume production installation still needs measured throughput, stronger incremental indexing, authentication and operational alerting. Only the operator can configure remote core model use, official source polling or external systems. Never upload private databases, handoff inboxes, binder documents or model credentials.

Inherited corpus and role definitions are maintained in independently pinned upstream repositories. Refresh only by an explicit future, reviewable corpus import; do not silently replace source versions.

## Building society execution: pending source update

The pinned conveyancing corpus includes the 21 December 2026 PG8 and PG31 source review and remains subject to practitioner approval. Screening now flags DS1, DS3 and building society mentions for registration review, but does not apply or verify execution rules. For deeds executed on or after 1 January 2027, consult current PG8 section 5.3, PG31 section 2.7 and SI 2026/1115, then obtain qualified practitioner review. Record execution date separately from application date; check signatories, witnessing, delivery, and any applicable pre-existing method. The PG31 board-authorised receipt practice is evidence of satisfaction in its stated circumstances, not a general deed execution rule. The corpus is pinned to upstream commit cdd84c077311a8e6038ed9c72317b24dfb2653a1 with individual verified checksums. No output constitutes legal approval.
