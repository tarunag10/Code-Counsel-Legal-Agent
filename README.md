# Code Counsel Legal Agent

**Research prototype | v0.1.0 | All rights reserved**

A standalone event-driven runtime for twelve supervised legal agents. Built to explore how legal practice tools can become continuous, evidence-linked workflows rather than isolated chat sessions.

This public repository is available for inspection and research reference, **not open-source software**. No general permission to run, reuse, modify, distribute, commercialise or train models on these materials is granted. See [LICENSE](LICENSE), subject to applicable law and GitHub's Terms of Service. Public visibility does not technically prevent cloning or forking. Contact the rights holder for permission.

## The agents

| Agent | Autonomous work in this prototype |
|---|---|
| Matter intake | Opens provisional matter records, classifies practice, queues conflict and engagement review |
| Deadline | Captures ISO-date candidates and evidence-backed date assertions; escalates approaching and overdue candidates |
| Correspondence | Triages incoming messages, identifies request/urgency indicators and prepares an acknowledgement draft |
| Due diligence | Screens each document as it arrives; retains version-linked candidate issue and evidence registers across the collection |
| Transaction | Maintains condition precedent/deliverable records, claimed and reviewed statuses; produces readiness snapshots |
| Disclosure | Records evidence inventory, confidentiality and potential privilege indicators, review priorities without deciding disclosure |
| Regulatory intelligence | Detects configured public source byte changes, computes bounded text differences and matches them to active matter tags |
| Contract obligations | Records clause candidates, asserted due/notice dates, owners and escalations |
| Knowledge management | Queues precedent candidates; requires explicit review before storing approved matter-scoped knowledge; flags superseded sources |
| Quality assurance | Checks source versions, exact quotes/offsets, hashes, matter boundaries and linked record consistency before approval |
| Billing support | Produces draft narratives from expressly logged observed work duration; never invents or posts billable time |
| Client reporting | Schedules Monday drafts and on-demand reports of matter progress from candidate registers |

All twelve are executable handlers with distinct routing and persistent state. The default is fully offline and deterministic. Optional model assistance applies to correspondence/report drafting and bounded semantic candidate screening in due diligence and disclosure. Model content has no execution permissions; proposed source quotes must match stored text exactly. This is not a fully independent LLM agent for every role.

## Architecture

```mermaid
flowchart LR
  I[Private intake / JSON inbox] --> E[Validated event router]
  W[Official source watcher] --> E
  T[Daily sweep] --> E
  E --> Q[Durable SQLite job queue]
  Q --> A[12 agent handlers]
  A --> R[Private matter and evidence registers]
  A --> D[Review drafts]
  D --> V[Quality assurance job]
  V --> H[Human decisions]
  H --> R
  R --> T
```

Private data never needs to pass through ChatGPT. The single-process worker runs continuously on an authorised local machine or private VPS. Network access is off by default except for explicitly enabled source watching or model drafting. No external message, court filing, completion authorisation, payment, invoice, legal advice or client instruction is automatically sent or implemented.

## Run (authorised owner only)

Python 3.11+; no third-party runtime dependencies.

```bash
python -m codecounsel --db :memory: demo
python -m unittest discover -s tests -v
```

The fictional demo dispatches every agent and produces private review drafts. For persistent test data, use a fresh private directory:

```bash
python -m codecounsel --db private/demo.sqlite demo
python -m codecounsel --db private/demo.sqlite status
python -m codecounsel --db private/demo.sqlite show DEMO-001
python -m codecounsel --db private/demo.sqlite audit-verify
```

For a continuous private worker connected to a trusted local inbox:

```bash
python -m codecounsel --db private/matters.sqlite serve --inbox private/inbox --interval 30
```

Drop authorised JSON event files into the inbox by atomic rename. Use an explicit event ID to deduplicate retries. The worker accepts events, runs queued tasks, revisits date-based checks and sends generated artifacts through QA. Inspect status regularly; a failed job remains in the queue history. Stop with Ctrl-C; pending jobs persist.

For a one-shot sweep:

```bash
python -m codecounsel --db private/matters.sqlite cycle --inbox private/inbox
```

See [operations](docs/OPERATIONS.md), [event contracts](docs/EVENTS.md) and [integration roadmap](docs/INTEGRATION.md).

## Review and approval

```bash
python -m codecounsel --db private/matters.sqlite show MATTER-1
python -m codecounsel --db private/matters.sqlite approvals --matter MATTER-1
python -m codecounsel --db private/matters.sqlite review ARTIFACT_ID approve --reviewer "Authorised reviewer" --note "Verified sources and scope"
```

`approvals` lists drafts awaiting human decision with their QA state, required
attestations and whether they are currently approvable. `review` records the
decision; it never sends, files, bills or completes anything. Replace the
placeholder IDs with real private IDs. Matter opening also requires
`--conflict-reviewed`; approval of a precedent also requires `--precedent-reviewed`.
These flags record the trusted operator's attestation, not independent verification
of their identity or work. QA passes structural/provenance checks only.

## Offline checks and sensitive-data audit

```bash
python -m codecounsel --version
python -m codecounsel validate-event examples/inbox/01-intake.json
python -m codecounsel --db private/matters.sqlite audit-sensitive --matter MATTER-1
python evals/run_evals.py
```

- `validate-event` validates an event envelope offline and does not touch a database.
- `audit-sensitive` is a read-only, advisory pattern scan of stored matters,
  documents, records and drafts. It reports categories and masked previews only and
  never returns raw source text or modifies a record; a clean result is not a
  clearance and privilege is not determined.
- `evals/run_evals.py` runs the deterministic offline eval suite (no network, no
  model) covering demo completion, determinism, approval gates, citation integrity
  and the audit/approval reports.
- Read-only commands (`agents`, `status`, `show`, `citation`, `audit-verify`,
  `approvals`, `audit-sensitive`) never create a database file.

## Scope and verification

- The application is a research-quality, single-trusted-operator local runtime, not a production multi-tenant legal practice management system.
- Document input is UTF-8 text with explicit version and metadata; PDF/DOCX/OCR extraction, mailbox ingestion, SSO, role isolation and external practice-system integrations are future work.
- Deadline dates are candidates or supplied assertions; there is no general procedural time-computation or holiday service. Regulatory changes are detected page observations, not verified changes in law.
- Source/drafting adapters are optional; synthetic source and mock model tests are provided, but no live model or official-page network test has been conducted.
- Retain confidential matter records only in an authorised private environment. SQLite is not encrypted by this application; OS/VPS controls, backups, access security, privacy and professional review are required.
- The sensitive-data audit is a bounded, conservative pattern scan for triage. It is advisory, does not determine privilege, may miss values and must not be treated as a redaction or clearance tool.
- No private client data, credentials, or proprietary material from other Code Counsel repositories is included.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for dev setup, test/lint/eval commands and
change rules, and [SECURITY.md](SECURITY.md) for private vulnerability reporting and
the security model. The project is research-only, all rights reserved — see
[LICENSE](LICENSE).
