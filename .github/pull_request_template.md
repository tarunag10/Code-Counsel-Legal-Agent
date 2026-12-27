## Summary

<!-- What does this change and why? Link any related issue. -->

## Type

- [ ] Bug fix
- [ ] Feature (keeps the offline/draft-only safety model)
- [ ] Test or eval only
- [ ] Docs / repo hygiene

## Safety checklist

- [ ] No real client data, credentials or database files in the diff (fictional matters only)
- [ ] No automatic sending, filing, billing, deadline calculation or legal conclusions added
- [ ] Approval gates, citation checks, event validation and the source allowlist are not weakened
- [ ] Vendored files under `integrations/upstream` untouched (or the change is required and hash-pinned)
- [ ] `LICENSE` untouched
- [ ] No network calls or live model calls in new tests or evals

## Verification

```bash
python -m unittest discover -s tests -v
python -m ruff check .
python -m mypy
python evals/run_evals.py
python -m codecounsel --db :memory: demo
```

<!-- Paste the result, or note any pre-existing failures you did not introduce. -->

## Notes for the reviewer

<!-- Anything deferred, risky or worth a second look. -->
