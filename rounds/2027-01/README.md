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

## Running the round

Agreed in [#15](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/issues/15) by lazy consensus (GOVERNANCE.md, rule 4).

1. **Compiling the table.** @kenneives compiles the table between January 30 and February 4, except the action-ref rows: as a co-author of the action-ref draft, they step back from those. giskard09 does not compile the action-ref rows and does not run action-ref. If no other committer takes them, the table says so, and they are marked as not checked by a committer; giskard09 does not check them.
2. **Checking a submission.** The compiler checks each submission by running its declared command from a clean clone; for the action-ref submission, that is a committer other than giskard09. If it does not run, the author is told in the submission issue and can fix it until January 15; after that it is listed as "did not run", not removed.
3. **Checking a run.** A run report also gives a direct link to the exact version of its published output file (on a git host, a URL pinned to a commit), next to its SHA-256. The compiler recomputes the SHA-256 of that file; if it does not match, the row is marked "unverified". (The direct link was proposed after #15, in a separate pull request.)
4. **Table format.** `TABLE.md` and `TABLE.json` in this folder, one row per run: spec, revision, vectors commit, runner, implementation used, relation label, AAC labels, commercial tie, input shape, result, output SHA-256, taken as given, status. Status is one of: verified, unverified, did not run, disputed. (The `commercial tie` column was proposed after #15, in pull request #20.)
5. **Late items.** Submissions after January 15 and runs after January 29 are listed in a separate section, "after the deadline". In-time rows keep the order of arrival.
6. **Runner names.** A runner may appear under a handle of their choice. The relation and AAC labels are self-declared, and the runner states any tie to the vectors' author, including any commercial tie as defined in point 9. (The wording on commercial ties was proposed after #15, in pull request #20.)
7. **Ties.** Whoever compiles the table states any tie to a submission (their own, a client's, a business partner's) and does not compile that row. GOVERNANCE.md lists such ties.
8. **Facts taken as given.** A run report also lists any fact the run took from the submitted vectors without recomputing or validating it, for example a block's Merkle root read from the vectors file rather than from a chain the runner validated, or a comparison result supplied as an input rather than recomputed. The table copies it in the `taken as given` column. Like the labels in point 6, it is self-declared: the runner writes `none` when nothing was taken as given, and a blank means not stated. It is a claim by the runner, not a check by the compiler, and it does not change the labels in rule 3.
9. **Commercial ties.** The labels in rule 3 record who wrote the vectors and the implementation. They do not record whether the runner and the vectors' author share money. A commercial tie is a payment between them in either direction, a share of revenue, an ownership stake, or an agreement to enter one of these, signed or under negotiation, at the time of the run or before the table is published. The runner states it in the run report, or writes `none`; the submission states the same for any runner it names. The table copies it in the `commercial tie` column. A tie does not change the labels and is not a verdict on the run: it is shown next to them, so a reader can weigh both. Like the labels, it is self-declared, and a blank means not stated. Testing laboratories already treat ownership, finances and contracts as relationships that can threaten impartiality (ISO/IEC 17025:2017, 4.1.4); this applies the same idea to individual runs. (Proposed after #15, in pull request #20.)
10. **Subsets.** A runner may report a subset of a submission's cases. Before running them, the runner posts the case ids on the submission issue. The report says which cases were left out and why, whether any of those had already been run and with what result, and what the runner contributed to the submission, if anything. If the ids were not posted before the run, the report says so. Next to the result, the table says how many of the submission's cases were run (`n of m cases run`). These statements are self-declared. The labels in rule 3 apply to that report. (Proposed after #15, in pull request #21.)
11. **Checks not run.** A check the runner did not run is marked `not run` in the report or its output file, never as a pass or a fail. It is kept apart from a check that ran and could not conclude, and it is not the `did not run` status of points 2 and 4, which is for a submission whose command does not run. (Proposed after #15, in pull request #21.)

## How to take part

**Submit vectors:** open an issue titled `Round 2027-01 submission: <spec>` with the spec and revision, the repository and pinned commit of the vectors, who produced them, the command that runs them, where the expected results are, and any commercial tie between the vectors' author and a runner the submission names.

**Report a run:** comment on the submission issue with the runner, the commit run, the input shape, the implementation used, both sets of labels, the result, a direct link to the exact version of any output file with its SHA-256, any fact taken as given, for a subset the ids posted beforehand, any check not run, and any commercial tie to the vectors' author (or `none`).

## Conflict of interest

giskard09 maintains action-ref. giskard09 does not decide which specs enter or the order of the table, and any action-ref row needs runs by people other than giskard09. The other committers' declared ties are listed in GOVERNANCE.md.

## Co-hosting

The proposal asked whether another LFDT lab working in this area should be invited to co-host. That is raised with that lab separately and is not decided here.
