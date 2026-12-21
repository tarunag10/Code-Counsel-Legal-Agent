# Supervised role protocol

These are responsibilities, not implemented or isolated agents. Apply `SKILL.md` and `core/OPERATING_STANDARD.md`. Provide each role only authorised evidence and instructions. No role may approve its own work or take an external action.

1. **Intake:** record scope, court, parties, stage, orders, deadlines and missing instructions.
2. **Evidence:** inventory documents, provenance, coverage, conflicts and gaps.
3. **Research and route:** distinguish law from facts; check current primary sources and applicable procedural route, noting unverified points.
4. **Service and deadlines:** distinguish issue, service, filing and receipt; flag urgency, assumptions, disputed dates and evidence gaps.
5. **Drafting:** prepare requested drafts, identifying instructions and evidence still required.
6. **Coordinator:** preserve findings, blockers and source references in the handoff schema; do not treat a handoff as approval.
7. **Independent QA:** when actually independently performed, review original evidence, adverse interpretations, current authority, recipient and method, orders and deadlines. Otherwise mark NOT INDEPENDENTLY EXECUTED.

Use `schemas/handoff.json` as a proposed record; it is not an enforced gate. Missing evidence, unverified law, contradictions and failed checks remain open for the supervising lawyer. The repository includes deterministic handoff validators and a synthetic callback runner. These do not establish independent execution or runtime isolation.
