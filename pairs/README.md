# Paired test cases

Each folder pairs evidence records from two separately maintained specifications and tests one criterion: whether the combination still verifies. GOVERNANCE.md sets the rules every case follows: author is not the verifier, each case states where it came from, and disputed cases are marked, not deleted.

| Case | Sides | Criterion | Status |
|---|---|---|---|
| [0001](0001-x402-authority-axes-correlation/) | x402 PR #3220 `authority` (unmerged, pinned at `72c3704`) and AXES `axes:x402_correlation@1` | The evidence record references the authority and lets a verifier recompute the binding; it never re-asserts the authority as its own | Proposed; rerun independently by giskard09 and kenneives (10/10) |
| [0002](0002-aps-delegation-amep-evidence/) | APS `AuthorityDelegationV1` chain (draft-pidlisnyi-aps-04, AAC corpus at `d9ede57`) and AMEP evidence carrying it (suite v0.3.21) | The AMEP evidence references each APS delegation by a delegation_id that recomputes, in chain order, and never re-asserts authority beyond it | Proposed (#12); rerun independently by kenneives (11/11), one more rerun pending |
