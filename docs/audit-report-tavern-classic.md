# Independent audit report — Tavern Classic (ParSheet game #1)

- Realm: `gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet`
- Game: #1 "Tavern Classic"
- Verdict: **match**
- Method: independent off-chain recomputation with `scripts/recompute.py`
  in this repository (no shared code with the realm), cross-checked
  against the realm's `ComputeMathPreview`.

## Spec under audit

- Reels (symbol counts per reel): `1,2,3,6,8;1,2,4,6,7;1,3,3,5,8`
  (3 reels, 20 stops each, 5 symbols, 8000 combinations)
- Paytable 3-of-a-kind (x bet): `500,80,30,10,4`
- Paytable exactly-one-pair (x bet): `0,0,0,1,0`
- Claimed RTP: 93.90% (9390 bps)

## Recomputation

| symbol | counts | ways 3oak | ways pair | pay 3oak | pay pair |
|---|---|---|---|---|---|
| 0 | 1,1,1 | 1 | 57 | 500x | 0x |
| 1 | 2,2,3 | 12 | 284 | 80x | 0x |
| 2 | 3,4,3 | 36 | 552 | 30x | 0x |
| 3 | 6,6,5 | 180 | 1380 | 10x | 1x |
| 4 | 8,7,8 | 448 | 2176 | 4x | 0x |

- Expected payout per 1-unit bet: 7512 / 8000 = 0.9390 → **RTP 9390 bps**
- Hit ways: 2057 / 8000 → **hit frequency 2571 bps (25.71%)**
- Variance of payout multiple: 47.3368
- Max payout: 500x

## Conclusion

Computed RTP (9390 bps) equals the claimed RTP (9390 bps). The realm's
VERIFIED flag for game #1 is correct. Verdict: **match**.
