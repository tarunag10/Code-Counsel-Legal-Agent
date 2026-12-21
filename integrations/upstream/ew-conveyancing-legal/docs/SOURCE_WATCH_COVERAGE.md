# Source-watch coverage and limits

The GitHub workflow [source-watch.yml](../.github/workflows/source-watch.yml) is configured for Mondays at 06:17 UTC, manual dispatch and selected pushes to `main`. GitHub reported it active on 13 December 2026; that is configuration status, not evidence of a successful scheduled run or complete coverage. GitHub schedules are best effort. The separately installed plugin does not itself run this workflow. Check [Actions](https://github.com/tarunag10/ew-conveyancing-legal/actions/workflows/source-watch.yml) and the run artifacts for current operational evidence.

## Scope and method

The watcher loads monitored entries from the source index, including merged building-safety supplements, and requests allowlisted public HTTPS sources only. It prefers structured GOV.UK content and legislation XML when available, with a reported fallback to publisher content. Other suitable pages use normalized content; PDFs are fingerprinted as bytes. Requests have an eight-second timeout and a 2,000,000-byte response ceiling. Redirects are permitted only within approved origins. A changed fingerprint is a technical observation, not proof of a legal amendment; unchanged content is not proof of current law.

The index is not a comprehensive map of legislation, cases, lender instructions, forms, jurisdictions or changes. The watcher does not automatically review linked documents or establish commencement, transitional effect, legal relevance or matter applicability. UK Finance Handbook automated monitoring is excluded pending appropriate permission; inaccessible publisher material requires authorised manual checking. See [triage and source access](SOURCE_WATCH_TRIAGE.md).

## Baselines and failure

The workflow restores cached fingerprints and saves a new cache and an artifact. If no prior cache exists, it creates an empty baseline: first observations cannot detect earlier changes. Caches and artifacts may expire or be evicted; keep review evidence in accordance with the firm's retention policy. A representation change or migration from an older raw fingerprint is not treated as a substantive legal change. Do not close earlier review items solely because a newer scan succeeds.

A changed compatible fingerprint enters the legal review queue; restricted access and fetch failures enter an access queue. The issue helper creates or updates review issues as described in [triage](SOURCE_WATCH_TRIAGE.md); inspect the run report for all failure states, including isolated fetch failures. Failed retrievals and missing baselines are not evidence of unchanged law. The workflow's success alone does not mean every source was accessible or every observation reviewed.

A qualified reviewer must inspect the authoritative source, effective dates, transitional provisions, territorial scope and affected material, decide the outcome, and approve any changes. Nothing in the watch automatically changes legal rules, certifies a matter or updates a separately distributed plugin. Keep client information out of monitored URLs, issues, artifacts and logs.
