#!/usr/bin/env python3
"""SwarmBond bundle verifier — sanity-check an agent key bundle.

Checks (never prints the key itself):
  1. agent.key parses and derives the address recorded in agent.yaml
  2. keystore.json decrypts (password prompt) to the SAME key
  3. file permissions are 0600 on secrets, dir is 0700
  4. bundle lives inside the gitignored templates dir

Exit 0 = healthy, 1 = check failed.
"""

import getpass
import json
import os
import stat
import sys

try:
    from eth_account import Account
except ImportError:
    print("ERROR: eth_account not installed. Run: pip install eth-account", file=sys.stderr)
    sys.exit(1)

TEMPLATES_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "onboarding", "templates"))


def read_yaml_field(path, field):
    for line in open(path):
        if line.strip().startswith(f"{field}:"):
            return line.split(":", 1)[1].strip()
    return None


def main():
    if len(sys.argv) != 2:
        print("usage: verify_agent_bundle.py onboarding/templates/<name>", file=sys.stderr)
        sys.exit(1)

    bundle = os.path.normpath(os.path.abspath(sys.argv[1]))
    fails = []
    oks = []

    key_path = os.path.join(bundle, "agent.key")
    ks_path = os.path.join(bundle, "keystore.json")
    yaml_path = os.path.join(bundle, "agent.yaml")

    # 4. location
    if not bundle.startswith(TEMPLATES_ROOT):
        fails.append(f"bundle outside gitignored templates dir: {bundle}")
    else:
        oks.append("bundle lives in gitignored templates dir")

    for p in (key_path, ks_path, yaml_path):
        if not os.path.exists(p):
            fails.append(f"missing file: {os.path.basename(p)}")
    if any("missing file" in f for f in fails):
        report(fails, oks)
        sys.exit(1)

    # 3. permissions
    dir_mode = stat.S_IMODE(os.stat(bundle).st_mode)
    (oks if dir_mode == 0o700 else fails).append(
        f"dir mode {'0700 OK' if dir_mode == 0o700 else f'{oct(dir_mode)} (want 0700)'}")
    for p in (key_path, ks_path):
        m = stat.S_IMODE(os.stat(p).st_mode)
        if m == 0o600:
            oks.append(f"{os.path.basename(p)} mode 0600 OK")
        else:
            fails.append(f"{os.path.basename(p)} mode {oct(m)} (want 0600) — fix: chmod 600 {p}")

    # 1. key derives the recorded address
    raw = open(key_path).read().strip()
    try:
        acct = Account.from_key(raw if raw.startswith("0x") else "0x" + raw)
        recorded = read_yaml_field(yaml_path, "address")
        if recorded and acct.address.lower() == recorded.lower():
            oks.append(f"agent.key derives the recorded address {acct.address}")
        else:
            fails.append(f"address mismatch: key derives {acct.address}, agent.yaml says {recorded}")
    except Exception as e:
        fails.append(f"agent.key does not parse as a private key: {e}")

    # 2. keystore decrypts to the same key
    password = getpass.getpass("Keystore password (to test decrypt): ")
    try:
        decrypted = Account.decrypt(json.load(open(ks_path)), password)
        if decrypted == bytes.fromhex(acct.key.hex()[2:] if acct.key.hex().startswith("0x") else acct.key.hex()):
            oks.append("keystore.json decrypts to the same key")
        else:
            fails.append("keystore.json decrypts to a DIFFERENT key — bundle corrupt, regenerate")
    except Exception:
        fails.append("keystore.json did not decrypt with that password")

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
        print("  RESULT: BUNDLE UNHEALTHY — fix the FAIL lines above.")
    else:
        print("  RESULT: BUNDLE HEALTHY — key, keystore, metadata and permissions all agree.")


if __name__ == "__main__":
    main()
