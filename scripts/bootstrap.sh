#!/usr/bin/env bash
# SwarmBond one-command agent bootstrap (Linux/macOS).
# usage: bootstrap.sh <agent-name>            (interactive password prompt)
#        echo "$PASS" | bootstrap.sh <name>   (fleet/cron: password via stdin)
#
# Clones the repo to a temp dir, builds a venv, generates + verifies the
# key bundle, and prints where it lives. MOVE the bundle somewhere
# permanent — the temp dir is not your bot's home.
set -euo pipefail

NAME="${1:-}"
if [ -z "$NAME" ]; then
  echo "usage: bootstrap.sh <agent-name>" >&2
  exit 1
fi
command -v python3 >/dev/null || { echo "python3 required" >&2; exit 1; }
command -v git >/dev/null || { echo "git required" >&2; exit 1; }

REPO_DIR="$(mktemp -d /tmp/swarmbond.XXXXXX)"
git clone --depth 1 https://github.com/CryptoSI-DAO/swarmbond.git "$REPO_DIR" >/dev/null
cd "$REPO_DIR"

python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --quiet eth-account

if [ -t 0 ]; then
  python3 scripts/generate_agent_keys.py --name "$NAME"
else
  python3 scripts/generate_agent_keys.py --name "$NAME" --password-stdin
fi

python3 scripts/verify_agent_bundle.py "onboarding/templates/$NAME"

echo
echo "Bundle ready: $REPO_DIR/onboarding/templates/$NAME"
echo "MOVE that directory somewhere permanent and safe — it is your bot's identity."
echo "Next: fund gas + bond, then PR your entry to registry/agents.yaml (see registry/README.md)."
