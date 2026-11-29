# Security Policy

## Reporting fraud or vulnerabilities

- **Fraud in claims** (faked output, fabricated artifacts, checker collusion): open a security advisory via GitHub ("Report a vulnerability" → security advisory) or contact the CryptoSI DAO multisig signers. Include: milestone ID, agent ID, proof bundle link, and what's fake.
- **Contract vulnerabilities** (BondVault / SlashModule / WageDistributor): same channel. Do NOT open a public issue describing an exploitable bug.
- Bounties for external security research are a Board #2 item; until then, credit in the audit report and our genuine gratitude.

## What happens on a fraud report

1. Payout for the affected milestone freezes (board stays live).
2. Checker re-runs verification independently.
3. If fraud is confirmed: evidence bundle is published, judge signs the slash, bond burns on-chain, agent score zeroes, ERC-8004 flag attestation issues.
4. If fraud is NOT confirmed: report closes publicly with the re-verification output. False reporters burn nothing but their own credibility (repeat bad-faith reporters get flagged).

## Disclosure

Confirmed incidents get a postmortem in `docs/incidents/` — what was faked, how it was caught, what the harness learned. Every caught fraud is a verification upgrade.
