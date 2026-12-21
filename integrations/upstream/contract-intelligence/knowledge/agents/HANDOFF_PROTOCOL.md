# Evidence-linked agent handoffs

An agent is a role and a handoff contract, not proof that independent review occurred. A single assistant can execute roles sequentially. Dispatch separate agents only when requested and supported by the host; record the actual agent or person and evidence. Never invent an agent run, model output, verifier or approval.

## Workflow

1. **Intake:** record matter ID, role, purpose, jurisdiction, scope, document IDs, version and coverage; identify missing sources and approvals.
2. **Contract specialist:** report sourced key terms, issue IDs, risk and uncertainty, without replacing unavailable documents with guesses.
3. **Negotiation and drafting:** connect each position and proposed change to evidence, instruction, affected party, dependencies and decision owner; record alternative positions only as authorised or clearly proposed.
4. **Execution and lifecycle:** identify evidence for requirements, approvals, signature and delivery separately. The workflow never signs, sends, files, transfers funds or independently approves.
5. **Quality reviewer:** reconcile coverage, evidence, unresolved disagreements, cross-document dependencies and drafting. Mark independent only when a separate reviewer actually conducted the work and the reviewer identity and evidence are recorded.

Every handoff should include source document/version/locator, evidence status, findings, uncertainty, required action, originator and recipient. Preserve competing interpretations and unresolved decisions. Do not send privileged or confidential data to a host or agent without appropriate authorisation. Use approved private matter storage; sample records are fictional.

## Programmatic check

`python3 -m contract_intelligence check-handoff examples/formal/handoff.json` checks presence and consistency of a small record. A pass is structural only; it does not verify source accuracy, agent independence, legal correctness, professional approval or real-world execution.
