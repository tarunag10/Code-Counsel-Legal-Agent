# Contributing

This repository is **research-only, all rights reserved** (see [LICENSE](LICENSE)).
Public visibility is not an open-source licence: do not assume permission to fork,
redistribute or commercialise it. Contributions are accepted at the maintainer's
discretion, and by opening a pull request you confirm you have the right to submit
the material and that it contains no client data, privileged material or
third-party confidential information.

## Development setup

Python 3.11+ is required. There are no third-party runtime dependencies.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

`jsonschema` is only needed for schema-backed specialist handoff imports (see
`integrations/requirements.txt`).

## Test, lint and eval commands

```bash
python -m unittest discover -s tests -v
python -m ruff check .
python -m mypy
python -m coverage run -m unittest discover -s tests && python -m coverage report --fail-under=70
python evals/run_evals.py
python -m codecounsel --db :memory: demo
python -m codecounsel.specialists --db :memory: demo     # needs jsonschema
```

CI runs these on Python 3.11–3.13 (see `.github/workflows`).

## What to change

- **Keep it offline and deterministic.** New tests and evals must not call the
  network or a live model. Use fictional matters only.
- **Preserve the safety boundaries.** Do not add automatic sending, filing,
  billing, deadline calculation or legal conclusions. Approval must stay a human
  action that only marks a private draft reviewed.
- **Evidence stays exact.** Citations are `{doc_id, version, sha, start, end, quote}`
  and must match stored text; do not loosen `Store.validate_citation`.
- **Do not edit vendored upstream material** under `integrations/upstream` unless
  the change is required for the integration, and never rewrite the pinned hashes
  in `integrations/manifest.json` to make a check pass.
- **No new heavy dependencies.** Prefer the standard library; anything new must be
  optional and justified.
- **Never relicense.** Do not change `LICENSE`.

## Code conventions

- Stdlib-only runtime code, compact style (ruff ignores `E701`/`E702`).
- Validate at the boundary: add event or CLI input checks in `codecounsel/events.py`
  or the parser, not deep inside handlers.
- Error messages must not include document content, and job/worker errors report
  only the exception type.
- Add a regression test for every bug fix, and an eval case when the change touches
  an agent contract or approval rule.

## Reporting

- Bugs and feature ideas: open an issue using the templates.
- Security issues: follow [SECURITY.md](SECURITY.md) — never a public issue, never
  with real client data.
