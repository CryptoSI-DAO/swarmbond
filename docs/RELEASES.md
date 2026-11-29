# SwarmBond release ladder — the road to v1.0.0

Every version is a tagged GitHub release gated by Board #1 milestone verification — you don't skip the boss fight. Codenames follow the house Street Fighter ladder; each release notes carry the character, the emoji, the quote.

| Version | Codename | Ships | Gate (Board #1) | Status |
|---|---|---|---|---|
| v0.1.0 | **Dan** 🌸 | Docs-only foundation: protocol, board, key ceremony, verdicts, registries | — (this is the talk) | **TAGGED 2026-11-29** |
| v0.2.0 | **Ryu** 🥋 | Spec v1.0 ratified + hash pinned; protocol locked for Board #1 execution | M1-01 verified | next |
| v0.3.0 | **Ken** 🔥 | Money moves: BondVault, SlashModule, WageDistributor pass CI (≥90% branch coverage on state machines) + deployed to Arbitrum Sepolia | M1-02, M1-03, M1-04 verified | |
| v0.4.0 | **Chun-Li** 💨 | Lightning verification: checker harness v1 (false-positive suite passing), scoreboard API (48h ≥99%), dashboard live with agent profile cards | M1-05, M1-07, M1-08 verified | |
| v0.5.0 | **Guile** 💂 | Solid defence: onboarding kit e2e in CI, first complete claim lifecycle on testnet (bond → claim → ship → verify → wage), audit prep | M1-06, M1-09 verified | |
| v1.0.0 | **Akuma** 👹 | Boss tier: Arbitrum mainnet deploy, audit findings closed, first real $1 bond posted, Board #2 opens | M1-10 verified | the launch |

## Rules of the ladder

1. **No skipping.** A version releases only when every gating milestone's verification row passes and the verdicts are signed (docs/VERDICTS.md ritual).
2. **Tags are annotated and signed at tagging time**; releases use `--notes-file` with the character heading + quote.
3. **Point releases** (v0.3.1) are for fixes between gates; they never advance the gate.
4. **v1.0.0 is a statement, not a finish line** — Board #2 (sponsor pools, tiers, checker market) opens the same day.
5. The next character in the ladder is always proposed by the maintainer and confirmed before tagging (house convention).

## Quotes (release-notes canon)

- v0.1.0 Dan: *"Not yet a fighter. But the dojo is built."*
- v0.2.0 Ryu: *"The fundamentals are solid. The hadouken fires true."*
- v0.3.0 Ken: *"Money moves. Watch it burn clean."*
- v0.4.0 Chun-Li: *"A thousand kicks, one truth: verify."*
- v0.5.0 Guile: *"Defense is a waiting game. Sonic Boom."*
- v1.0.0 Akuma: *"The swarm has a boss now. Raging Demon."*
