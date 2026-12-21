# Validation and limits

Run `python3 -m unittest discover -s tests -v` from the repository root. Run `python3 -m contract_intelligence validate examples/review.json` for a fictional review record; validation reports missing structural evidence, not legal quality or approval. Run `python3 -m contract_intelligence redline examples/baseline.txt examples/revised.txt /approved/private/comparison.html` for an escaped plain-text HTML comparison. Use an output path that does not exist; never store real matter data in this public repository.

Core record checks are deterministic and offline. The separate document utilities read PDF/DOCX and may run local OCR; no check establishes source authenticity, validates legal conclusions, inspects signature authority, generates general Word tracked changes or guarantees full-document coverage. Human source checks, document inspection and legal sign-off remain necessary. Platform discovery and real legal-user evaluation must be performed in each target host separately.

The restricted DOCX generator and its limitations are described in [Word redlining](WORD_REDLINING.md). Its tests require `python-docx` as a test-only dependency. XML reconstruction checks are not a Microsoft Word interoperability test.

## Agent and model checks

Run `python3 -m contract_intelligence check-handoff examples/formal/handoff.json`, `python3 -m contract_intelligence cap examples/formal/cap.json` and `python3 -m contract_intelligence check-transition examples/formal/transition.json`. These are offline structural checks or simulations. They do not establish source accuracy, legal applicability, reviewer independence or actual transaction states. See `formal/README.md`; Lean proof checking is a separate operation and must be reported as not run when unavailable.

`python3 -m contract_intelligence check-qa examples/formal/qa_incomplete.json` demonstrates blocked source, conflict and independent-QA fields. `check-intervals examples/formal/intervals.json` checks explicitly supplied numerical intervals. These utilities do not authenticate facts, decide legal conflicts or establish that any reviewer performed a review. `evaluations/contract_cases.json` contains reference fixtures; no model or professional evaluation has been performed.

`python3 -m contract_intelligence plan-agents examples/formal/agent_plan.json` builds a deterministic delegation plan. It does not dispatch agents or verify independence; see `docs/AGENT_WORKFLOWS.md` for actual host-test status.

`preflight-word` exercises the bounded Word comparison in memory without writing a result; it reports only the first unsupported feature and does not verify Word interoperability. See `docs/WORD_REDLINING.md` for manual Word comparison and review.

PDF intake tests use generated, fictional PDFs with an embedded text page, a blank page and an encrypted PDF; they check source preservation, page locators, private output permissions, refusal to overwrite and an oversized-stream flag. They do not evaluate OCR, scanned images, mixed layouts or legal review. See `PDF_INTAKE.md`.

## Evaluation suite

`python3 -m contract_intelligence eval-case evaluations/scenarios.json NDA-R01` produces a blind fictional case. `python3 -m contract_intelligence check-eval evaluations/scenarios.json evaluations/example-review.json` checks a deliberately incomplete sample reviewer record. `tests/test_evaluation.py` checks case integrity, blind output, missing criteria, invalid scoring and self-assessment labelling. These are not live model tests or independent legal review; see `evaluations/RUBRIC.md`.

Local OCR tests create a fictional image-only PDF, exercise Tesseract and Poppler when installed, and check page references, private output, scratch cleanup and refusal to overwrite. A single synthetic page is not an OCR accuracy evaluation. `python3 -m contract_intelligence check-trace examples/formal/trace.json` checks user-supplied references and blockers; it does not authenticate evidence or decisions. A reviewed source requires a reviewer and evidence reference; a resolved issue without a recorded decision remains blocked.

Pack inventory tests use generated PDFs to check hashes, page counts, duplicate and missing files, path containment, owner-only output and overwrite refusal. Unchanged DOCX headers and footers are checked for byte preservation; changed parts remain unsupported. Neither test is an application interoperability or legal review.

`check-extracted-evidence` compares issue quotations and supplied extraction metadata with a supplied trace record. It flags mismatched hashes/page counts, missing pages and quotations and unreviewable extraction statuses. It does not re-open original PDFs or authenticate supplied reports. An exit status of 1 means recorded structural blockers or quotation mismatches remain. See the [fictional NDA walkthrough](../examples/nda/README.md).

Use `--strict` with `check-qa`, `check-trace`, `check-eval`, `inspect-pack`, `extract-pdf` or `ocr-pdf` to return exit status 1 for reported unresolved findings. Existing report-only behaviour remains the default. `check-extracted-evidence` already returns 1 for blockers in either mode. Invalid inputs return 2. Output reports are retained when strict checks identify findings.

Evidence checks also report extraction availability for every listed document, including when the issue list is empty. Extracted pages remain unverified even when available.

`python3 -m contract_intelligence check-matter examples/formal/matter.json` checks a versioned inventory and exits 1 when current versions or expected documents remain outstanding. Reviewed coverage requires a recorded reviewer and evidence reference. These fields are assertions, not independently authenticated evidence.

Use `trace-to-matter /private/trace.json /private/matter.json --owner REVIEWER` to map a legacy trace into the versioned inventory. The original trace is retained inside the new private record, including issues and decisions. `matter-to-trace` recovers that original only while mapped source identity, version and coverage remain unchanged. These adapters do not authenticate records or automatically migrate later edits.

`check-decisions` validates a separate decision-history record. Each change records a source version, hash, locator, target, scope and claimed incorporation. Decisions record a disposition, owner, scope, source identity and evidence, with explicit supersession. Rejected, withdrawn or accepted-risk positions require a rationale. The checker does not inspect the draft or authenticate authority, evidence or incorporation.

`check-matter-decisions /private/matter.json /private/history.json` links a decision history to the supplied matter inventory and issue list. It flags outstanding coverage and stale versions or hashes, and rejects different matter IDs and unknown issue references. The check relies on the supplied records and does not inspect source or draft bytes.

`check-text-changes /private/history.json /private/source.txt /private/target.txt` checks supplied exact change text against bounded UTF-8 snapshots and verifies their hashes against the recorded change and approval. It reports missing or ambiguous text and mismatched claims. It does not inspect Word files, locate clauses semantically, detect unrelated edits or authenticate approval.
