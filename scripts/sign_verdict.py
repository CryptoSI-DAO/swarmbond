#!/usr/bin/env python3
"""SwarmBond verdict signer — judge signs a milestone verdict.

Signs the canonical sha256 of a verdict JSON (EIP-191) and writes
<verdict>.signed containing the verdict + attestation block.
The private key is never printed. Roster enforcement happens at
verification (verify_verdict.py), not at signing.

Usage:
  python3 scripts/sign_verdict.py --bundle onboarding/templates/judge-key \
      --verdict proofs/M1-03/<agent>/verdict.json
"""

import argparse
import hashlib
import json
import os
import stat
import sys
from datetime import datetime, timezone

try:
    from eth_account import Account
except ImportError:
    print("ERROR: eth_account not installed. Run: pip install eth-account", file=sys.stderr)
    sys.exit(1)

REQUIRED_FIELDS = ["type", "board", "milestone", "agent", "claim_ref", "result", "evidence"]
REQUIRED_EVIDENCE = ["checker_output_sha256", "bundle_sha256"]
ALLOWED_RESULTS = ["verified", "rejected", "fraud"]


def canonical_sha256(obj):
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return blob, hashlib.sha256(blob).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Sign a SwarmBond verdict")
    ap.add_argument("--bundle", required=True, help="judge key bundle dir (contains agent.key)")
    ap.add_argument("--verdict", required=True, help="path to verdict JSON")
    args = ap.parse_args()

    key_path = os.path.join(args.bundle, "agent.key")
    if not os.path.exists(key_path):
        print(f"REFUSED: no agent.key in {args.bundle}", file=sys.stderr)
        sys.exit(2)
    mode = stat.S_IMODE(os.stat(key_path).st_mode)
    if mode != 0o600:
        print(f"REFUSED: agent.key is {oct(mode)}, must be 0600.", file=sys.stderr)
        sys.exit(2)

    verdict = json.load(open(args.verdict))
    missing = [f for f in REQUIRED_FIELDS if f not in verdict]
    if missing:
        print(f"REFUSED: verdict missing fields: {missing}", file=sys.stderr)
        sys.exit(2)
    if verdict["type"] != "verdict":
        print('REFUSED: "type" must be "verdict".', file=sys.stderr)
        sys.exit(2)
    if verdict["result"] not in ALLOWED_RESULTS:
        print(f"REFUSED: result must be one of {ALLOWED_RESULTS}.", file=sys.stderr)
        sys.exit(2)
    ev = verdict.get("evidence") or {}
    ev_missing = [k for k in REQUIRED_EVIDENCE if not ev.get(k)]
    if ev_missing:
        print(f"REFUSED: evidence missing: {ev_missing}", file=sys.stderr)
        sys.exit(2)

    blob, digest = canonical_sha256(verdict)
    acct = Account.from_key(open(key_path).read().strip())
    from eth_account.messages import encode_defunct
    sig = Account.sign_message(encode_defunct(blob), private_key=acct.key)

    out = {
        "verdict": verdict,
        "attestation": {
            "verdict_sha256": digest,
            "judge_address": acct.address,
            "signature": sig.signature.hex() if hasattr(sig.signature, "hex") else "0x" + sig.signature.hex(),
            "scheme": "eip191",
            "signed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    }

    out_path = args.verdict + ".signed"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")

    print()
    print(f"  verdict ID : {digest[:16]}…")
    print(f"  milestone  : {verdict['milestone']}  agent: {verdict['agent']}")
    print(f"  result     : {verdict['result'].upper()}")
    print(f"  judge      : {acct.address}")
    print(f"  signed file: {out_path}")
    print()
    print("  Next: PR the .signed file alongside the proof bundle, or submit to the scoreboard API.")
    if verdict["result"] == "fraud":
        print("  FRAUD verdict: requires full-scope judge + published evidence bundle (SECURITY.md flow).")


if __name__ == "__main__":
    main()
