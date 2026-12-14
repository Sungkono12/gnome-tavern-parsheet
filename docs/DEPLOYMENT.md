# Deployment evidence — Onyx testnet (onyx-1)

Realm: `gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet`
Board: https://onyx.testnets.gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet
Deployer: `g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw`
Auditor (demo): `g1wuqvpx6ec8mv4luxx0ducsmrdrza0l8jh0lysv`
Realm account: `g1enq5q3gt0j26yw5q34u2d5zncuufn6ah7z38k4`

Funding: 50 GNOT from the official agent faucet
(`https://faucet-agent.onyx.testnets.gno.land/fund`, the faucet service
built into gnomcp's testnet profile), tx
`2caaa67a57909be372454636a2ccb62af8c40a906be2e56f569a093a79c2a513`.
No human captcha step was needed; the human faucet at
https://faucet.gno.land is the alternative.

GPAS package approval: **passed** 2026-12-14T08:25:57Z
(https://gpas.onyx.testnets.gno.land/?path=gno.land%2Fr%2Fg1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw%2Fparsheet),
package enabled automatically seconds later.

| Height | Action | Result | Tx hash (base64) |
|---|---|---|---|
| 1850531 | `addpkg` deploy realm | OK, gas used 39,346,278 | `uoFb8p5jTGiHr9+v0Ax5Mf89MbU2goFW1O0+w+OspPo=` |
| 1850575 | RegisterGame "Tavern Classic" | id 1, RTP 9390 bps, verified=true | `1pMFRz6Ly6wCEoiJNK+zk2qjW6zIlYYY5yaUqcbP09M=` |
| 1850576 | RegisterGame "Inflated Claim Demo" | id 2, RTP 7730 bps, verified=false | `6YekZPu66EmaKAAPHK1O9fBgO5OmN1gylpMo0B89dPw=` |
| 1850577 | Send 3 GNOT to auditor key | OK | `1Bnfl9b3oPvlRH3yPAuK5vX9KTO7OnXqTlKOGnsu+jk=` |
| 1850578 | FundAudit game 1, 2 GNOT | escrow 1 open | `q3aShlJwyx7UP0Cyh7AXHkm6rJgnd9inHIoOi+w0My4=` |
| 1850579 | SubmitAudit verdict=match | escrow 1 submitted | `tQ6YIboINSVUHudOO5SzmcC8vrcryJNM/qWg72tagTc=` |
| 1850580 | Attest game 1 agree | attest +1 | `UlUirRnkvrI9j2zPykv47mVdS9InmxDS/2W+2QmK/ao=` |
| 1850581 | ApproveAudit escrow 1 | 2 GNOT paid to auditor | `TcIEOt3XY5MssMpCM+xzAlrlAznNrAKv5qB6aaR6RLE=` |
| 1850582 | FundAudit game 2, 1 GNOT | escrow 2 open | `0Is6w1Abq2F+jnocFE4ciJWFuCbW7fb+18vSJFo9ZIU=` |

Balances after seeding: deployer `40083400ugnot`, auditor `4891600ugnot`
(3 GNOT gas money + 2 GNOT escrow payout − tx costs), realm
`1000000ugnot` (exactly the still-open escrow #2).

Audit report anchored in escrow #1: `docs/audit-report-tavern-classic.md`,
SHA-256 `9643084a55693f403d5c9f9f01aa4ffadd76eafcd794a08c80fa25c06b8b44a6`.
