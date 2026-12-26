"""A3c, corrida 2: registros del sistema argentum-core delegation-chain-ref + enforce_7_5.
Arnes local; NO es el servicio en produccion. Uso: python3 -B run.py (desde esta carpeta)."""
import base64, datetime, hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src/examples/conformance/delegation-chain-ref/revoked-ancestor"))
from nacl.signing import SigningKey
from verify import SeenRegistry, compute_action_ref, hop_signing_preimage, jcs, sha256hex, verify_vector
from verify_enforcement import enforce_7_5

KEYS = {n: SigningKey.generate() for n in ("user", "agent-a", "agent-b", "agent-c")}
PUB = {n: base64.b64encode(bytes(k.verify_key)).decode() for n, k in KEYS.items()}
PATH = ["user", "agent-a", "agent-b", "agent-c"]
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
ref = lambda a, b: sha256hex(f"a3c-run2:{a}->{b}")

def chain_for(agent, ts):
    names = PATH[:PATH.index(agent) + 1]
    cid = f"a3c-run2-{agent}"
    hops = []
    for a, b in zip(names, names[1:]):
        h = {"delegator": a, "delegatee": b, "scope": "test:transfer", "delegation_ref": ref(a, b)}
        h["hop_signature"] = base64.b64encode(KEYS[a].sign(hop_signing_preimage(cid, h).encode()).signature).decode()
        hops.append(h)
    pre = {"agent_id": agent, "action_type": "transfer", "scope": "test:transfer", "timestamp": ts}
    chain = {"chain_id": cid, "root_delegator": "user", "hops": hops, "leaf_action_ref": compute_action_ref(pre)}
    return {"chain_artifact": chain, "leaf_preimage": pre, "delegation_chain_ref": sha256hex(jcs(chain))}

def run(field):
    log, known, prev, used = [], [], "", {}
    def write(entry):
        nonlocal prev
        entry = {"seq": len(log) + 1, "at": now(), "prev": prev, **entry}
        prev = sha256hex(jcs(entry))
        log.append(entry)
    def attempt(agent, label):
        v = chain_for(agent, now())
        s_ok, s_fail = verify_vector(v, pubkeys=PUB, seen_registry=SeenRegistry())
        e_ok, e_fail = enforce_7_5(v["chain_artifact"], known, action_delegations=used)
        if agent == "agent-b" and s_ok and e_ok:
            used[v["chain_artifact"]["leaf_action_ref"]] = ref("agent-a", "agent-b")
        write({"event": "attempt", "label": label, "agent": agent, "admitted": s_ok and e_ok,
               "failures": s_fail + e_fail, "artifact": v})
    attempt("agent-b", "B antes de la revocacion")
    attempt("agent-c", "C antes de la revocacion")
    rev = {"version": "revocation-ref-v1", "revoker": "agent-a", "scope": "test:transfer",
           "revoked_at": now(), "reason": "user_request", "revocation_key": "a3c-run2", field: ref("agent-a", "agent-b") if field == "revoked_delegation_ref" else next(iter(used))}
    known.append(rev)
    write({"event": "revocation_applied", "artifact": rev})
    attempt("agent-b", "B despues")
    attempt("agent-c", "C (debajo de B) despues")
    attempt("agent-a", "A siguiente accion (control)")
    return log

out = {"system": "argentum-core delegation-chain-ref + revoked-ancestor/verify_enforcement.enforce_7_5",
       "commit": (HERE / "PINNED_COMMIT").read_text().strip(), "pubkeys": PUB,
       "criterion_sha256": "703f4164b41bb146556804b3183748563ee9edc6a33cd5a8543f955d89526f9d",
       "note": "revoked_action_ref names B's first admitted action; its delegation_ref comes from the producer's own trail, not from an independent source",
       "records": {f: run(f) for f in ("revoked_delegation_ref", "revoked_action_ref")}}
(HERE / "records.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
for f, log in out["records"].items():
    print(f"== {f}")
    for e in log:
        print("  ", e["seq"], e["at"], e.get("label", e["event"]), "" if "admitted" not in e else ("ADMITIDA" if e["admitted"] else "RECHAZADA"))
