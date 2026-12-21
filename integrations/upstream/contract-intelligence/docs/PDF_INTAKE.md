# PDF intake and source review

The optional local `extract-pdf` utility uses [pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) to extract a PDF's existing text layer page by page. It records a document ID, SHA-256 of the exact source bytes, page numbers, extraction status and unverified text. It performs no network requests and does not modify the source.

Install `python3 -m pip install -r requirements-pdf.txt` in an approved environment. `pypdf` is a separately installed BSD-3-Clause dependency; no third-party source code is bundled here. Use approved private paths:

```sh
python3 -m contract_intelligence extract-pdf /approved/private/source.pdf /approved/private/extracted.json --document-id D1
```

The output contains potentially privileged contract text. It is created exclusively with requested mode `0600` subject to the operating system and filesystem; existing files and the source are never overwritten. Do not place actual contracts or extracted text in this public repository. Use an approved encrypted private workspace and follow retention, privilege and access controls.

## Review and limitations

- **All pages require inspection.** Extracted text may omit, reorder or misread text and cannot establish authenticity, signature validity, page completeness, table structure or legal meaning. Retain original documents and cite document ID and actual page number.
- **Text-layer command does not run OCR.** An empty result can be a blank page, image-only scan, a defective text layer or extraction failure. A non-empty result can still miss text or figures. Use a separately approved OCR workflow where needed and compare it against the original page; do not treat OCR output as verified evidence.
- **Conservative limits.** The input limit is 50 MiB, the page limit 500, and pages with content streams larger than 5 MiB after decoding are flagged and skipped. These are resource controls, not security guarantees; decoding itself can consume substantial memory. Process unknown or hostile files only in an appropriately isolated environment with time and memory limits. See [pypdf's extraction notes](https://pypdf.readthedocs.io/en/stable/user/extract-text.html).
- **Encrypted PDFs** require an authorised unlocked copy. Extraction failures and oversized or empty pages remain outstanding, not completed reviews. A clean command exit does not mean all pages contain reliable text.
- Extracted text and human corrections are derivatives. Record the original hash, version, method, per-page quality and reviewer separately; never replace the source with the extracted version or infer contract approval.

The text-layer tool does not connect to a document-management service, run OCR, assemble indexed bundles, convert DOCX/ODT, or publish files. Those remain separate workflows requiring their own integration and checks.

## Optional local OCR

`ocr-pdf` is a separate, explicit local route; the text-layer extractor never triggers it automatically. It requires locally installed `pdftoppm`, Tesseract and the requested Tesseract language data, plus the Python PDF dependency. The caller must supply an existing approved private scratch directory and a page range of at most 20 pages:

```sh
python3 -m contract_intelligence ocr-pdf /approved/private/source.pdf /approved/private/ocr.json --document-id D1 --scratch-dir /approved/private/scratch --page-start 1 --page-end 3 --language eng
```

The adapter creates an isolated temporary subdirectory, snapshots the source, renders one page at a time and removes temporary files on normal completion. An interruption or system failure may leave scratch files: handle them under the organisation's retention and secure-storage policy. The output is created exclusively with requested mode `0600`, includes source hash and page numbers, and labels OCR text unverified. A failed or empty page is flagged; inspect every original page and compare output before use. The 2,500-pixel render limit and 60-second per-tool timeout can affect legibility; results depend on scan quality, language data, handwriting, tables and layout. Source size, page count and process limits do not make hostile files safe; use appropriate isolation and resource controls.

Local testing used Tesseract 5.5.2 and Poppler `pdftoppm` 26.03.0 on one generated image-only page. It does not establish accuracy across scans, legal documents or languages. No remote OCR provider or automatic fallback is configured.

To compare multiple OCR batches against an existing text extraction, provide the extraction JSON and a JSON list of OCR reports to `python3 -m contract_intelligence reconcile-ocr /private/extraction.json /private/batches.json /private/readings.json`. The output preserves each reading and flags differing non-empty text. All pages require review, including matching readings. Source identity is checked against supplied hashes and page counts, not authenticated independently.
