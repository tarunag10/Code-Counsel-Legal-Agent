# Constraints and transaction states

## State model

The prototype represents `draft → agreed_subject_to_approval → approved_final → authorised_for_signature → signed → human_execution_reviewed → effective`. This is a generic sequence for experimentation, not a claim that all transactions follow it. Each step requires a recorded decision owner and an evidence reference. The checker validates only that the proposed step is adjacent and fields are populated. It cannot authenticate an approval, determine conditions, establish a signature or decide that a contract is effective. Real transactions may require simultaneous approvals, multiple signers, conditions, withdrawals or reversals; do not use this illustrative model to control live execution.

Run `python3 -m contract_intelligence check-transition examples/formal/transition.json`. The program does not store or change a matter's state and takes no external action.

## Constraint research

Before using a solver, specify: a concrete legal or commercial question; scoped document/version and locator for each constraint; source interpretation and assumptions; proposed variables; applicable time and jurisdiction; and known exceptions. Record the model independently of the contract. For each solver result distinguish model inconsistency, missing fact, translation error and genuine legal issue. An unsatisfiable model does not prove a contract is invalid, and a satisfiable model does not prove a contract is enforceable or complete.

Illustrative fictional case: a model assumes a notice must be given at least 30 days before an event and separately assumes no earlier notice than 10 days before the same event. Under those assumptions the intervals cannot overlap. A lawyer must check whether those assumptions reflect the actual clauses, date conventions, exceptions and governing law; no live deadline should be computed from the simplified example.

## Interval prototype

Run `python3 -m contract_intelligence check-intervals examples/formal/intervals.json`. It intersects integer intervals supplied by a user and reports whether the modelled bounds overlap. It does not parse clauses, compute dates or decide legal conflicts. Record source and assumptions for each interval; exceptions and date conventions must be checked independently.
