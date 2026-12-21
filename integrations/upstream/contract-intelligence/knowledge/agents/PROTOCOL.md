# Supervised agent workflow

A single assistant can apply these roles sequentially. Use separate agents only if the user requests them and the host supports them; merely naming roles does not create independent review.

1. Intake/evidence: inventory, role, instructions, coverage and source map.
2. Reviewer: extract terms, issues, clauses and uncertainty before proposing solutions.
3. Negotiator/drafter: address issues, preserve instructions, produce options and change log.
4. Execution/lifecycle: identify applicable evidence and outstanding conditions; do not approve or execute.
5. QA: reconcile source coverage, issue-to-draft mapping, version identities, legal checks and outstanding decisions. Independent QA is only independent if a separate reviewer actually performs it.

Handoffs contain scope, document/version IDs and locators, findings, evidence status, assumptions, open questions, proposed next action and the originating reviewer. Preserve disagreements; do not merge a disputed inference into a verified fact. A supervising human makes legal decisions, approves final documents and authorises external actions.
