# Supervised conveyancing agent team

## Scope and deployment

Ten distinct role definitions (eight domain specialists, one coordinating model role and one independent QA role) sit above the existing practice skills, source catalogue, deterministic calculators and matter controls. They do not replace the 15-stage transaction workflow or canonical SKILL.md. They are supervised legal research/drafting assistants, not qualified lawyers or autonomous certifiers. The roles are available as portable prompts, Codex project subagents and Claude Code project subagents; other hosts require an adapter or explicit manual orchestration. The GitHub source is not proof that any separately installed plugin contains or can execute the team.

Use the strongest approved reasoning model available in the actual host, especially for research, title, lending, coordination and independent QA. Model IDs are intentionally not hardcoded: availability, data policies, cost, reasoning effort and performance change. Benchmark candidates on the same frozen eval set before selecting; avoid lower-cost models for high-risk tasks until they pass the same safety gates. In a UK firm verify data processing/retention, access, residency, privilege, supplier approval and client/firm requirements first. No client data goes to this public repository, external search queries or an unapproved model.

## Roles and execution order

| Role | Primary deliverable |
| --- | --- |
| document-ingestion | Evidence inventory, page/section coverage and missing/conflicting material |
| title-investigation | Title-by-title and unit-by-unit risk analysis |
| legal-research | Current primary authority, pinpoint, jurisdiction, competing interpretations |
| enquiry-drafting | Evidence-linked draft enquiries and internal escalation |
| lender-compliance | Case-specific security, lender decisions and funding conditions |
| forms-registration | Official form, title, execution and registration preparation |
| tax-accounting | Classification, supported calculations and reconciliations |
| completion-control | Deadline, execution, searches, funds and approval blockers |
| orchestrator | Consolidated draft and proposed action ownership |
| independent-qa | Separate challenge of draft and original evidence |

The deterministic plan selects roles from an explicit scope (full, completion, ingestion, title, research, enquiries, lending, registration, tax). Full and completion require the whole team; every route ends with coordinator and independent QA. Ingestion precedes dependent work. A failed or missing handoff, R4, unresolved finding, conflicting fact with the same key, or a failed/unverified/not-applicable checklist item makes the output provisional/blocked. No consensus or subsequent reviewer overrides these mechanical gates. A fresh run/review is needed after evidence is corrected. The final output is a bundle of findings and QA, never an authorisation. The engine is sequential by design; separate model calls can be provided by the trusted adapter. Do not create unbounded nested agents or parallel writes. An explicit scope is not a legal conclusion about applicability; use full scope if unsure or a task crosses scopes.

## Run locally

Install from the repository root using the existing Python package instructions.

```sh
python -m conveyancing_skill.agent_team validate
python -m conveyancing_skill.agent_team list
python -m conveyancing_skill.agent_team plan full
python -m conveyancing_skill.agent_team eval-list
```

The Python API runs the plan using a caller-supplied trusted model runner:

```python
from conveyancing_skill.agent_team import run_team
from conveyancing_skill.agent_evals import case_request

# approved_runner(role_id, instructions, payload) must execute an isolated
# model call and return the specified structured JSON object.
request = case_request("02-two-security-titles")
bundle = run_team(request, approved_runner)
```

No SDK, API keys, automatic network transport or live provider are bundled. A live run needs both `approved_private_runtime=True` and `private_scopes` approved independently by the trusted host, never by evidence text. Supply one entry for each planned role with exactly:

```python
{"task": "Minimal host-approved role question",
 "document_ids": ["D01"],
 "prior_handoff_ids": []}
```

The host must remove unnecessary details from each role question. Include a prior role only where its entire document scope may be shared; omit handoffs by default. The legal researcher receives no live matter documents or handoffs. Give that role an independently anonymised public-law question or report research unverified. The Python API rejects an incomplete scope plan, snapshots inputs, and checks the instruction-plus-payload budget before invoking the runner. Set `context_budget_chars` no higher than the provider limit as conservatively translated into characters; the host must also enforce model-specific token, time and output limits. A failed trace records a safe code (input budget, adapter error, invalid handoff or output budget), never exception text. The complete result still contains scoped private material and is not public.

The opt-in is a caller assertion, not access control; marking evidence as synthetic does not make confidential data safe. For any live use the approved runner must enforce isolated read access, restricted network and tool permissions and private inputs/outputs. It must not pass evaluation answers to the models. The engine never executes model-suggested commands, sends messages, writes matter files or calls lender/bank/HMLR systems.

Native role files under `.codex/agents` and `.claude/agents` are for fictional testing unless the approved host independently enforces data isolation. Claude Code exposes only Read, not search, discovery or public web tools; Read still needs host restrictions. Codex inherits the parent session’s tools and permissions: a role file cannot set a different sandbox. Start in an isolated environment limited to the allowed references and explicit scoped input, with no unrelated matter mounts, network, write or connector access. Do not use the native agents with live files when these controls cannot be verified. Have the trusted parent obtain current public authority separately with no identifiers, or mark it unverified. Use the plan and separate contexts; if subagents or tools are missing, mark the manual fallback NOT INDEPENDENTLY EXECUTED. See official [Codex subagent permissions](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [Claude Code subagent tool configuration](https://code.claude.com/docs/en/sub-agents).

## Handoff contract and assurance

The registry in knowledge/agents/registry.json links to individual role instructions, common protocol and references. The engine validates IDs, required fields, complete role checks, source IDs, availability, jurisdiction/date format, risk values and consistency of exact shared fact keys. It validates structural metadata, not the truth of quotations, source authenticity, current law, actual tool activity or legal sufficiency. Available factual evidence must use a verbatim `quote:` locator matching supplied text, not a free-form page label. The special `document` locator records presence or a gap only. This is a breaking change for adapters returning old locators. The match is not proof that the words support the claim, that an original is authentic, or that the original page is correct. JSON schemas cover structural rules; the Python validator applies cross-field, data, size, evidence and UTC date checks. For current verified authority use the actual point-of-use date and correct jurisdiction; unverified historical sources must not be described as verified. Contradiction detection is conservative literal normalisation, not semantic entailment; retain contrary evidence and let the lawyer decide. Use multiple risk labels where applicable.

Independent QA should first examine original material without seeing the proposed outcome when the host permits a two-pass review, then compare the candidate and previous findings. The runner invokes a separate role call with host-approved excerpts and any explicitly allowed prior handoffs, but does not enforce a blinded first pass or prove model independence. An automated QA result never replaces human review. Existing pack-assurance, AML, client-account, lender, legal source and execution controls remain mandatory. See docs/AGENT_EVALS.md for measuring performance and adoption gates.
