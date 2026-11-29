#!/usr/bin/env python3
"""SwarmBond verdict verifier — check a .signed verdict end-to-end.

1. verdict object hashes to the attested sha256 (unmodified)
2. EIP-191 signature recovers the attested judge address (authentic)
3. judge address is enrolled in registry/judges.yaml with a scope that
   covers the verdict result (fraud requires scope: full)

Exit 0 = authentic + enrolled + in-scope. Exit 1 = any failure.
Usage: python3 scripts/verify_verdict.py <verdict.json.signed> [--roster registry/judges.yaml]
"""

import argparse
import hashlib
import json
import os
import sys

try:
    from eth_account import Account
    from eth_account.messages import encode_defunct
    import yaml
except ImportError:
    print("ERROR: needs eth-account + pyyaml. pip install eth-account pyyaml", file=sys.stderr)
    sys.exit(1)

SCOPE_RULES = {"verified": {"verify", "full"}, "rejected": {"verify", "full"}, "fraud": {"full"}}


def canonical_sha256(obj):
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return blob, hashlib.sha256(blob).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Verify a signed SwarmBond verdict")
    ap.add_argument("signed_file")
    ap.add_argument("--roster", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "registry", "judges.yaml"))
    args = ap.parse_args()

    fails, oks = [], []

    data = json.load(open(args.signed_file))
    verdict = data.get("verdict")
    att = data.get("attestation")
    if not verdict or not att:
        fails.append("file is not a signed verdict container (need verdict + attestation)")
        report(fails, oks)
        sys.exit(1)

    # 1. integrity
    blob, digest = canonical_sha256(verdict)
    if digest == att.get("verdict_sha256"):
        oks.append(f"verdict hash matches attestation ({digest[:16]}…)")
    else:
        fails.append(f"verdict hash MISMATCH — verdict was modified after signing")

    # 2. authenticity
    try:
        recovered = Account.recover_message(encode_defunct(blob), signature=att["signature"])
        if recovered.lower() == att.get("judge_address", "").lower():
            oks.append(f"signature recovers the attested judge {recovered}")
        else:
            fails.append(f"signature recovers {recovered}, attestation claims {att.get('judge_address')}")
    except Exception as e:
        fails.append(f"signature does not recover: {e}")
        judge_addr = att.get("judge_address", "").lower()

    # 3. enrollment + scope
    roster = yaml.safe_load(open(args.roster)) or {}
    judges = {j["address"].lower(): j for j in roster.get("judges", []) if j.get("address")}
    judge_addr = att.get("judge_address", "").lower()
    entry = judges.get(judge_addr)
    if not entry:
        fails.append(f"judge {judge_addr} is NOT enrolled in the roster")
    else:
        oks.append(f"judge enrolled: {entry.get('name')} (scope: {entry.get('scope')}, kind: {entry.get('kind')})")
        allowed = SCOPE_RULES.get(verdict.get("result"), set())
        if entry.get("scope") in allowed:
            oks.append(f"scope '{entry.get('scope')}' covers result '{verdict.get('result')}'")
        else:
            fails.append(f"scope '{entry.get('scope')}' does NOT cover result '{verdict.get('result')}' (needs one of {sorted(allowed)})")

    report(fails, oks)
    sys.exit(1 if fails else 0)


def report(fails, oks):
    print()
    for line in oks:
        print(f"  PASS  {line}")
    for line in fails:
        print(f"  FAIL  {line}")
    print()
    if fails:
        print("  RESULT: VERDICT INVALID — do not execute payouts/slashes from this file.")
    else:
        print("  RESULT: VERDICT VALID — authentic, enrolled, in-scope.")


if __name__ == "__main__":
    main()
