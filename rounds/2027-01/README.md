# Cross-verification round 2027-01

Proposed in [#11](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/issues/11) on 2026-11-30. No committer objected within the seven days the proposal set (GOVERNANCE.md, rule 4). Rule 3 below is written as discussed in that issue on 2026-12-07.

## What

A dated round in which any spec author who wants to take part brings test vectors pinned at a commit, and other participants rerun them from the published bytes. The output is one table: for every run, who ran it, which commit, which input shape, the result, and how the run relates to the vectors' author. The lab issues no verdicts and certifies nothing (GOVERNANCE.md, "What the lab does not do").

## Dates

- Submissions: January 4-15, 2027
- Runs: January 16-29, 2027
- Table published in this folder: by February 5, 2027

## Rules

1. Open to any specification. The lab does not choose which specs take part, and the table lists them in the order they arrive.
2. Every submission pins a commit and says who produced the vectors (GOVERNANCE.md, rule 2).
3. Every run states its input shape before its result, and carries two sets of labels:
   - **Relation to the vectors' author:** `author`; `independent with the author's tooling`; or `independent implementation` (code the vectors' author did not write).
   - **AAC labels**, as defined in the Agent Authority Conformance [`CONTRIBUTING.md`](https://github.com/Agent-Authority-Conformance/aps-conformance-suite/blob/d9ede5728314b026f1aa0449fd2c84a8fcbe2aae/CONTRIBUTING.md): `Mode A` or `Mode B`, and `independent` or `author-produced`, with the authorship relationship stated for `author-produced`. Under that definition a run is `independent` only when the runner authored neither the vectors, nor the claim inputs, nor the implementation that supplies the recomputation. A runner-written adapter that only transports inputs and compares outputs does not change the label; one that constructs or interprets the result counts as part of the implementation.

   Example: a runner using their own implementation and adapter on another author's vectors records `independent implementation` and `author-produced`.
4. Divergences are recorded as found and marked disputed, not removed (GOVERNANCE.md, rule 3).
5. One round per quarter if the first one is useful.

## How to take part

**Submit vectors:** open an issue titled `Round 2027-01 submission: <spec>` with the spec and revision, the repository and pinned commit of the vectors, who produced them, the command that runs them, and where the expected results are.

**Report a run:** comment on the submission issue with the runner, the commit run, the input shape, the implementation used, both sets of labels, the result, and the SHA-256 of any output file.

## Conflict of interest

giskard09 maintains action-ref. giskard09 does not decide which specs enter or the order of the table, and any action-ref row needs runs by people other than giskard09. The other committers' declared ties are listed in GOVERNANCE.md.

## Co-hosting

The proposal asked whether another LFDT lab working in this area should be invited to co-host. That is raised with that lab separately and is not decided here.
