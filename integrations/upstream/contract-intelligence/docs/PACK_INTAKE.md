# Local PDF pack inventory

Create a JSON manifest in private storage, with a non-empty `documents` list. Each entry needs a unique `id`, a `version`, and a PDF `path` relative to the source root. Optional `expected_pages` is a positive integer and `expected_sha256` is a lowercase, 64-character hexadecimal digest independently obtained from the expected source. See the fictional `examples/formal/pack-manifest.json`.

Install `requirements-pdf.txt` and run:

```sh
python3 -m contract_intelligence inspect-pack /private/manifest.json --source-root /private/pack --output /private/inventory.json
```

The report records the supplied identifier and version, computed SHA-256, page count where readable, and flags for missing, duplicated, encrypted, mismatched, oversized or unsupported sources. It is written exclusively with owner-only permissions and will not overwrite the manifest, source files or an existing output. Paths cannot escape the root. Limits are 100 files, 50 MB per file and 500 pages per file. A successful command can still contain open flags; inspect each entry.

All coverage remains **not reviewed**. A digest only compares bytes with a supplied value; it does not establish authenticity, completeness, authority or legal effect. The inventory does not discover omitted documents, inspect page contents, assess OCR or establish a reviewer's work. Reconcile it with instructions and originals, record missing schedules and conduct a separate page-by-page review. Processing untrusted documents still requires an appropriately isolated environment and security controls; the size limits are not a sandbox. Keep manifests and reports in approved private storage.

For a combined inventory and extraction report, run `python3 -m contract_intelligence reconcile-pack /private/manifest.json --source-root /private/pack --output /private/reconciled.json --strict`. Inventory and extraction use the same bounded bytes read for each file. This does not prove that the file remained unchanged after the read, or protect against all filesystem races. Duplicate, missing or flagged documents are not extracted. Inspect all originals and pages.

Run `python3 -m contract_intelligence revalidate-pack /private/manifest.json /private/inventory.json --source-root /private/pack` to compare current files with a prior inventory. Exit 1 flags missing or changed files, changed identifiers or unavailable prior metadata. An exit 0 confirms only that the compared metadata and bytes match at the time of reading.
