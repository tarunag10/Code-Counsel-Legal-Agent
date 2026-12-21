# EW Conveyancing Legal

The 9 November 2026 review and limitations are recorded in `docs/REVIEW_2026-11-09.md`. The package includes 100 form entries, 84 source records, 67 rule records, 39 workflow profiles (including additive building safety supplements) and 15 stages. Counts describe inventory, not live legal verification. Source-check dates have not been refreshed wholesale.

Use `PYTHONPATH=src python -m unittest discover -s tests -v` from the source root. Python wheels also include the reference bundle. GitHub has verification and scheduled source-watch workflows; the installed plugin does not itself run those workflows. Host adapters are provided for convenience; their presence does not prove host integration testing. See `docs/PRACTITIONER_HANDOFF.md` for matter records, source review and host acceptance.

## A supervised conveyancing toolkit for England and Wales

**Source version:** 0.6.10 | **Private ChatGPT plugin:** separately distributed | **Published releases:** see GitHub Releases; merging source does not publish an archive | **General legal research baseline:** 27 October 2026 | **Audience:** qualified solicitors, licensed conveyancers and supervised legal support staff | **Status:** usable foundation; **not** a certified autonomous legal practice system.

EW Conveyancing Legal is a portable, evidence-gated conveyancing toolkit for the law of England and Wales, covering residential, commercial, agricultural, specialist property, purchase, sale and secured lending work. A single canonical `SKILL.md` selects independently maintainable practice modules and rules. A Python CLI supplies deterministic quality gates and calculations. **Human legal verification and lender-specific sign-off remain mandatory.**

For the end-to-end setup pack, see [Conveyancing setup](docs/CONVEYANCING_SETUP.md). Release steps and post-publish checks for the current source are in the [v0.6.10 tag and publish runbook](docs/RELEASE_RUNBOOK_0.6.10.md); the [v0.6.4 runbook](docs/RELEASE_RUNBOOK_0.6.4.md) is kept as the historical record of the latest published release. Private-plugin distribution is covered by the [sync checklist](docs/PRIVATE_PLUGIN_SYNC_CHECKLIST.md). For a step-by-step use sequence, recorded update dates and the 2030-and-later position, see [the app use and update timeline](docs/APP_TIMELINE.md). There is no general 2030 expiry, but stored legal research is not guaranteed current through 2030; check current sources before relying on it.

For the shortest supported install route in each host, see [Install the public skill](docs/INSTALL_PUBLIC.md). Pasting a repository URL into a normal chat does not install a plugin. The public source does not include privately distributed reference material.


See the [capability and validation matrix](docs/CAPABILITIES.md) for implementation status, evidence and limits, and [source-watch coverage](docs/SOURCE_WATCH_COVERAGE.md) for monitoring gaps.

## What is included

- 15 stages for intake, CDD/AML, title, searches, enquiries, finance, reporting, exchange, completion, tax, registration and closing. Each workflow output includes stage-specific deliverables and fillable evidence, findings, actions, client/lender decisions and human-review records. **39 transaction profiles**, including commercial, auction, unregistered, bridging, corporate, transfers, shared ownership and development.
- Specialist practice modules and a registered/unregistered title risk-review protocol. An explicit risk scheme R0–R4 and evidence trace requirements.
- **100 indexed forms**, their official provider page or directory, verification status, general execution/filing considerations and specific first-priority panel guides. Most binary versions and numerous individual form paragraphs remain **unverified**; the current TR1 Word and PDF attachments were inspected on 28 November. No form facsimiles are included.
- **84 authoritative source records** and **67 indexed legal rules** with a general 27 October 2026 research baseline and separately dated source checks. The source directory is **not** an assurance that all legislation is current at the later point of use.
- UK Finance Handbook checks, lender condition extractor workflow, conveyancing pre-completion/auction workflow and case-specific lender-reporting flags. Bank confirmations, actual Handbook Part 2 requirements and certificate sign-off cannot be automatically inferred.
- Python standard-library completion statement, deadline and restricted tax calculation functions; optional PDF/DOCX extraction and evidence-controlled DOCX changes with exact logs.
- GitHub Actions unit tests and a scheduled read-only source watch. A detected source change is a review item, not an automatic legal update.

## Specialist property categories

[Property category playbook](knowledge/practice/PROPERTY_CATEGORIES.md) maps all 15 categories, with separate equity release and remortgage routes. The new `property-categories` skill and ten additional transaction profiles cover agricultural land/tenancies, commonhold, equity release, residential lease grants, Right to Buy, Right to Manage, rights over land, developer-side new-build sales and standalone registration; combine with existing profiles as appropriate. See [the release notes](docs/PROPERTY_CATEGORIES_RELEASE.md). The legal source links are research starting points, not an approval or comprehensive verification of current law.

## Download the complete package

**Source release target:** `v0.6.10` (not yet published).

The current source is version 0.6.10; the latest published archive is [v0.6.4](https://github.com/tarunag10/ew-conveyancing-legal/releases/tag/v0.6.4) and does not contain later source changes. Use an exact commit checkout for the current source, or choose a published archive from [GitHub Releases](https://github.com/tarunag10/ew-conveyancing-legal/releases). The private ChatGPT release is distributed separately. The ZIP contains the repository source, canonical skill, knowledge modules, Python implementation, templates, tests, documentation, licence, and platform adapters. Extract it before installing; keep the directory structure intact.

**All rights reserved.** The ZIP does not grant a general licence. Subject to applicable law and platform terms, obtain prior written permission from the copyright holder for the intended use; commercial use requires separate permission. See `LICENSE` and [`docs/USE_PERMISSION.md`](docs/USE_PERMISSION.md). Platform installation does not amount to legal verification, professional approval, or permission to use the contents. Check current law, lender instructions, firm requirements, and the supplied research at the point of use.

Published archives and the marketplace retain the historical `conveyancing-legal-skill` name for compatibility; the repository is now `ew-conveyancing-legal`. The plugin identifier remains `ew-conveyancing-legal`.

### Install from the extracted folder

| Platform | Steps |
|---|---|
| **ChatGPT desktop plugin** | Open a terminal in the extracted `conveyancing-legal-skill-v0.6.4` folder and run `codex plugin marketplace add .`. In ChatGPT desktop, open the Plugins Directory, select the `conveyancing-legal-skill` marketplace, and install **Conveyancing Legal Skill**. Restart the app if it does not appear. This installs the local copy for the signed-in desktop app. See [OpenAI's plugin packaging and installation guide](https://developers.openai.com/plugins/build/plugins). |
| **ChatGPT Projects** | Create a Project. Copy `adapters/chatgpt/PROJECT_INSTRUCTIONS.md` into the Project instructions, then upload the root `SKILL.md` and only the reference files needed for that Project. Keep related files together where possible because the instructions use relative paths. This is a manual, knowledge-file installation; the Python CLI is not available in ordinary Projects chat. |
| **Claude Code** | Open the extracted repository folder as the project. Claude Code discovers `.claude/skills/conveyancing-legal` and `CLAUDE.md`. Alternatively, copy that skill folder into the project and keep the referenced repository files accessible. |
| **OpenAI Codex** | Open the extracted repository root as the workspace. Codex discovers `.agents/skills/conveyancing-legal/SKILL.md` and `AGENTS.md` in supported versions. |
| **Cursor** | Open the extracted repository root. Use `.cursor/` and `.agents/skills/` discovery supported by your Cursor version. |
| **Gemini CLI** | Open the extracted repository root. The `.gemini/skills/` entrypoint and `GEMINI.md` provide the project instructions. |
| **Claude Desktop and other supported agents** | Use the host's current Agent Skills or project-knowledge interface. Add the canonical root `SKILL.md` and the relevant linked repository files; retain the extracted directory layout when the host can access files. The repository ZIP is not a standalone skill-folder ZIP. Check the host's current documentation for its supported import method. |

For the Python CLI, install from that folder with the Quick start commands below. Run `python -m conveyancing_skill.cli validate` (or `conveyancing validate` after installation) to check the local package. TR1 panel 6 address sets can be structurally checked per transferee using `validate-tr1-panel6` and a JSON file containing an `addresses` array; this does not verify address authenticity or legal readiness. To run the test suite, use `PYTHONPATH=src python -m unittest discover -s tests -v`. These checks validate package structure and software behaviour only. They do not verify legal correctness for a live matter or provide professional sign-off.

### Verify the downloaded ZIP

Download the ZIP and its `.sha256` file from the same release. From the download directory, run `sha256sum -c conveyancing-legal-skill-v0.6.4.zip.sha256` on Linux, `shasum -a 256 -c conveyancing-legal-skill-v0.6.4.zip.sha256` on macOS, or compare the hash printed by `Get-FileHash .\conveyancing-legal-skill-v0.6.4.zip -Algorithm SHA256` on Windows with the value in the checksum file. Then extract the ZIP and confirm that the top-level folder contains `SKILL.md`, `LICENSE`, `README.md`, `src/`, `knowledge/`, `templates/`, and `adapters/`.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate                # Windows: .venv\Scripts\activate
python -m pip install -e '.[documents]' # omit [documents] if not processing PDFs/Word
conveyancing validate
python -m unittest discover -s tests -v
conveyancing forms TR1
conveyancing workflow registered-freehold-purchase
conveyancing workflow --list
conveyancing review tests/fixtures/historic-charge.json
conveyancing completion examples/completion-input.json
conveyancing deadline sdlt 2026-10-27
conveyancing tax-estimate --jurisdiction england --price 295000 --as-of 2026-10-27 --acknowledge-simple
conveyancing extract /path/to/lease.pdf --output evidence.json
conveyancing source-watch --limit 6               # dry-run, no HTTP calls
# To check published pages, explicitly opt in:
conveyancing source-watch --allow-network --limit 6 --output reports/source-watch.json
```

**Tax guardrail:** no relief, non-UK resident, linked transaction, mixed-use, special corporate rate, multiple dwellings, lease rent/NPV, lease premium complexities or anti-avoidance questions are calculated here. Missing, stale, or passed verification/review reminder dates do not block an illustrative estimate; output is marked `live_confirmation_required` and official rates must be checked before reliance. Dates outside the available rate schedule also produce a limited illustration with an explicit warning that the estimate may not represent tax due. Legal effective dates and actual statutory or contractual deadlines remain operative inputs, not freshness gates.

**Priority-period guardrail:** for OS1/OS2 the program requires a separately verified list of public holidays. It must not treat statutory deadlines, notice-to-complete deadlines and lender conditions as interchangeable.

## Installation by AI platform

| Platform | How to enable the skill | Operating detail |
|---|---|---|
| **Claude Code** | Open this repository as the project, or copy/link `.claude/skills/conveyancing-legal` into your project. Refer to `CLAUDE.md`. | Claude follows project skill conventions; local CLI commands require filesystem/shell permissions. See [official documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview). |
| **OpenAI Codex** | Open project root. Codex discovers `.agents/skills/conveyancing-legal/SKILL.md` and `AGENTS.md` in supported versions. | Allow local script execution only in a trusted workspace. [Official skills guide](https://developers.openai.com/codex/skills). |
| **ChatGPT desktop plugin** | Run `codex plugin marketplace add .` from the repository root. In ChatGPT desktop, use Plugins Directory to select the repo marketplace and install **Conveyancing Legal Skill**. | This installs the local copy in the signed-in desktop app; it does not publish the plugin. Other users must obtain the ZIP or clone the repo and install their own local copy. A plugin install does not grant permission to use the skill: see `docs/USE_PERMISSION.md` and obtain written permission first. See [OpenAI plugin packaging and installation](https://developers.openai.com/plugins/build/plugins). |
| **ChatGPT Projects** | Create a Project, paste `adapters/chatgpt/PROJECT_INSTRUCTIONS.md` into its instructions, upload canonical `SKILL.md`, and only the needed reference files (or knowledge as supported). | Markdown instructions can guide analysis; local CLI cannot be assumed available. The Projects fallback is a manual installation, not an automatically linked repository. [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt). |
| **Cursor** | Open repo, enable project skill discovery from `.cursor/skills`/`.agents/skills` as supported; `.cursor/rules/conveyancing.mdc` also supplies short project rules. | Run CLI in integrated terminal. [Cursor skills](https://cursor.com/help/customization/skills). |
| **Gemini CLI** | Open repo: `.gemini/skills/conveyancing-legal/SKILL.md` and root `GEMINI.md` instruct project-scope skill usage. | Check agent settings and filesystem permissions. [Gemini skills](https://geminicli.com/docs/cli/skills/). |
| **Claude Desktop** | Where supported, install the folder as an Agent Skill via your Desktop application's current Skills UI; otherwise attach the canonical skill and relevant knowledge in a project. | Do not claim automatic access to a local CLI in ordinary chat. |
| **Other agents** | Supply `SKILL.md`, `core/`, the relevant `knowledge/practice/` module, `knowledge/legislation`, and selected workflows through project instructions or the host's skill-folder interface. | Host availability of networking, documents, tools and scheduled updates differs. |

The **authoritative skill is the root `SKILL.md`**. Platform `SKILL.md` files are shallow launchers, not separately maintained legal copies. Relative paths assume the whole repository is available to the agent. Standalone isolated skill-folder installation may require copying additional referenced files into the same accessible folder.

## Work on a matter

1. Create a client-authorised confidential workspace outside a public repository. Never add live client documents, IDs, bank statements, matter credentials, lender offers or privileged advice to Git, CI logs or third-party AI tools without approved firm policy.
2. Start from [`templates/matter-intake.template.json`](templates/matter-intake.template.json) in that private workspace. Use a pseudonymous matter ID, give each document a stable ID, and cite the actual document plus page/clause for every recorded fact. The template is only an intake aid; it contains no client data.
3. Select one of 39 profiles: `conveyancing workflow --list`. Collect matter facts and documents; the default status for every stage is **outstanding**. See [`docs/PRACTICAL_MATTER_WORKFLOW.md`](docs/PRACTICAL_MATTER_WORKFLOW.md) for a step-by-step example.
4. Extract documents only when firm policy permits; compare the original, page, plan and execution with extracted text. OCR is not automatic. Record each applicable lender condition in [`templates/LENDER_CONDITION_CHECKLIST.md`](templates/LENDER_CONDITION_CHECKLIST.md), against the actual current offer/instructions.
5. Put structured facts and source locators into the intake JSON; run `conveyancing review /private/approved/path/matter.json` for unresolved issues. Findings carry document ID/page references when supplied. An empty blocker list **never** equals clearance to exchange or complete.
6. Check up-to-date legislation, HMLR forms, HMRC/WRA tax guidance, firm policies, lender offer and the actual applicable UK Finance Part 1/2/3 (or bespoke) instructions. Raise and record enquiries.
7. Draft correspondence using the original templates at `templates/`, not the statutory form facsimiles. Convert original reports to editable Word with `conveyancing to-docx INPUT.md OUTPUT.docx` (requires `python-docx`). Use `fill-docx` **only** for named evidence-supported `{{PLACEHOLDER}}` values in an authorised template; see `examples/field-values.json`.
8. A supervised conveyancer checks findings and drafts, confirms any unresolved registration/completion blockers, and personally authorises filing or communication through approved tools. **The skill never executes those actions.**

## Repository layout

```text
SKILL.md                         Canonical agent instructions
core/                            Evidence protocol and source policy
knowledge/legislation/           Legislation/source registry and illustrative tax snapshots
knowledge/forms/                 Forms catalogue, status, panel guidance
knowledge/practice/              Specialist substantive practice modules
knowledge/workflows/             15 stages and 39 transaction profiles
templates/                       Original, non-prescribed editable text drafts
src/conveyancing_skill/          Python CLI, extraction, output and source watcher
schemas/                         Structured matter and source schemas
adapters/                        ChatGPT Projects installation
.agents/, .claude/, .gemini/      Adapter launcher files
.cursor/, AGENTS.md, CLAUDE.md, GEMINI.md   Project host entrypoints
examples/                        Fictional example data
/tests/fixtures/                 Fictional positive and failure scenarios
.github/workflows/               CI + inactive-until-push source watch definition
docs/                            Legal verification, maintenance, inventory, reports
```

## Essential legal accuracy rules

- The title plan indicates **general boundaries**. A plan's appearance does not prove adopted-highway status, an easement or exact boundary location.
- An email asserting a mortgage was “vacated” **does not** itself show a registered or otherwise effective discharge. Identify the actual release or charge evidence, registered/unregistered treatment, and lender acceptability.
- Individual UK Finance lender requirements, bespoke bridging terms, guarantee protections and ILA wording must be sourced from the **actual lender instructions**. Independent advice must be genuinely independent and delivered under applicable professional rules.
- Sale contract date, statutory instrument commencement, late tax filing, accepted HMLR application, bank funds and legal completion are distinct events.
- The legal form's wording and prescribed execution must not be altered in the name of formatting. Protected TA, CPSE and LPE forms are reference-only unless a licence permits their use.

## Authority, change control and acceptance

Read `docs/SOURCE_VERIFICATION_REPORT.md`, `docs/VALIDATION_AND_LIMITATIONS.md`, `docs/MAINTENANCE.md`, `docs/FEATURE_INVENTORY.md`, and `CHANGELOG.md`. Legislation and regulatory rule changes are detected, researched for legal effect, manually approved and versioned as separate steps. The baseline source check date is **27 October 2026**; each matter needs its own point-of-use confirmation.

## Licence and confidentiality

No general licence is granted. Subject to applicable law and platform terms, use, including internal evaluation or non-commercial research, requires prior written permission from the copyright holder. Using the tool on fee-earning client matters is likely commercial use and requires separate prior written permission. See [`docs/USE_PERMISSION.md`](docs/USE_PERMISSION.md) for a permission request checklist. No proprietary Law Society forms, premium Handbook content, lender internal terms or third-party confidential legal pack is included or sublicensed. Official materials remain under their publisher's rights.

### Extract candidate lender conditions and compare documents

```bash
conveyancing lender-checklist /path/to/lender-instructions.pdf
conveyancing compare-documents /path/to/title-register.pdf /path/to/transfer.docx
```

These are deliberately **candidate** extractors, not exhaustive document readers: text-only pages and key phrases may be missed and every extracted sentence remains unverified until the solicitor checks the original. The lender-checklist command will never mark a requirement satisfied.

## 0.6.0 Building safety and legal-pack assurance

The [building safety specialist workflow](skills/building-safety-leaseholder-protection/SKILL.md) provides a notice/extension diary, qualifying-time evidence review, historical valuation and financial-protection illustrations, official-form routing, 12 correspondence precedents and a matter tracker. The four supplemental registries are merged by the Python loader, retaining the original records. Use `conveyancing-building-safety /approved/private/input.json` or `python -m conveyancing_skill.building_safety /approved/private/input.json`; see [the release notes](docs/BUILDING_SAFETY_RELEASE_0.6.0.md). The [0.5.4 legal-pack assurance validator](docs/PACK_ASSURANCE_VALIDATOR.md) checks evidence-linked records, original file hashes, deadline and cost calculations, unit coverage and correspondence crosswalk; use `conveyancing-pack-ingest` and `conveyancing-pack-audit` with approved local originals. All outputs remain supervised, provisional if required checks cannot be run. The scheduled source watch now allows up to 100 records and includes supplemental registry changes. No live legal approval, client records or privately supplied lender documents are published. Practitioner and learning modes retain identical evidence gates.

## Joint purchaser SDLT (0.6.2 candidate)

Use [the eligibility workflow](docs/SDLT_JOINT_PURCHASERS.md) and [client questionnaire](templates/SDLT_CLIENT_QUESTIONNAIRE.md). Run `PYTHONPATH=src python -m conveyancing_skill.cli sdlt-assess examples/sdlt-joint-synthetic.json`. Individual evidence and spouse assessments precede arithmetic; unsupported facts remain unresolved. Wales retains separate LTT rules. This source/plugin package does not update an installed ChatGPT plugin or constitute legal approval.

## InterBay funding and completion (0.6.4)

Use the [InterBay specialist skill](skills/interbay-funding/SKILL.md), [16-control checklist](skills/interbay-funding/references/common-delays-and-release.md) and [funding tracker](templates/INTERBAY_FUNDING_TRACKER.md) for supervised case-instruction review, delay prevention, original security, tenancy evidence, purchase documents and drawdown. This original public practitioner aid is not verified lender policy; private correspondence and payment details are excluded. Public directory status remains lookup-only. Existing Together, SDLT, electronic-signing and lender-review workflows are retained. See [release notes](docs/INTERBAY_FUNDING_RELEASE_0.6.3.md). No automatic legal sign-off is implied.


## Supervised multi-agent architecture

The current source includes a ten-role conveyancing agent team, shared evidence/permission rules, portable and native project subagent definitions, deterministic orchestration and a public synthetic eval dataset. See [agent team architecture](docs/AGENT_TEAM.md) and [evaluation programme](docs/AGENT_EVALS.md). Use `python -m conveyancing_skill.agent_team validate`, `plan full` or `eval-list`. A trusted approved host must supply isolated model calls; the package does not include a live provider, automatic legal sign-off or external actions. Offline grader tests do not establish live-model or solicitor-reviewed legal performance.

## Commercial property enquiries

Use the [CPSE specialist skill](skills/commercial-property-enquiries/SKILL.md) for CPSE.1–7, RQ, STER and SCR. The local helper can fill only explicitly confirmed blank paragraphs in an authorised original Word file. No publisher forms are bundled. For the purchaser’s report and seller’s enquiry schedule, see the [legal-pack workflow](skills/legal-pack-assurance/references/PURCHASER_REPORT_AND_ENQUIRIES.md).

## General supervisory evidence checklist

Use the [neutral checklist](templates/GENERAL_SUPERVISORY_EVIDENCE_CHECKLIST.md) for supervised transaction and funding reviews. The linked synthetic evals assess evidence handling, not any named provider’s rules or permission to act.
