# PDF page review and conflicting evidence

## Preparing a page for inspection

For approved private matter data, install the optional pinned dependencies in `requirements-pdf-test.txt`. Run in an isolated, resource-limited environment, since PDFs can contain hostile or expensive content. The `pypdf` extractor checks the text layer and `PyMuPDF` renders the page. The JSON loader limits files to 2 MB, which is below the library's 10 MB source-byte ceiling.

```
python -m src.pdf_visual_review /approved/private/document.json /approved/private/anchor.json /approved/private/page.png > /approved/private/review-template.json
```

The command checks the source hash and renders the physical page, respecting its rotation. It refuses to overwrite an existing image, encrypted or missing pages, oversized dimensions and pages whose crop box differs from the media box. The template is explicitly unreviewed. A human should inspect the original source and complete the template, then attach it to the document's `visual_reviews`. Only a complete-page attestation for the exact document, version, source hash, page, quote and offsets, with an image hash matching a fresh render, can clear the PDF-specific blocker. Missing, duplicate, uncertain, stale or contradictory attestations remain blocked. Renderer upgrades may change image hashes and require re-review.

Reviewers must check the original page, including images, handwriting, annotations, stamps, ordering and missing content. If the text layer omits material, the page is partially scanned, the document is cropped or the rendering is questionable, mark it incomplete or uncertain. This workflow does not convert manual transcriptions or OCR into structurally verified source text. Empty or inconsistent extraction remains blocked. A matching review record is a **caller assertion**: code does not prove that a review occurred, authenticate a reviewer, establish source authenticity, or approve legal use. Human review and legal relevance remain separate requirements.

## Comparing claims

Findings may carry both `claim_id` and `claim_value`; events may carry `claim_id`, with the event date used as the claim value. Use the same identifier only for the same specific proposition, such as `order-1.hearing-date`, and use different identifiers for different hearings or obligations. Exact, trimmed string values are compared across findings and events. Differing values raise a blocker naming every participating record; neither the records nor their evidence are overwritten. Incomplete claim identifiers and values are invalid. This comparison does not infer semantic equivalence, order hierarchy, supersession or legal significance. The legacy same-kind/different-date heuristic continues when claims are not distinguished.

`evidence_gated_service_date` now requires a valid, unblocked case graph and `event_id`. The selected event's type, date, evidence and matter must match the event record. Missing or disputed evidence and recorded or detected conflicts block the calculation. This does not demonstrate that the case graph contains every order or statement, or establish the absence of unrecorded conflicts. Final legal and human review remains mandatory.
