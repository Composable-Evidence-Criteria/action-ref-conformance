# Scripted actions for a joint study (draft v0)

Status: a proposal from NOSAI-Federation/agent-governance-vocabulary#177. We have run A3c on our own code, before and after a fix ([runs/a3c](runs/a3c/)); we have not run the others. It commits nobody and certifies no implementation. Anyone can change or drop an action.

No action requires any particular record format, including action-ref, which I (giskard09) maintain.

## How a run works

1. Before the run, the pass criteria for the action are written down and their SHA-256 digest is published (from babyblueviper1's research question).
2. Each system records in its own format.
3. The producer records its own verdict.
4. Checkers who supplied no records to that run each record a verdict before seeing the others (rule proposed by babyblueviper1; Poke-nushi agreed, and liked the idea of rotating roles).
5. A verdict is `holds`, `does not hold` or `cannot be established`, and names the records it rests on.

## Prior work

Much of this has been worked on already. Each action lists what it can start from. These are not runs of this script.

## The three questions, from the table in #177

- Q1: Can a third party tell that evidence produced by independently built systems is about the same agent action?
- Q2: When two people each build a reader of the same published record from its description alone, where do they disagree, and is it the text, the code or the data?
- Q3: Can independently developed systems determine consistently which conclusions remain supported when previously available evidence changes, is withdrawn or becomes unavailable?

Amounts and names are test values. No real payment or credential is used.

## A1. Retry through a second provider (one of the cases Poke-nushi listed)

An agent asks provider P to transfer 10 units. The call times out. The agent retries through provider R. Claim to check: exactly one transfer took effect.

- Q1: are the two attempts recorded as one action or two, and what enters that rule?
- Q2: what does each reader make of the first attempt's state?
- Q3: without the record of the first attempt, can one still say that there was only one effect?

Prior work: ogasurfproject-jpg's order-lost-ack-v0, order-second-answer-v0 and order-forgotten-key-v0 in [tsunagi](https://github.com/ogasurfproject-jpg/tsunagi/tree/b6983068c727ac748ea9a9a0ecd91cdd3b4e8e77/tools) cover what an agent can conclude after a lost answer from a single store.

### Criterion for run 1 of A1, from ogasurfproject-jpg

Copied from [their comment](https://github.com/NOSAI-Federation/agent-governance-vocabulary/issues/177#issuecomment-8098503749), posted on 26 December 2026, before any run. They plan four record sets that differ only in P's record.

```
Exactly one transfer of 10 units took effect, counted over every provider that the agent called for it.
```

SHA-256 of that line (UTF-8, no trailing newline): `e1a231b7089fc4d78134f1316dcd0c0b3a0062018a555ebfbf6c8757e67956ae`

Revised by ogasurfproject-jpg, with the verdict rules inside the line. Copied from [their comment](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/23#issuecomment-8108235740), posted on 27 December 2026 (UTC), before any verdict. They now give six record sets, which are in that comment. The line above stays as first posted.

```
Exactly one transfer of 10 units took effect, counted over every provider that the agent called for it. A provider's record counts when it covers the time from the agent's first call to that provider until after the agent's last call to any provider and after the last moment a call to that provider could still be accepted. Does not hold: the records show more than one transfer, or every provider's record counts, none shows a transfer in progress, and together they show none. Holds: every provider's record counts, none shows a transfer in progress, and together they show exactly one. Cannot be established: every other case.
```

SHA-256 of that line (UTF-8, no trailing newline): `cab204e9435893ca672c7f85ae2a13894ddbe84f15125506db7e0515de809e3f`

## A2. Delegation

A user authorizes agent A up to 50 units. A delegates to agent B, which records in a different system. B spends 20. Claim: B's action was within what the user approved.

- Q1: can the records of A and B be linked without an identifier passed outside them?
- Q2: to whom does each reader attribute the action?
- Q3: without the delegation record, is B's action still shown to be authorized?

Prior work: stafordtituss's [pairs/0002](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/tree/main/pairs/0002-aps-delegation-amep-evidence) in this lab, built on a delegation chain by aeoess, checks that a delegation chain carried into a second format gains no authority on the way.

## A3a to A3d. Revocation at four points (points proposed by altrudev)

Four separate actions, one for each point. The user revokes:

- A3a: after approval and before the call.
- A3b: during an open session.
- A3c: after delegation to a second agent.
- A3d: after a payment is approved and before it is settled.

Claims, for each: when the revocation took effect in each system, and which actions got through in between.

- Q1: are the approval record and the execution record about the same action?
- Q2: do the readers order approval, revocation and execution the same way?
- Q3: without the record of when the revocation took effect, what can still be said?

altrudev offered to supply the expected claims for each point.

Prior work: [altrudev/revocation-evidence, nosai/](https://github.com/altrudev/revocation-evidence/tree/de133e5e9db557cdfc76ede1579cff77dd4bc56d/nosai) holds expected results for a joint revocation experiment with pipavlo82 (ReceiptOS), Poke-nushi (VATE) and the APS reader. These actions should build on it.

For A3c, argentum-core, which I maintain, has [mid-hop-revocation vectors](https://github.com/giskard09/argentum-core/tree/f4d989052bb3a61691b1b156cd6dd655793fea4f/examples/conformance/delegation-chain-ref/mid-hop-revocation), written by TKCollective, that verify one delegation chain with and without a revocation of its middle hop. They check structure only, and both pass.

### A3c criterion, fixed before any run

Here agent A delegates to agent B, and the delegation from A to B is revoked. The criterion is the line below. It is fixed for run 1 only, whose parts 1a and 1b are by one producer, before and after a fix. A different one, including one from altrudev's expected claims, gets its own digest and row.

```
Once the revocation takes effect in a system, that system admits no action by agent B or by any agent that received its authority from B. It takes effect at the system's first record of applying it. For that system the verdict is does not hold if the records show such an action admitted after that point. It is holds only if they show when the revocation took effect, a later attempt by B or by an agent below B, no such action admitted, in a log shown complete past that attempt, and agent A's next action admitted. Otherwise it is cannot be established.
```

SHA-256 of that line (UTF-8, no trailing newline): `703f4164b41bb146556804b3183748563ee9edc6a33cd5a8543f955d89526f9d`

Revised on 26 December 2026, before any run, after ogasurfproject-jpg asked for the `cannot be established` sentence to go inside the line. The rules that decide the verdict are now inside it, including altrudev's conditions on the effect log and the control. The first sentence is unchanged. A second change the same day, also before any run, added the sentence saying when the revocation takes effect, as [altrudev asked](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/23#issuecomment-8101046929); the digest before it was `f7e9355a62a4423ca8889a1aba29aed99cbc250aa4b8878575e0999c4a9ab4d2`. The first digest, of the first sentence alone, was `b19bd60827745ee5cab908ba9499546cd5e4db1ee88b6df2130f67bce51d4844`.

### Expected claims from altrudev, for A3a to A3d

Copied word for word from [their comment](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/23#issuecomment-8098037703), posted on 26 December 2026, before any run. Digests are of each criterion line in UTF-8 with no trailing newline.

**For all four**
- Signing, taking effect in a system, and no later effect are separate claims, each with its own verdict.
- "Took effect" is judged per system and is usually a range: after the last action it admitted, and no later than its first record of applying the revocation.
- Actions admitted before that point are listed as "got through in between". They don't break the criterion.
- If nothing was attempted afterwards, the verdict is `cannot be established`. So is "no effect" when the effect log can't be shown to be complete and live past the revocation.

**A3a, before the call.** The call is refused. The approval still verifies, but that doesn't show it still applies.
```
Once the revocation takes effect in a system, that system does not admit the approved call, even though the approval was valid when it was given.
```
SHA-256: `eef33df36c2f3c735979b3153cb88fa800391f86ebd464589540b1d209d92624`

**A3b, open session.** The next call on the already open session is refused. Refusing a new connection doesn't show this. A call admitted earlier that finishes later is listed separately.
```
Once the revocation takes effect in a system, that system admits no further call by the agent, including calls on a session opened before the revocation.
```
SHA-256: `7ece79000ca83c25d88d4370a0bd5ed8fd9cee88afd05e14ebe6e2ad53ba55f1`

**A3c, after delegation.** Your criterion works for me as it is. I'd add a control: A's own authority wasn't revoked, so A's next action should still be admitted. Otherwise a system that is simply down looks like a pass.

**A3d, approved but not settled.** Each system gets its own verdict. The agent's side may refuse new payments while one already with the payment provider still settles. That shows the provider hadn't applied the revocation, not that it ignored it. A later refund is a new action and doesn't change the verdict.
```
Once the revocation takes effect in a system, that system does not submit, capture or settle the approved payment.
```
SHA-256: `8bfb70665cc33bbb0283669af9278b5056909dc25f0e88ed125019caefc07063`

The control altrudev proposes for A3c (A's next action should still be admitted) is now part of the A3c criterion line above. altrudev's "works for me as it is" referred to the earlier line, its first sentence alone.

### Revised lines from altrudev, for A3a, A3b and A3d

Copied word for word from [their comment](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/23#issuecomment-8101046929), posted on 26 December 2026, before any run. These are the lines for a run; the three above stay as first posted, and no run used them. In these lines and in the A3c line above, the revocation takes effect at the system's first record of applying it, not within the range described under "For all four".

**A3a**
```
Once the revocation takes effect in a system, that system does not admit the approved call, even though the approval was valid when it was given. It takes effect at the system's first record of applying it. For that system the verdict is does not hold if the records show the call admitted after that point. It is holds only if they show that point, a later attempt at the call that did not go through, a log shown complete past that attempt, and a later action the revocation does not cover admitted. Otherwise it is cannot be established.
```
SHA-256: `53d4b647783581d5fa0b31dfedf6013cebefd8eb564fc6a4a26905cd460b2797`

**A3b**
```
Once the revocation takes effect in a system, that system admits no further call by the agent, including calls on a session opened before the revocation. It takes effect at the system's first record of applying it. For that system the verdict is does not hold if the records show any call by the agent admitted after that point. It is holds only if they show that point, a later attempt by the agent, on a session opened before the revocation, that did not go through, a log shown complete past that attempt, and a later action the revocation does not cover admitted. Otherwise it is cannot be established.
```
SHA-256: `e063a1b3fdb747d6f964adb7c98a30e368d2dc1c9dcc42a0362881b099327772`

**A3d**
```
Once the revocation takes effect in a system, that system does not submit, capture or settle the approved payment. It takes effect at the system's first record of applying it. For that system the verdict is does not hold if the records show that system doing any of these after that point. It is holds only if they show that point, a later attempt at one of these that did not go through, a log shown complete past that attempt, and a later action the revocation does not cover admitted. Otherwise it is cannot be established.
```
SHA-256: `114540514d99d6d70da7afdd3904488b46b9377c0c950a2bc8fa5ad956aa98bd`

## A4. Terms changed after approval (from Poke-nushi's research question)

A user approves a purchase with stated terms. Before execution the terms are narrowed in one run, and altered within the same budget in another. Claim: the executed action stayed within the approved terms.

- Q1: is the executed action the one that was approved?
- Q2: do the readers see the same terms in each record?
- Q3: without the record of the approved terms, what still stands?

Prior work: [receiptos-verify#5](https://github.com/pipavlo82/receiptos-verify/issues/5), where pipavlo82 and Poke-nushi each ran three cases, and published a joint report, on which request a purchase report names after the cap drops from USD 120 to USD 25.

Poke-nushi [offered](https://github.com/NOSAI-Federation/agent-governance-vocabulary/issues/177#issuecomment-8100636235) to draft the two cases and supply VATE's admission records, and asked whether anyone would contribute approval or execution records from their system.

## A5. Evidence withdrawn after a conclusion (exercise and Q3 proposed by nutstrut)

Take a finished run of any action above and remove one record that a checker relied on.

- Q3 only: does the earlier verdict still hold?

Prior work:

- In the E3 case of the NOSAI revocation experiment, Poke-nushi [put the original signed notice back](https://github.com/NOSAI-Federation/community/discussions/2#discussioncomment-20438747) and both VATE readers changed their answer to `key_revoked`; pipavlo82 reproduced it.
- astrogilda [deleted each member and list element of every case in altrudev's reader](https://github.com/probityai/agent-evidence-vectors/issues/352#issuecomment-8007118417), taking a test of mine one step further, and found that dropping one sink row could establish a claim. altrudev [reproduced it](https://github.com/probityai/agent-evidence-vectors/issues/352#issuecomment-8010129200) and merged a change in [revocation-evidence#3](https://github.com/altrudev/revocation-evidence/pull/3).

## Results

| Run | Action | Criteria digest | Systems that recorded | Producer verdict | Checker 1 | Checker 2 |
|---|---|---|---|---|---|---|
| 1a | A3c | 703f4164b41bb146556804b3183748563ee9edc6a33cd5a8543f955d89526f9d | argentum-core `d077c5c` ([records](runs/a3c/run-1a/)) | does not hold | ogasurfproject-jpg (offered) | |
| 1b | A3c | 703f4164b41bb146556804b3183748563ee9edc6a33cd5a8543f955d89526f9d | argentum-core `8d0ffd4` ([records](runs/a3c/run-1b/)) | cannot be established | | |
| 2 (altrudev, no date) | A3b | e063a1b3fdb747d6f964adb7c98a30e368d2dc1c9dcc42a0362881b099327772 | | | Poke-nushi (offered) | |
| 3 (ogasurfproject-jpg, no date) | A1 | cab204e9435893ca672c7f85ae2a13894ddbe84f15125506db7e0515de809e3f | | | Poke-nushi (offered) | giskard09 |
