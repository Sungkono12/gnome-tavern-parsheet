# ParSheet — Slot Math Registry & Audit Escrow on Gno.land

**"96% RTP!" — says who?** Slot games are sold on a claimed return-to-player
that nobody can check, because the reel strips and paytable stay secret.
ParSheet flips that: a publisher registers a game's **full math spec**
on-chain, and the realm itself **recomputes the exact RTP, hit frequency,
max payout and variance** from the combinatorics. If the claim disagrees
with the math by more than 0.50 percentage points, the entry is flagged
**MISMATCH** in public. Entries are immutable — corrections are new
versions linked to their parent, so history cannot be rewritten.

Then anyone can **escrow ugnot as an audit bounty** for a registered game.
An independent auditor submits a verdict (`match` / `mismatch` / `unsafe`)
with a report URI + SHA-256 hash; the funder approves payment, or stays
silent and the auditor claims after a 7-day review window. Nobody audits
in time → the funder refunds.

Built for the **Gnome Tavern Hackathon** (DoraHacks × Gno.land, deadline
18 Dec 2026 01:00 UTC / 08:00 WIB).

## Live on Onyx testnet

- **Realm:** `gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet`
- **Board:** https://onyx.testnets.gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet
- **Network:** Onyx (`onyx-1`), RPC `https://rpc.onyx.testnets.gno.land:443`
- **Deploy tx:** height 1850531, hash `uoFb8p5jTGiHr9+v0Ax5Mf89MbU2goFW1O0+w+OspPo=`
  (GPAS package check: **passed**, enabled automatically)
- **Demo video:** `demo/parsheet-demo.mp4` in this repo

### Seeded live state (verify it yourself)

| # | Entry | Result |
|---|---|---|
| Game 1 | Tavern Classic, claimed 93.90% | computed **93.90% → VERIFIED**, hit 25.71%, max 500x, 1 attestation |
| Game 2 | Inflated Claim Demo, claimed 96.00% | computed **77.30% → MISMATCH** |
| Escrow 1 | 2 GNOT audit bounty on game 1 | auditor verdict `match`, **paid** (full cycle on-chain) |
| Escrow 2 | 1 GNOT audit bounty on game 2 | **open** — audit the flagged game and claim it |

The realm's balance is exactly the open escrow: `1000000ugnot`.

## How the math works

Spec encoding (plain strings, easy to pass via `gnokey -args`):

- `reels`: per-reel symbol counts, reels separated by `;`
  e.g. `1,2,3,6,8;1,2,4,6,7;1,3,3,5,8` — 3 reels × 20 stops, 5 symbols
- `pay3`: 3-of-a-kind payout multiples per symbol, e.g. `500,80,30,10,4`
- `pay2`: exactly-one-pair payout multiples, e.g. `0,0,0,1,0` (or `""`)

For each symbol, `ways3 = c1·c2·c3` and `ways2` counts the three ways to
land exactly one pair. Every outcome is counted once, under its highest
award. RTP = Σ ways·payout / total combinations — exact integer math, no
simulation, no floating point. The example above: **9390 bps RTP,
2571 bps hit frequency, 8000 combinations, variance 47.3368**.

Independent off-chain check (no shared code with the realm):

```bash
python3 scripts/recompute.py "1,2,3,6,8;1,2,4,6,7;1,3,3,5,8" "500,80,30,10,4" "0,0,0,1,0"
# rtp_bps=9390 (93.90%)  hit_bps=2571 (25.71%)
```

## Realm API

| Function | Who | What |
|---|---|---|
| `RegisterGame(name, reels, pay3, pay2, claimedRTPBps, parentID)` | publisher | publish spec; returns id, computed RTP bps, verified flag |
| `ComputeMathPreview(reels, pay3, pay2)` | anyone (read) | exact RTP/hit/combinations without storing |
| `Attest(gameID, agree, noteHash)` | anyone but publisher | one public attestation per address |
| `FundAudit(gameID, deadlineUnix)` + `-send <amt>ugnot` | anyone | escrow an audit bounty |
| `SubmitAudit(escrowID, verdict, reportURI, reportHash)` | independent auditor | claim escrow with a verdict |
| `ApproveAudit(escrowID)` | funder | release payment to auditor |
| `ClaimAfterReview(escrowID)` | auditor | collect after 7 silent days |
| `RefundAudit(escrowID)` | funder | refund if deadline passed unaudited |
| `GameCount` / `EscrowCount` / `GetGame` / `GetEscrow` | anyone (read) | summaries |

Render paths: `` (board), `game/<id>`, `escrow/<id>`, `help`.

Try it read-only right now:

```bash
gnokey query vm/qrender \
  -data 'gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet:' \
  -remote https://rpc.onyx.testnets.gno.land:443

gnokey query vm/qeval \
  -data 'gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet.ComputeMathPreview("1,2,3,6,8;1,2,4,6,7;1,3,3,5,8","500,80,30,10,4","0,0,0,1,0")' \
  -remote https://rpc.onyx.testnets.gno.land:443
# (9390 int64) (2571 int64) (8000 int64)
```

## Security & bounds

- **Payment safety:** `FundAudit` requires a direct user call
  (`cur.Previous().IsUserCall()`) before trusting `unsafe.OriginSend()`,
  so an intermediate realm cannot fake the payment envelope.
- **Escrow safety:** status is settled *before* `SendCoins`
  (effects-before-interaction); an escrow can never pay twice. Auditor
  must differ from both funder and publisher. Deadlines bounded
  1h–90d; review window 7 days; minimum bounty 1000ugnot.
- **Overflow/DoS bounds:** 2–12 symbols, reel length 5–64 stops, payouts
  ≤100000x — worst-case intermediate values stay far inside int64, and
  computation is O(symbols), not O(combinations).
- **Render safety:** every user-supplied string is charset-validated at
  write time (names, report URIs, hashes), so markdown injection through
  the board is not possible.
- **No external dependencies:** the realm imports only the Gno standard
  library — nothing to trust beyond the chain itself.

## Run the tests

Requires the Gno toolchain v1.8.1. Note: the precompiled binaries bake in
a `GNOROOT` from the build machine; if `gno test` cannot find the stdlibs,
clone the matching source and point `GNOROOT` at it:

```bash
curl -fsSL https://raw.githubusercontent.com/gnolang/gno/master/misc/install.sh | sh
export PATH="$HOME/.gno/bin:$PATH"
git clone --depth 1 --branch v1.8.1 https://github.com/gnolang/gno.git /tmp/gno-src
export GNOROOT=/tmp/gno-src

cd realm
gno fmt -w .
gno lint .        # 0 issues
gno test -v .     # 8/8 PASS
```

Tests cover exact math (hand-checked 9390/2571 bps), verified vs mismatch
flagging, version ownership, bad-spec rejection, attestation rules, and
the full escrow lifecycle: approve-pays, claim-after-silence,
refund-after-deadline, and bad-payment rejection.

## Deploy your own

```bash
gnokey add mykey                       # note the g1... address
# fund it: https://faucet.gno.land (pick Onyx) — or the agent faucet:
#   curl -X POST https://faucet-agent.onyx.testnets.gno.land/fund \
#     -H 'Content-Type: application/json' \
#     -d '{"address":"<g1...>","chain_id":"onyx-1"}'
# set module = "gno.land/r/<g1...>/parsheet" in realm/gnomod.toml, then:
gnokey maketx addpkg \
  -pkgpath "gno.land/r/<g1...>/parsheet" -pkgdir ./realm \
  -gas-fee 50000ugnot -gas-wanted 45000000 -max-deposit 10000000ugnot \
  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 mykey
# wait a few seconds for GPAS to enable the package, then seed demo data:
REMOTE=https://rpc.onyx.testnets.gno.land:443 bash scripts/seed.sh
```

`scripts/seed.sh` reproduces the exact live demo state above (two games,
one completed audit cycle, one open bounty); adjust the package path and
auditor address at the top for your own deployment.

## Repository layout

```
realm/            the Gno realm (parsheet.gno, tests, gnomod.toml, README)
scripts/          seed.sh (live demo), recompute.py (independent math check)
docs/             audit report for game #1 (hash anchored on-chain)
demo/             demo video
SUBMISSION.md     DoraHacks submission text
```

## Roadmap (retention)

- 5-reel / multi-payline specs and wild/scatter symbols in the math model
- Volatility classes and confidence intervals for finite-session play
- Auditor reputation from settled escrows; dispute window with publisher response
- Mainnet deployment once the model covers production slot math

MIT licensed. Testnet GNOT has no real-world value; ParSheet is a
transparency tool, not a gambling product — it publishes and verifies
math, it does not take bets.
