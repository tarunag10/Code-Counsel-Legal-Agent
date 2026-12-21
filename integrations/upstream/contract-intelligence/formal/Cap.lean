/- A narrow research model, not a contract or legal conclusion.
   Assumption: claim and cap are non-negative amounts in the same minor unit;
   the cap is applicable and no exception, aggregation or other rule applies. -/
def cappedClaim (claim cap : Nat) : Nat := min claim cap

-- This theorem checks a mathematical property of the definition above only.
theorem cappedClaim_le_cap (claim cap : Nat) : cappedClaim claim cap ≤ cap := by
  exact Nat.min_le_right claim cap

theorem cappedClaim_le_claim (claim cap : Nat) : cappedClaim claim cap ≤ claim := by
  exact Nat.min_le_left claim cap

theorem cappedClaim_eq_claim_of_le (claim cap : Nat) (h : claim ≤ cap) : cappedClaim claim cap = claim := by
  exact Nat.min_eq_left h

theorem cappedClaim_idempotent (claim cap : Nat) : cappedClaim (cappedClaim claim cap) cap = cappedClaim claim cap := by
  exact Nat.min_eq_left (cappedClaim_le_cap claim cap)

theorem cappedClaim_mono_claim (a b cap : Nat) (h : a ≤ b) : cappedClaim a cap ≤ cappedClaim b cap := by
  exact Nat.le_min.mpr ⟨Nat.le_trans (Nat.min_le_left a cap) h, Nat.min_le_right a cap⟩

#eval cappedClaim 0 10
#eval cappedClaim 10 10
#eval cappedClaim 12345678901234567890 100
#print axioms cappedClaim_le_cap
#print axioms cappedClaim_le_claim
#print axioms cappedClaim_eq_claim_of_le
#print axioms cappedClaim_idempotent
#print axioms cappedClaim_mono_claim
