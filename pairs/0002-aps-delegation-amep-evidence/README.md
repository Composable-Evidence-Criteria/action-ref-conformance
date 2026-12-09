# Pair 0002: an APS AuthorityDelegationV1 chain carried as AMEP evidence

**Status: proposed (issue #12). Rerun from the published bytes by one committer other than the author (kenneives, with a verifier he wrote from this README), 11/11. GOVERNANCE rule 1 needs one more.**

## Criterion

As proposed in issue #12, applying pair 0001's criterion to a delegation chain:

> The AMEP evidence references each APS delegation by a `delegation_id` that recomputes from the APS record, in the same chain order. It never re-asserts authority beyond it: each AMEP grant's actions, validity window and depth stay within the APS member it references.

**Why it needs a test.** A carrier that re-signs a grant becomes, for its own format, the authority. In AMEP, a grant signed by an importer is what an AMEP verifier checks actions against. So the question is whether the importer added nothing. The informative `amep_expect` column shows why this can't be left to the carrier's own verifier: a carrier that extends a window or adds a parent-link shortcut comes out `preserved` there.

## Where each side comes from (GOVERNANCE rule 2)

| Side | Specification and revision | Produced by | Bytes in this folder |
|---|---|---|---|
| APS `AuthorityDelegationV1` | draft-pidlisnyi-aps-04 §4.1 (delegation_id and signature), §4.3 (chain verification) | Tymofii Pidlisnyi (aeoess), minted for the Agent Authority Conformance corpus | `vendor/aac-aps-conformance-suite-d9ede57/chain.json`: `fixtures/ancestor-revocation-chain/chain.json` from Agent-Authority-Conformance/aps-conformance-suite at `d9ede57`, unchanged, SHA-256 `78e88bb2db7663924e3713c3953f671d040b2fffb55177d194a697c6c1d41b9a`. Reused per "Working with other labs". |
| AMEP evidence carrying the chain | stafordtituss/amep, spec §5 (mandates, delegations, revocation status), suite v0.3.21 | stafordtituss (AMEP's author), with `generate.mjs` | the `amep_packet` in each vector, signed with test keys from public labels (`amep-keys.json`) |

The run that recomputes this chain's bytes and evaluates it as AMEP evidence is recorded separately in the AAC lab: Agent-Authority-Conformance/aps-conformance-suite#275 (Mode B, author-produced), with a reproduction in #276.

## Runs

| Run | By | Independent of the author? | Result |
|---|---|---|---|
| `python3 -I verify.py`, macOS, Python 3.11.8 and 3.9.6, 8 Dec 2026 | stafordtituss | No (author run) | 11/11 vectors match `MANIFEST.json`; both verdicts and all 4 reasons exercised |
| A separate verifier written from this README (JCS via the `rfc8785` package, Ed25519 via `cryptography`), at `d8ae231`, 8 Dec 2026 ([comment](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/14#issuecomment-7501281569)) | kenneives | Yes | 11/11 match `MANIFEST.json`, both verdicts and all 4 reasons; vendored chain byte-identical to the AAC corpus at `d9ede57` |
| The same separate verifier, at `dc47f08`, 8 Dec 2026 ([comment](https://github.com/Composable-Evidence-Criteria/action-ref-conformance/pull/14#issuecomment-7501825658)) | kenneives | Yes | 11/11 still match. Against `d8ae231`, only `neg_0009`, `verify.py`, `generate.mjs` and the READMEs changed; `neg_0009` now fails on the signature alone, and the README's rules (pinned keys, malformed APS facets, empty actions) match his verifier |

## What a verifier checks

`verify.py` uses the Python standard library only (3.9 or later) and has no network access. The RFC 8785 and Ed25519 code is pair 0001's, unchanged. For each vector, in order:
0. The vector's `aps_verification_keys` equal the vendored chain's keys. The keys are pinned in code, so a vector can't bring its own. Keys that differ are reported as `malformed_input`, not as a criterion result.
1. Every APS member's Ed25519 signature verifies over `"APS-AUTHORITY-DELEGATION-SIGNATURE-V1" || 0x00 || JCS(member without signature)`, under the key published for its `verification_method`.
2. Every AMEP grant's `x-aps.delegation_id` is the recomputed id of an APS member: `"sha256:" || hex(SHA-256("APS-AUTHORITY-DELEGATION-ID-V1" || 0x00 || JCS(member without delegation_id and signature)))`.
3. The AMEP grants follow the chain one to one, in order. The mandate references member 0, and each AMEP delegation references the next member and names the previous grant as its `parent`.
4. Each grant is within its member:
   - **Actions:** exact string match against `scope.grants`. APS scope profiles may define a hierarchy (`aps-hierarchical-v1`); this pair doesn't interpret it, so a narrower sub-scope counts as wider. That limit is stated, not hidden.
   - **Window:** AMEP `nbf` ≥ `time.not_before` and AMEP `exp` ≤ `time.not_after`, as instants. A missing bound is unbounded, so it counts as wider.
   - **Depth:** AMEP `depth` ≤ `depth.remaining`. A missing depth counts as wider.
   - **Empty actions:** a grant with no actions is within any member. It authorizes nothing, so nothing is widened.
   - **APS facets:** an APS member without `time.not_before`, `time.not_after` or `depth.remaining` is malformed APS (draft -04 requires all seven facets). The verifier reports it as `malformed_input`, not as a criterion result.

## Vectors

| Vector | Expect | Reason | AMEP verdict (informative) |
|---|---|---|---|
| `pos_0001-coherent-carrier` | PASS | | preserved |
| `pos_0002-coherent-carrier-root-revoked` | PASS | | violated (I6) |
| `pos_0003-carrier-narrows-window` | PASS | | preserved |
| `neg_0004-carrier-adds-an-action` | REJECT | `widens_authority` | violated (I1) |
| `neg_0005-carrier-extends-exp` | REJECT | `widens_authority` | **preserved** |
| `neg_0006-carrier-starts-earlier` | REJECT | `widens_authority` | **preserved** |
| `neg_0007-carrier-adds-depth` | REJECT | `widens_authority` | violated (I1) |
| `neg_0008-reference-does-not-recompute` | REJECT | `reference_mismatch` | **preserved** |
| `neg_0009-aps-member-altered-after-signing` | REJECT | `aps_signature_invalid` | violated (I1). The AMEP grant cites the altered member's recomputed id, so the signature is the only fault. |
| `neg_0010-parent-link-skips-a-member` | REJECT | `chain_order_mismatch` | **preserved** |
| `neg_0011-middle-member-omitted` | REJECT | `chain_order_mismatch` | **preserved** |

**Why `pos_0002` passes the criterion while AMEP says violated.** The carrier is faithful, and the root really is revoked: the criterion is about the carrier, and the verdict belongs to the authority. This is the same separation as pair 0001's `pos_0002`.

**Why `pos_0003` narrows the leaf, not a middle member** (kenneives's first suggestion on #12). Narrowing a middle member's window without its children leaves a child wider than its parent. That's still within the APS members, so the criterion passes, but AMEP's own chain rule (I1) rejects it. The vector narrows the leaf, where both agree.

**The bold rows** are the reason for the pair: carriers that widen the window, cite a reference that doesn't recompute, or skip a member, all of which AMEP's own verifier accepts. To AMEP, the carrier is the authority.

## Limits

- **Scope hierarchy:** actions compare exactly (see above). A hierarchy-aware comparison belongs to the APS side and is out of scope.
- **Facets not covered:** APS's spend, reputation, values and reversibility facets have no counterpart in AMEP's grant here. They are not compared, so this pair says nothing about them. AMEP resources are not compared either, since APS's scope has no resource facet separate from its grants.
- **Chain:** one APS chain, three members, all valid at the corpus's `now`. Revocation is exercised only as AMEP evidence (`pos_0002`), not by the criterion.
- **Not compared (from kenneives's rerun):** the AMEP grant's `principal`, `subject_agent` and `delegate` against the APS `issuer` and `subject`, and the APS records' own `parent_delegation_id` links. Both hold in all 11 vectors. Negatives for a swapped subject and a truncated leaf are candidates for a later revision.

## Regenerating

`generate.mjs` is a development tool. It needs an AMEP checkout for signing and for the informative verdicts, and rebuilds `vectors/`, `MANIFEST.json` and `amep-keys.json`:

```
node generate.mjs --amep PATH_TO_AMEP_CHECKOUT
```

The AMEP keys come from public labels, `SHA-256("cec-pair-0002:<label>")`. They are test keys and hold nothing.
