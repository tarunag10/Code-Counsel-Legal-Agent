# Formal verification pilot

LEAN in `core/` is an operating mnemonic. Lean 4 is a separate theorem prover. This pilot models a very narrow arithmetic proposition: if an expressly applicable cap is modelled as `min(claim, cap)`, the result is not greater than that cap. It does not establish that a real cap applies, that the model captures all exceptions, or that a contract is enforceable.

## Evidence chain

Record contract document ID and version, clause locator, relevant wording, currency, claim amount and cap in integer minor units, interpretation, express applicability, exclusions/aggregation assumptions, date, legal reviewer and source-verification state. An unauthorised or missing interpretation remains unresolved. A deterministic calculation is an illustration only, not an opinion on recoverability. No leap from a model proof to legal validity is permitted.

`python3 -m contract_intelligence cap examples/formal/cap.json` evaluates a fictional example. The command rejects missing inputs, negative numbers, booleans and an unconfirmed applicability decision. The actual underlying legal facts, source accuracy and review are not mechanically verified.

`lean formal/Cap.lean` is the separate proof-checking step using Lean 4. Lean is not bundled or installed automatically; record the actual version and result when run. The pilot passed Lean 4.36.0 on macOS arm64 using the pinned toolchain. If Lean is not available, state **LEAN PROOF NOT RUN**. The pilot does not encode carve-outs, aggregate or rolling caps, tax, interest, insurance, multiple parties, currency conversion, choice of law or legal exceptions. Use a new reviewed model for those questions.

A future constraint solver may check mutually inconsistent modelled conditions. Introduce it only for a clear use case and report the distinction between unsatisfiable assumptions, translation error and legal inconsistency. Any automated agent workflow may create candidate models but a qualified human must review the source-to-model mapping.

The cap model also proves bounds by claim and cap, identity when the claim is below the cap, idempotence and monotonicity in the claim. On Lean 4.36.0 the proofs compiled with `propext` reported for four theorems and no `sorryAx`. Lean evaluations for `(0,10)`, `(10,10)` and `(12345678901234567890,100)` returned 0, 10 and 100, matching the Python model on the same inputs. This small differential check does not prove the implementations equivalent.
