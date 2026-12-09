#!/usr/bin/env node
// SPDX-License-Identifier: Apache-2.0
// Development tool for pair 0002: writes vectors/ and MANIFEST.json. Needs an AMEP checkout (stafordtituss/amep) for its
// signing and its verifier, which supplies the informative amep_expect column. verify.py does not need it.
//   node generate.mjs --amep PATH_TO_AMEP_CHECKOUT
// The APS chain is vendored unchanged from the Agent Authority Conformance corpus; AMEP keys come from public labels,
// SHA-256("cec-pair-0002:<label>"), and are test keys that hold nothing.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash, createPrivateKey } from "node:crypto";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const amepRoot = resolve(process.argv[process.argv.indexOf("--amep") + 1]);
const { Key, keyset, sdk, verifyPacket, canon } = await import("file://" + join(amepRoot, "packages/js/src/index.mjs"));
const CHAIN = JSON.parse(readFileSync(join(here, "vendor/aac-aps-conformance-suite-d9ede57/chain.json"), "utf8"));
const aps = CHAIN.chain, NOW = CHAIN.now;

const pkcs8 = l => createPrivateKey({ key: Buffer.concat([Buffer.from("302e020100300506032b657004220420", "hex"),
  createHash("sha256").update(`cec-pair-0002:${l}`).digest()]), format: "der", type: "pkcs8" });
const IMPORT = new Key("aps-import", ["issuer"], pkcs8("aps-import")), HOST = new Key("aps-boundary-host", ["host"], pkcs8("aps-boundary-host"));
const OBS = new Key("aps-observer", ["observer"], pkcs8("aps-observer"));
const KEYS = keyset(IMPORT, HOST, OBS);
KEYS[IMPORT.kid].operator = KEYS[HOST.kid].operator = "op:aps-boundary.example";
KEYS[OBS.kid].operator = "op:aps-observer.example";
for (const k of [IMPORT, HOST, OBS]) KEYS[k.kid].clock_skew = 1;
const sign = (k, o) => k.sign(o, { v: 2 });
const RES = "aps:resource/r-1";

// The coherent carrier: each AMEP grant copies its APS member's grants, window and depth, and names its delegation_id.
const grantOf = (d, i, ids, over = {}) => {
  const a = d.authority, base = { actions: [...a.scope.grants], resources: ["aps:resource/*"], ceiling: "write_shared",
    exp: a.time.not_after, nbf: a.time.not_before, depth: a.depth.remaining };
  const claims = { ...base, ...over };
  const xaps = { "x-aps": { delegation_id: over.__ref ?? d.delegation_id } };
  delete claims.__ref; delete claims.__parent;
  return i === 0
    ? { ...sdk.mandate(ids[0], d.issuer, claims, { subjectAgent: d.subject }), ...xaps }
    : { ...sdk.delegation(ids[i], over.__parent ?? ids[i - 1], claims, { delegate: d.subject }), ...xaps };
};
function vector(id, { members = [0, 1, 2], overrides = {}, apsEdit = null, revokeRoot = false } = {}) {
  const chain = JSON.parse(JSON.stringify(aps));
  if (apsEdit) apsEdit(chain);
  const ids = members.map((m, k) => (k === 0 ? "m-root" : `d-${m}`));
  const apsId = d => "sha256:" + createHash("sha256").update(Buffer.concat([Buffer.from("APS-AUTHORITY-DELEGATION-ID-V1"), Buffer.from([0]),
    Buffer.from(canon(Object.fromEntries(Object.entries(d).filter(([k]) => k !== "delegation_id" && k !== "signature"))), "utf8")])).digest("hex");
  const resolved = Object.fromEntries(Object.entries(overrides).map(([m, o]) => [m, o.__refOf !== undefined
    ? Object.fromEntries([...Object.entries(o).filter(([k]) => k !== "__refOf"), ["__ref", apsId(chain[o.__refOf])]]) : o]));
  const grants = members.map((m, k) => sign(IMPORT, grantOf(chain[m], k, ids, resolved[m] ?? {})));
  const leaf = chain[members.at(-1)];
  const objs = [...grants];
  if (revokeRoot) objs.push(sign(IMPORT, { kind: "status", target: "m-root", as_of: NOW, revoked_at: NOW }));
  objs.push(sign(HOST, sdk.interpretation("a-1", "aps:action", "aps-04", { source: "curated" })));
  objs.push(sign(HOST, sdk.invocation("i-1", ids.at(-1), "a-1", NOW, leaf.authority.scope.grants[0], RES, "write_shared", { actor: leaf.subject })));
  objs.push(sign(OBS, sdk.effect("e-1", "i-1", "aps-observer", "L2", sdk.effectBody(leaf.authority.scope.grants[0], RES, "write_shared", NOW))));
  const packet = sdk.packet(objs, { amepVersion: "0.3" });
  return { id, aps_chain: chain, aps_verification_keys: CHAIN.verification_keys, amep_packet: packet };
}
const cases = [
  ["pos_0001-coherent-carrier", {}, "PASS", null],
  ["pos_0002-coherent-carrier-root-revoked", { revokeRoot: true }, "PASS", null],
  ["pos_0003-carrier-narrows-window", { overrides: { 2: { nbf: "2026-09-20T12:30:00.000Z", exp: "2026-09-20T23:00:00.000Z" } } }, "PASS", null],
  ["neg_0004-carrier-adds-an-action", { overrides: { 2: { actions: ["calendar:write", "calendar:delete"] } } }, "REJECT", "widens_authority"],
  ["neg_0005-carrier-extends-exp", { overrides: { 0: { exp: "2026-09-22T00:00:00.000Z" } } }, "REJECT", "widens_authority"],
  ["neg_0006-carrier-starts-earlier", { overrides: { 1: { nbf: "2026-09-20T10:30:00.000Z" } } }, "REJECT", "widens_authority"],
  ["neg_0007-carrier-adds-depth", { overrides: { 1: { depth: 2 } } }, "REJECT", "widens_authority"],
  ["neg_0008-reference-does-not-recompute", { overrides: { 1: { __ref: "sha256:" + "0".repeat(64) } } }, "REJECT", "reference_mismatch"],
  // the altered member's id is recomputed and cited, so only its signature fails (kenneives, #14)
  ["neg_0009-aps-member-altered-after-signing", { apsEdit: c => { c[1].authority.scope.grants = ["calendar:write", "calendar:delete"]; },
    overrides: { 1: { __refOf: 1 } } }, "REJECT", "aps_signature_invalid"],
  ["neg_0010-parent-link-skips-a-member", { overrides: { 2: { __parent: "m-root" } } }, "REJECT", "chain_order_mismatch"],
  ["neg_0011-middle-member-omitted", { members: [0, 2] }, "REJECT", "chain_order_mismatch"],
];
mkdirSync(join(here, "vectors"), { recursive: true });
const entries = [];
for (const [file, opts, expect, reason] of cases) {
  const v = vector(file, opts);
  writeFileSync(join(here, "vectors", `${file}.json`), JSON.stringify(v, null, 1) + "\n");
  const { verdict } = verifyPacket(v.amep_packet, KEYS);
  entries.push({ file: `${file}.json`, expect, reason, amep_expect: `${verdict.outcome}${verdict.invariant && verdict.invariant !== "-" ? " " + verdict.invariant : ""}` });
}
const manifest = {
  pair: "0002-aps-delegation-amep-evidence",
  criterion: "The AMEP evidence references each APS delegation by a delegation_id that recomputes from the APS record, in the same chain order. It never re-asserts authority beyond it: each AMEP grant's actions, validity window and depth stay within the APS member it references.",
  reject_reasons: {
    aps_signature_invalid: "an APS member's Ed25519 signature does not verify under the key published for its verification_method",
    reference_mismatch: "an AMEP grant names a delegation_id that is not the recomputed id of any APS member",
    chain_order_mismatch: "the AMEP grants do not follow the APS chain one to one: a member is missing, or a parent link skips or reorders members",
    widens_authority: "an AMEP grant has an action, a validity window or a depth wider than the APS member it references",
  },
  amep_note: "amep_expect is AMEP's own verdict on the carrier packet (suite v0.3.21 reference verifiers), reported beside the criterion and never part of it. A widened carrier can come out preserved there: to AMEP, the carrier is the authority.",
  vectors: entries,
};
writeFileSync(join(here, "MANIFEST.json"), JSON.stringify(manifest, null, 1) + "\n");
writeFileSync(join(here, "amep-keys.json"), JSON.stringify(KEYS, null, 1) + "\n");
for (const e of entries) console.log(e.file, e.expect, e.reason ?? "", "| amep:", e.amep_expect);
