#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verifier for pair 0002: an Agent Passport System AuthorityDelegationV1 chain (draft-pidlisnyi-aps-04 section 4.1),
reused unchanged from the Agent Authority Conformance corpus at d9ede57, carried as AMEP evidence. Python standard
library only (3.9 or later), no network.

    python3 verify.py

Criterion: the AMEP evidence references each APS delegation by a delegation_id that recomputes from the APS record, in
the same chain order. It never re-asserts authority beyond it: each AMEP grant's actions, validity window and depth stay
within the APS member it references. For each vector, in order:

  1. every APS member's Ed25519 signature verifies over "APS-AUTHORITY-DELEGATION-SIGNATURE-V1" || 0x00 ||
     JCS(member without signature), under the key published for its verification_method;
  2. every AMEP grant names, in x-aps.delegation_id, a delegation_id that recomputes from an APS member as
     "sha256:" || hex(SHA-256("APS-AUTHORITY-DELEGATION-ID-V1" || 0x00 || JCS(member without delegation_id and signature)));
  3. the AMEP grants follow the APS chain one to one: the mandate references member 0, and each AMEP delegation
     references the next member and names the previous AMEP grant as its parent;
  4. each AMEP grant is within the member it references:
     - actions: every AMEP action is one of the member's scope.grants, compared as exact strings. APS scope profiles may
       define a hierarchy (aps-hierarchical-v1); this pair does not interpret it, so a narrower sub-scope counts as wider;
     - window: the AMEP nbf is at or after the member's time.not_before, and the AMEP exp is at or before its
       time.not_after, compared as instants; a missing nbf or exp is unbounded, so wider;
     - depth: the AMEP depth is at most the member's depth.remaining; a missing depth is unbounded, so wider.

The AMEP verdict on each carrier packet (MANIFEST.json amep_expect) is informative and is not recomputed here.

Exit 0 when every vector matches MANIFEST.json, both verdicts are seen and every declared reason is exercised; 1 on a
conformance failure; 2 if the suite itself is broken.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ID_TAG = b"APS-AUTHORITY-DELEGATION-ID-V1\x00"
SIG_TAG = b"APS-AUTHORITY-DELEGATION-SIGNATURE-V1\x00"


# The RFC 8785 and Ed25519 code below is pair 0001's verify.py, unchanged (magentixai, Apache-2.0).
class Reject(Exception):
    pass


# ---------- RFC 8785, for the scope this pair uses: ASCII member names, no floats (checked, not assumed)

def _scope(v):
    if isinstance(v, float):
        raise Reject("malformed_input")
    if isinstance(v, dict):
        for k, x in v.items():
            if not k.isascii():
                raise Reject("malformed_input")
            _scope(x)
    elif isinstance(v, list):
        for x in v:
            _scope(x)


def jcs(v) -> bytes:
    _scope(v)
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


# ---------- Ed25519 verification (RFC 8032 section 5.1.7), affine arithmetic

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P


def _add(a, b):
    (x1, y1), (x2, y2) = a, b
    t = D * x1 * x2 * y1 * y2 % P
    return ((x1 * y2 + x2 * y1) * pow(1 + t, -1, P) % P, (y1 * y2 + x1 * x2) * pow(1 - t, -1, P) % P)


def _mul(k, pt):
    acc = (0, 1)
    while k:
        if k & 1:
            acc = _add(acc, pt)
        pt = _add(pt, pt)
        k >>= 1
    return acc


def _decode(b: bytes):
    if len(b) != 32:
        return None
    y = int.from_bytes(b, "little") & ((1 << 255) - 1)
    sign = b[31] >> 7
    if y >= P:
        return None
    xx = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P:
        x = x * pow(2, (P - 1) // 4, P) % P
    if (x * x - xx) % P:
        return None
    if x == 0 and sign:
        return None
    if x & 1 != sign:
        x = P - x
    return (x, y)


def _encode(pt) -> bytes:
    x, y = pt
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


BASE = _decode((4 * pow(5, -1, P) % P).to_bytes(32, "little"))


def ed25519_verify(pub: bytes, msg: bytes, sig: bytes) -> bool:
    if len(sig) != 64:
        return False
    a, r = _decode(pub), _decode(sig[:32])
    s = int.from_bytes(sig[32:], "little")
    if a is None or r is None or s >= L:
        return False
    h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % L
    return _encode(_mul(s, BASE)) == _encode(_add(r, _mul(h, a)))



# ---------- the criterion

def without(o, *keys):
    return {k: v for k, v in o.items() if k not in keys}


def instant(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


VENDORED = json.loads((HERE / "vendor/aac-aps-conformance-suite-d9ede57/chain.json").read_text(encoding="utf-8"))["verification_keys"]


def check_criterion(v: dict) -> None:
    # the APS keys are the vendored chain's, pinned in code (kenneives, #14): a vector can't bring its own
    chain, keys, packet = v["aps_chain"], VENDORED, v["amep_packet"]
    if v.get("aps_verification_keys") != VENDORED:
        raise Reject("malformed_input")
    # 1. APS signatures
    for m in chain:
        pub = keys.get(m["verification_method"])
        if pub is None or not ed25519_verify(bytes.fromhex(pub), SIG_TAG + jcs(without(m, "signature")), bytes.fromhex(m["signature"])):
            raise Reject("aps_signature_invalid")
    ids = ["sha256:" + hashlib.sha256(ID_TAG + jcs(without(m, "delegation_id", "signature"))).hexdigest() for m in chain]
    grants = list(packet.get("mandates", [])) + list(packet.get("delegations", []))
    # 2. every reference recomputes
    for g in grants:
        if g.get("x-aps", {}).get("delegation_id") not in ids:
            raise Reject("reference_mismatch")
    # 3. one to one, in order
    mandates, dels = packet.get("mandates", []), packet.get("delegations", [])
    if len(mandates) != 1 or len(dels) != len(chain) - 1 or mandates[0]["x-aps"]["delegation_id"] != ids[0]:
        raise Reject("chain_order_mismatch")
    prev = mandates[0]["id"]
    for i, d in enumerate(dels, start=1):
        if d["x-aps"]["delegation_id"] != ids[i] or d.get("parent") != prev:
            raise Reject("chain_order_mismatch")
        prev = d["id"]
    # 4. never wider than the member it references
    for g, m in zip([mandates[0]] + dels, chain):
        c, a = g.get("claims", {}), m["authority"]
        if not set(c.get("actions", [])) <= set(a["scope"]["grants"]):
            raise Reject("widens_authority")
        if "nbf" not in c or instant(c["nbf"]) < instant(a["time"]["not_before"]):
            raise Reject("widens_authority")
        if "exp" not in c or instant(c["exp"]) > instant(a["time"]["not_after"]):
            raise Reject("widens_authority")
        if "depth" not in c or c["depth"] > a["depth"]["remaining"]:
            raise Reject("widens_authority")


def main() -> int:
    manifest = json.loads((HERE / "MANIFEST.json").read_text(encoding="utf-8"))
    reasons = set(manifest["reject_reasons"])
    seen_verdicts, seen_reasons, failures = set(), set(), 0
    for entry in manifest["vectors"]:
        v = json.loads((HERE / "vectors" / entry["file"]).read_text(encoding="utf-8"))
        try:
            check_criterion(v)
            verdict, reason = "PASS", None
        except Reject as r:
            verdict, reason = "REJECT", str(r)
        except Exception:
            verdict, reason = "REJECT", "malformed_input"
        ok = verdict == entry["expect"] and reason == entry["reason"]
        failures += not ok
        seen_verdicts.add(verdict)
        if reason:
            seen_reasons.add(reason)
        print("%-4s %-50s %-6s %-22s amep(informative)=%s" % ("ok" if ok else "FAIL", entry["file"], verdict, reason or "", entry["amep_expect"]))
    if seen_verdicts != {"PASS", "REJECT"} or not reasons <= seen_reasons:
        print("SUITE BROKEN: verdicts seen %s; reasons not exercised %s" % (sorted(seen_verdicts), sorted(reasons - seen_reasons)))
        return 2
    print("%d/%d vectors match MANIFEST.json; both verdicts seen; all %d reasons exercised"
          % (len(manifest["vectors"]) - failures, len(manifest["vectors"]), len(reasons)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
