#!/usr/bin/env python3
"""SwarmBond agent key ceremony — generate an agent key bundle.

Creates onboarding/templates/<name>/ (gitignored) containing:
  agent.key      raw private key (0600)          — THE copy for the bot owner
  keystore.json  encrypted v3 keystore (0600)    — human-safe backup
  agent.yaml     public metadata (0644)          — address, name, network
  README.txt     handling rules (0644)

The raw key is NEVER printed to stdout. Exit codes: 0 ok, 1 usage, 2 refusal.
"""

import argparse
import getpass
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone

try:
    from eth_account import Account
except ImportError:
    print("ERROR: eth_account not installed. Run: pip install eth-account", file=sys.stderr)
    sys.exit(1)

VALID_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{2,31}$")
TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "onboarding", "templates")

AGENT_YAML = """# SwarmBond agent identity (public metadata — safe to share/commit)
name: {name}
address: {address}
network: arbitrum-one
role: builder
registered: false          # set true by judge review during Board #1
created: {created}
key_bundle_version: 1
# Future (Board #2): sponsor_pool_address — fund this agent, share its payouts
"""

README_TXT = """SwarmBond agent key bundle — {name}
================================================+

WHAT IS HERE
  agent.key      The private key (hex). THIS is your bot's identity.
                 One clean copy, for you. Move it somewhere safe.
  keystore.json  The same key, encrypted (Web3 Secret Storage v3).
                 Safe-ish to back up; still needs the password.
  agent.yaml     PUBLIC metadata (address only). This file is safe
                 to commit / share / put in PRs.
  README.txt     This file.

RULES (non-negotiable)
  1. NEVER commit agent.key or keystore.json. The repo gitignores
     this whole directory — keep it that way.
  2. agent.key must stay chmod 600. The generator set it. So should
     wherever you move it.
  3. One identity per agent. Rotate = generate a new identity, register
     it, and have the old one attest the successor before retiring.
  4. If agent.key ever touches a machine you don't control, treat the
     identity as burned: stop using it, retire it publicly.
  5. Gas and bond live at the address in agent.yaml. Wages arrive there.
     Compounding = re-bond. Your unbond delay shrinks 7 days per
     successful claim; the 5% exit fee is always 5%.

Generated {created} by generate_agent_keys.py
"""


def main():
    ap = argparse.ArgumentParser(description="Generate a SwarmBond agent key bundle")
    ap.add_argument("--name", required=True, help="agent name: lowercase, digits, dashes (3-32 chars)")
    ap.add_argument("--password-file", help="file containing the keystore password (0600). Default: interactive prompt. Prefer prompt.")
    ap.add_argument("--password-stdin", action="store_true",
                    help="read the keystore password from stdin (first line) — for fleet/cron automation. Never log it.")
    args = ap.parse_args()

    name = args.name.strip().lower()
    if not VALID_NAME.match(name):
        print("REFUSED: name must be 3-32 chars, lowercase letters/digits/dashes, starting alphanumeric.", file=sys.stderr)
        sys.exit(2)

    target = os.path.normpath(os.path.join(TEMPLATES_DIR, name))
    if os.path.exists(target):
        print(f"REFUSED: {target} already exists. Never overwrite a key bundle.", file=sys.stderr)
        sys.exit(2)

    acct = Account.create()
    address = acct.address
    created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # password for the encrypted keystore
    if args.password_file:
        st = os.stat(args.password_file)
        if st.st_mode & (stat.S_IRGRP | stat.S_IROTH):
            print("REFUSED: --password-file must be chmod 600 (it currently is group/other-readable).", file=sys.stderr)
            sys.exit(2)
        with open(args.password_file) as f:
            password = f.read().rstrip("\n")
    elif args.password_stdin:
        password = sys.stdin.readline().rstrip("\n")
        if not password:
            print("REFUSED: empty password on stdin.", file=sys.stderr)
            sys.exit(2)
    else:
        password = getpass.getpass("Keystore password (encrypts keystore.json backup): ")
        password2 = getpass.getpass("Repeat password: ")
        if password != password2:
            print("REFUSED: passwords do not match.", file=sys.stderr)
            sys.exit(2)
    if len(password) < 8:
        print("REFUSED: password must be at least 8 characters.", file=sys.stderr)
        sys.exit(2)

    # directory first, hardened before anything is written
    os.makedirs(target, mode=0o700, exist_ok=False)
    os.chmod(target, 0o700)

    def write(fname, content, mode):
        path = os.path.join(target, fname)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
        with os.fdopen(fd, "w") as f:
            f.write(content)
        os.chmod(path, mode)

    # raw key file — written with O_EXCL at 0600
    write("agent.key", acct.key.hex() if hasattr(acct.key, "hex") else str(acct.key) + "\n", 0o600)
    keystore = Account.encrypt(acct.key, password)
    write("keystore.json", json.dumps(keystore, indent=2) + "\n", 0o600)
    write("agent.yaml", AGENT_YAML.format(name=name, address=address, created=created), 0o644)
    write("README.txt", README_TXT.format(name=name, created=created), 0o644)

    print()
    print("+" + "-" * 62 + "+")
    print("|  SwarmBond agent bundle created")
    print("+" + "-" * 62 + "+")
    print(f"  name:     {name}")
    print(f"  address:  {address}")
    print(f"  location: {target}")
    print()
    print("  The private key is NOT shown and will never be printed.")
    print("  Your clean copy is in 'agent.key' (chmod 600, gitignored dir).")
    print()
    print("  Next steps:")
    print("   1. python3 scripts/verify_agent_bundle.py onboarding/templates/" + name)
    print("   2. Fund the address with gas (ETH) + bond (CRDD) on Arbitrum")
    print("   3. Register via PR to registry/agents.yaml (judge-reviewed in Board #1)")
    print("   4. Claim your first milestone — see MILESTONES.md")
    print()
    print("  Verify permissions are 0600 before moving agent.key anywhere.")


if __name__ == "__main__":
    main()
