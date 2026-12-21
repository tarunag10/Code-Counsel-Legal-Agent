# Word redlining

Install `python3 -m pip install -r requirements.txt` in an approved environment, then run:

```
python3 -m contract_intelligence word-redline /private/baseline.docx /private/revised.docx /private/redline.docx
```

The output uses native WordprocessingML insertion and deletion revisions. The tool supports text changes in matching paragraph and table structures, including changed run boundaries and per-run formatting. Unchanged text must retain the same run properties. Both files must have identical non-text package content and matching remaining document markup. Paragraphs longer than 4,000 characters and pairs exceeding a total comparison-work limit are rejected. Exact unique paragraphs found at different positions are treated as unsupported moves. This is a conservative detection rule and does not detect every possible move.

The tool is deliberately fail-closed. It rejects added or removed paragraphs, changed paragraph or table formatting, formatting changes to unchanged text, existing revisions, fields, links, content controls, notes, comments, media, embedded objects and signed files. Unchanged header and footer XML parts can be preserved byte-for-byte when both packages match; revisions and other unsupported content in them are rejected. Changes to headers or footers are not compared. It does not support general Word contracts or all Word features. For unsupported documents use an approved Word-capable comparison tool and inspect its output against both originals.

The tool cannot convert PDFs, identify moved clauses semantically or compare core properties. It never overwrites source or existing output files. New output is created with owner-only permissions and a partial output is removed if writing fails. It copies other package components and core properties from the baseline; revisions are attributed to Contract Intelligence using the runtime UTC date.

Automated tests reconstruct accepted and rejected text from revision XML for multi-paragraph, table and run-boundary examples, check run formatting and refusal cases. **Opening the output and accepting and rejecting revisions in Microsoft Word has not yet been verified.** Inspect the originals and output in Word before relying on it; this tool does not perform a legal review.

See [Microsoft's revision guidance](https://learn.microsoft.com/en-us/office/open-xml/word/how-to-accept-all-revisions-in-a-word-processing-document). Keep real matter files in approved private storage.

## Preflight and Microsoft Word comparison

Run `python3 -m contract_intelligence preflight-word /private/baseline.docx /private/revised.docx` to check whether the bounded generator supports a pair, without writing an output. A pass is not proof of Word interoperability, completeness or legal accuracy; failure identifies the first unsupported feature, not necessarily every one.

For documents outside the generator's scope, use an approved version of Microsoft Word's native comparison on authorised copies. For Word 2019 for Mac, Microsoft's documented route is **Review → Compare → Compare Documents**; select the correct original and revised versions and save the resulting comparison separately. See [Microsoft's Mac instructions](https://support.microsoft.com/en-us/word/compare-and-merge-two-versions-of-a-document). Word for Windows offers a [legal blackline comparison](https://support.microsoft.com/en-gb/word/compare-document-differences-using-the-legal-blackline-option). Its comparison options can affect which changes are shown, and an input containing prior tracked changes may trigger prompts. Decide how to handle existing revisions before proceeding; do not silently accept them. Interface details vary by version.

After comparison, inspect both original documents and the resulting new document, including headers, footers, footnotes, tables, comments, embedded material, tracked changes and schedules. Record any material Word does not compare. Reconcile the report with instructions and obtain qualified human review. A Word comparison is not a legal analysis, and this repository does not automate the Word interface.

## LibreOffice Writer alternative

LibreOffice Writer can compare documents and show tracked insertions and deletions. It can open DOCX as well as its native OpenDocument text format (`.odt`). For an authorised manual comparison:

1. Make working copies of both versions and identify the newer and older versions, including schedules and any prior tracked changes.
2. Open the **newer** document in Writer. Choose **Edit → Track Changes → Compare Document**, then select the older original. Menu wording can vary by version. LibreOffice describes this direction and resulting insertion/deletion marks in its [comparison guidance](https://help.libreoffice.org/latest/en-US/text/shared/guide/redlining_doccompare.html).
3. Review the comparison against both originals, including tables, numbering, formatting, headers, footnotes, comments, existing revisions and embedded objects. Record anything not compared or altered by conversion.
4. Save the comparison under a **new name** in approved private storage. Use `.odt` for a Writer-native working copy; if a recipient needs DOCX, save a separate DOCX copy and inspect it in their target application before relying on it.

LibreOffice notes that complex Microsoft Office layouts and attributes may be treated differently or unsupported on conversion; see its [compatibility guidance](https://help.libreoffice.org/latest/en-US/text/shared/guide/ms_import_export_limitations.html). Neither the format nor the comparison validates legal meaning or guarantees that every change is captured. Existing revisions require an explicit review and handling decision.

**Verification status:** LibreOffice 26.2.2.2 was found locally. A synthetic GUI test encountered a user-profile lock, and an isolated headless attempt did not start. No LibreOffice comparison or ODT/DOCX round trip has been verified by this project. This is a documented manual alternative, not an integrated or tested automated backend.
