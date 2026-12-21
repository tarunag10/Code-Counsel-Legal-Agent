# Capability and validation matrix

Statuses describe what exists, not a legal or production assurance. Consult the linked documentation for scope and verification dates.

| Capability | Status | Evidence and limitation |
|---|---|---|
| Contract review and drafting skills | Instruction-based prototype | Playbooks and illustrative drafts exist; real model performance and legal approval are unverified. |
| PDF pack inventory | Bounded prototype | Checks caller-listed PDF files, hashes and page counts; cannot establish completeness or review. |
| PDF text extraction | Implemented, bounded | Local pypdf text-layer extraction, page references and source hash; inspect all pages. |
| Local OCR | Prototype | Explicit selected-page Tesseract/Poppler route; one synthetic image-page test, no general accuracy claim. |
| DOCX tracked changes | Bounded prototype | Matching paragraph/table structure and unchanged headers/footers only; no general Word compatibility or accept/reject application test. |
| ODT comparison | Manual route | LibreOffice guidance provided; no integrated backend or verified local comparison. |
| Extracted evidence match | Structural prototype | Checks a supplied quote against supplied extraction text and metadata; does not re-open or authenticate the PDF. |
| Source-to-decision check | Structural prototype | Checks supplied IDs and evidence-reference fields; does not authenticate files, review or decisions. |
| Agent workflow | Role definitions and planner | Host discovery and real delegation unverified; no independent review is implied. |
| Formal verification | Narrow pilot | Lean verifies a mathematical cap model; real contract applicability is unverified. |
| Evals | Research fixtures | 15 fictional cases and human scoring structure; no live model benchmark or independent lawyer grading. |
| Signing or filing | Not implemented | A person with authority carries out any external action. |

## Architecture

```mermaid
flowchart LR
  A[Original documents in approved private storage] --> B[Inventory and PDF text or explicit local OCR]
  B --> C[Human source and coverage review]
  C --> D[Contract analysis and issue records]
  D --> E[Drafting and negotiation]
  E --> F[Bounded comparison or manual Word review]
  F --> G[Human decisions and execution checks]
  G --> H[Post-signature obligation tracking]
  I[Tests and fictional evaluations] -. assess .-> B
  I -. assess .-> D
  I -. assess .-> F
```

The chart describes the intended supervised workflow. It does not imply automatic data transfer, agent dispatch, legal approval or completed integration between every stage.
