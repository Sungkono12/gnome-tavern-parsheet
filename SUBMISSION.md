# DoraHacks submission — Gnome Tavern Hackathon

**Project name:** ParSheet — Slot Math Registry & Audit Escrow

**Tagline:** "96% RTP!" — says who? Publish a slot game's full math spec
on Gno.land; the realm recomputes the exact RTP on-chain and flags claims
that don't match. Escrow ugnot audit bounties for independent verification.

**Live realm (Onyx testnet):**
https://onyx.testnets.gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet
(`gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet`, chain `onyx-1`)

**Repository:** https://github.com/Sungkono12/gnome-tavern-parsheet

**Demo video:** `demo/parsheet-demo.mp4` in the repository
(also attached/uploaded with this submission — see note at bottom).

## What it does

Slot games are sold on a claimed RTP nobody can verify, because reel
strips and paytables are secret. ParSheet is a public, immutable registry
where a publisher posts the complete math spec of a 3-reel slot game
(per-reel symbol counts + paytables). The realm enumerates the exact
combinatorics on-chain — no simulation, no floating point — and publishes
RTP, hit frequency, max payout and variance next to the claim. Claims off
by more than 0.50 percentage points are flagged **MISMATCH** forever;
corrections are new versions linked to their parent.

On top of the registry sits a real **audit escrow**: anyone escrows ugnot
as a bounty for a game; an independent auditor (never the funder or
publisher) submits a verdict with a report URI + SHA-256 hash; the funder
approves payment, or the auditor claims after a 7-day silent review
window; unaudited bounties refund after the deadline. One-per-address
public attestations let third parties record that they recomputed a game.

## Proof it's live (seeded state, verify on the board)

- Game #1 "Tavern Classic": claimed 93.90%, computed **93.90% → VERIFIED**
  (hit 25.71%, max 500x), 1 attestation.
- Game #2 "Inflated Claim Demo": claimed 96.00%, computed **77.30% →
  MISMATCH** — the flag working as intended.
- Escrow #1: 2 GNOT bounty → auditor verdict `match` (report hash anchored
  on-chain) → **paid**. Full escrow cycle executed on testnet.
- Escrow #2: 1 GNOT bounty on the flagged game — **still open** for any
  auditor. Realm balance is exactly that escrow (`1000000ugnot`).
- Deploy tx height 1850531, hash
  `uoFb8p5jTGiHr9+v0Ax5Mf89MbU2goFW1O0+w+OspPo=`; GPAS check passed.
- `ComputeMathPreview` answers live via `vm/qeval`: `(9390, 2571, 8000)`.

## Technical highlights

- Pure Gno realm, **standard library only** — zero external dependencies.
- Exact integer combinatorics, O(symbols) not O(combinations); input
  bounds (2–12 symbols, 5–64 stops/reel, ≤100000x payouts) keep every
  intermediate far inside int64 and gas predictable (~6.3M gas to register).
- Payment safety: `IsUserCall()` guard before trusting `OriginSend()`;
  escrow settles state before `SendCoins` (no double-pay); auditor
  independence enforced; charset-validated strings keep Render
  markdown-injection-proof.
- 8/8 `gno test` PASS, `gno lint` clean, CI on GitHub Actions.
  Independent Python recomputation (`scripts/recompute.py`) cross-checks
  the realm's math with no shared code.
- Reproducible: `scripts/seed.sh` recreates the entire live demo state.

## Why it matters / retention plan

RTP transparency is a real consumer-protection gap in online gaming, and
Gno.land's readable on-chain source makes it the natural home for a
public math registry: the verifier code itself is auditable by anyone.
Next steps if retained: 5-reel/multi-payline + wild/scatter math model,
volatility classes, auditor reputation from settled escrows, dispute
window, and mainnet deployment.

ParSheet publishes and verifies math — it does not take bets. Testnet
GNOT only; no real funds involved.

---

### Submission checklist (for the submitter)

- [ ] DoraHacks: https://dorahacks.io/hackathon/gnome-tavern — create BUIDL
      before **18 Dec 2026 08:00 WIB** (01:00 UTC)
- [ ] Paste project name/tagline/description above
- [ ] Links: live realm URL + GitHub repo URL
- [ ] Demo video: upload `demo/parsheet-demo.mp4` (or link the repo copy)
- [ ] Team/payout wallet: fill in DoraHacks profile; winners complete KYC
      by 22 Dec, payout 23–24 Dec in GNOT
