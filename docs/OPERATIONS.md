# Private operation

1. Use Python 3.11+ on an authorised workstation or private VPS. Work in a private directory separate from repository source.
2. Use a dedicated OS user; restrict access, encrypted disk/backup, and network egress. The local database is permission-restricted on creation but remains plaintext. Do not sync the private directory to GitHub.
3. Start `python -m codecounsel --db /srv/codecounsel/private/matters.sqlite serve --inbox /srv/codecounsel/private/inbox --interval 30` from the project source. Configure your OS/service manager to restart it. Deployment is **not** performed by merely creating the repository.
4. Monitor worker logs, queue states and review records. A job is retried at most three times; after failure, inspect the event, repair the underlying issue, and explicitly requeue a failed job with `retry-failed JOB_ID --reason "Resolved provider error"` or submit a corrected new event where safe. No automatic external notifications are configured. Escalations are private artifacts.
5. The daily sweep is Europe/London by default, and retriggers when matter input or review count changes. Monday client reports and deadline/obligation alerts are deduplicated by state. A stopped process cannot guarantee deadlines will be caught; check status every day.
6. Backup using SQLite's backup API or while the worker is stopped. The audit log is hash chained, tamper-evident for ordinary modifications, not protected against a privileged actor rewriting the chain. It includes review notes and must remain private.
7. Use one trusted inbox producer, owner-only directory and single worker. Jobs are transactionally committed, with rollback on failure. No distributed leases, high availability, authenticated reviewer identity, or multi-user permission system yet.
8. For deadline and legal review, validate actual source, order, effective service, calendar, facts and applicable jurisdiction manually. Do not rely on a candidate escalation to control a live deadline.
9. Run `approvals --matter MATTER-1` before a review session to see which drafts are waiting, whether QA passed and which attestations are required. Run `audit-sensitive --matter MATTER-1` to review advisory sensitive-data findings (masked values only) before sharing or exporting any text; it never modifies records and is not a clearance.
10. Run `python evals/run_evals.py` after upgrading or before a release to confirm the offline contract still holds (no network or model required).

## Optional inference

The offline templates and screening do not require an API. Authorised operators can opt in using an OpenAI-compatible chat-completions endpoint:

```bash
export CODECOUNSEL_MODEL_BASE_URL=http://127.0.0.1:1234/v1
export CODECOUNSEL_MODEL=your-authorised-model
# API key, if necessary, comes from environment, not repository or database.
python -m codecounsel --model --db private/matters.sqlite serve --inbox private/inbox
```

Remote endpoints require HTTPS and `CODECOUNSEL_ALLOW_REMOTE_MODEL=YES`; configure only after provider, retention, processing, privilege and firm authorisation checks. The remote model receives bounded excerpts of correspondence, document text for semantic screening, or report counts. This explicit opt-in is not a DPA or firm approval. The response is always an unverified draft/only an evidence-matching suggestion. Redirects are forbidden; no tools, shell access, or browser are given to the model. With a model enabled, malformed output or network faults can cause bounded job retries. Live provider compatibility has not been demonstrated.

## Source watcher

Pass `--sources private/sources.json` to serve/cycle, or use `watch private/sources.json`. Register only official HTTPS pages on the built-in domain allowlist. Example official collection and regulatory index URLs are in `examples/sources.example.json`; polling is disabled until explicitly configured. Index pages are not comprehensive coverage of their linked documents. Each source has source_id, url and tags matching matter practice/jurisdiction or explicit tags. First fetch sets baseline. Changed response hashes and a bounded plain-text diff are routed to matching active matters; review effective law separately. HTML normalization is heuristic; changes may be noise or omitted from the bounded diff. HTTP redirects, oversized responses, unsupported domains and failed fetches are reported rather than treated as no change. The continuous worker checks once per day per process (restarts may repeat a poll); errors require operator follow-up.

## Next stage

Before any live case: integrate authorised document extraction and case management; introduce identity and role-based access; validate deadline logic against official sources and matter-specific facts; test model/provider, threat boundaries, backup/restore, source polling, notification delivery, and independent legal review.
