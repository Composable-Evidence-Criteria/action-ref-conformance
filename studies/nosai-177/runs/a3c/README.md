# A3c, run 1: two parts by one producer (argentum-core, which I, giskard09, maintain)

System: the enforcement example `delegation-chain-ref/revoked-ancestor/verify_enforcement.py` (`enforce_7_5`), called by a local harness (`run.py`). It is not a running service. I wrote the harness knowing the code. In the harness agent-a issues the revocation, not the user.

Criterion: the A3c line, digest `703f4164b41bb146556804b3183748563ee9edc6a33cd5a8543f955d89526f9d`, published before both parts. 1a ran on the code as it was and 1b after a fix.

| Part, field | argentum-core commit | B after the revocation | C (below B) after | A, control | Producer verdict | Records (seq) |
|-------------|----------------------|------------------------|-------------------|------------|------------------|---------------|
| 1a, `revoked_delegation_ref` | `d077c5c` | admitted | admitted | admitted | does not hold | 3-5 |
| 1a, `revoked_action_ref` | `d077c5c` | admitted | refused | admitted | does not hold | 3-4 |
| 1b, `revoked_delegation_ref` | `8d0ffd4` | refused | refused | admitted | cannot be established | 3-6 |
| 1b, `revoked_action_ref` | `8d0ffd4` | refused | refused | admitted | cannot be established | 3-6 |

- 1a showed two defects: the delegatee of the revoked delegation was not refused, and `revoked_delegation_ref` was not read. We changed the code in [argentum-core#252](https://github.com/giskard09/argentum-core/pull/252) and ran again. 1b does not replace 1a.
- 1b is `cannot be established` because the log is the producer's own hash chain: nothing outside the producer shows that no entry was left out.
- The `revoked_action_ref` rows do not take the same input. In 1a the field carried a `delegation_ref`. In 1b it carries B's `action_ref`, and the harness passes the code the action-to-delegation pair, from the producer's own trail.
- Two repetitions on unmerged commits between 1a and 1b, with the same pattern as 1b, are not included.
- Attempts made within the same millisecond have identical artifacts; `seq` tells them apart.

No checker has recorded a verdict yet. Anyone who supplied no records to these runs can, and by the script's rule should do so before reading the other verdicts, ours included.

## Reading and re-running

Labels in the records are in Spanish: `antes de la revocacion` = before the revocation, `despues` = after, `debajo de B` = below B, `siguiente accion` = next action; `ADMITIDA` = admitted, `RECHAZADA` = refused.

To re-run, copy a run folder (`run.py` overwrites `records.json`) and, from the copy, with PyNaCl installed and `PINNED_COMMIT` checked out from argentum-core into `src/`:

    mkdir src && git -C <argentum-core> archive "$(cat PINNED_COMMIT)" examples/conformance/delegation-chain-ref | tar x -C src
    python3 -B run.py

Keys and timestamps are new on each run, so `records.json` will differ; the admitted and refused pattern is what to compare.
