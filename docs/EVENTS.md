# Event contracts and evidence

Envelope: `{"kind":"matter.intake","matter_id":"MATTER-1","event_id":"unique-event-id","payload":{...}}`. event_id is optional: the router derives a stable hash-based ID from kind, matter ID and canonical payload. A reused ID with a different body is rejected. IDs are scoped by the app and matter ID; use opaque identifiers.

| Kind | Required payload |
|---|---|
| matter.intake | title, jurisdiction, client_ref, summary; optional practice, tags |
| document.received | doc_id, version, text, title, document_type; optional tags, received_on |
| deadline.observed | key, label, due_date, evidence |
| transaction.condition | key, label, status, evidence |
| contract.obligation | key, label, due_date, evidence; optional notice_date, responsible_party |
| knowledge.candidate | key, title, evidence |
| activity.logged | key, description, minutes, performed_on, actor |
| report.requested | as_of |

Internal events tick, artifact.created, regulation.observed cannot be submitted by inbox/API callers. The watcher emits regulation.observed internally. See `codecounsel/events.py` for input validation.

Validate an envelope offline without opening a database:

```bash
python -m codecounsel validate-event examples/inbox/01-intake.json
```

It prints `{"valid": true, "kind": ..., "matter_id": ..., "event_id": ...}` or a
structured error with exit code 1. It rejects unknown/missing envelope fields,
invalid identifiers and internal event kinds, exactly as `submit` and the inbox do.

Dates use ISO YYYY-MM-DD. A date mentioned in text is not automatically a legal deadline. Condition status is one of outstanding, satisfied_claimed, waived_claimed, not_applicable_claimed; a review attests the status, not completion authority. Document types: correspondence, contract, evidence, transaction, precedent, other. A new version must use a new ID and is treated as superseding the previous version.

Evidence: `{"doc_id":"D1","version":"v1","sha":"<SHA256>","start":0,"end":12,"quote":"exact text"}`. Offsets are Unicode character indices, zero-based, end exclusive. Generate a citation using:

```bash
python -m codecounsel --db private/matters.sqlite citation MATTER-1 D1 v1 0 12
```

The source must exist in the same matter with the exact hash, quote and current version. No citation may silently refer to a different matter or superseded version. This is a traceability check, not an assurance that text supports a legal conclusion.

See `examples/inbox` for fictional inputs. Intake must be processed first; a file sorted before its prerequisite will be rejected. Files are moved to processed or rejected; processed indicates acceptance, not successful legal processing. Use status and QA records to inspect outcomes.
