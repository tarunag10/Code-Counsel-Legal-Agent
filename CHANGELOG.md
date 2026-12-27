# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses
`MAJOR.MINOR.PATCH` versions. The project remains a research prototype; no
stability or production-readiness guarantee is offered.

## [Unreleased]

### Fixed

- CLI no longer emits a traceback for an unopenable database path (directory,
  corrupt file, permission error); it returns a structured JSON error with exit 1.
- `audit-sensitive` and other read-only commands no longer create a private
  database file as a side effect.
- The source watcher now validates the official HTTPS host allowlist on every
  observation, not only when fetching over the network.
- Malformed model provider responses (bad JSON, missing fields, empty or oversized
  content, unreachable endpoint) raise a clean `ValueError` instead of `KeyError`
  or an unhandled socket error.
- File-inbox ingestion rejects unreadable files instead of crashing the worker,
  never marks an accepted event as rejected when processing fails, and reports a
  failed move.
- `serve` loops keep running (logging the error type only) when a cycle raises.
- Approving a `condition-review` draft whose linked condition record is missing
  returns a `ValueError` instead of `StopIteration`.
- Event validation error messages are deterministic (sorted missing/extra fields)
  and invalid dates always report `date must be YYYY-MM-DD`.
- Specialist profile selection no longer writes a duplicate audit entry or bumps
  the revision when the selected profile is unchanged.

### Added

- `--version` on both `code-counsel` and `python -m codecounsel.specialists`.
- `validate-event` CLI command: offline dry-run validation of a JSON event envelope
  without touching a database, with structured JSON output.
- `approvals` CLI command: lists draft artifacts awaiting human approval with QA
  state, required attestations and approvability.
- `audit-sensitive` CLI command and `codecounsel/redact.py`: read-only,
  masked sensitive-data audit across matters, documents, records and drafts
  (advisory only; never modifies or returns raw values).
- Deterministic offline eval suite (`evals/cases/core-runtime.json`,
  `evals/run_evals.py`) covering demo completion, determinism, approval gates,
  citation integrity, redaction audit and the approvals report.
- `dev` optional dependency extra (`pip install -e ".[dev]"`).
- Repository hygiene: `SECURITY.md`, `CONTRIBUTING.md`, `AGENTS.md`,
  `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, `.editorconfig`, `.github/dependabot.yml`,
  pull-request template and issue templates.
- CI runs the offline eval suite and the specialist knowledge verification on
  every push and pull request.

## [0.1.0] - 2026-12-20

- Initial public research prototype: twelve supervised agents, event router,
  SQLite queue, evidence-linked drafts, approval gate, source watcher, optional
  model adapter, and additive specialist integration (0.2.0-research).
