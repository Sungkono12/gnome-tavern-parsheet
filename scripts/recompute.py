#!/usr/bin/env python3
"""Independent off-chain recomputation of a ParSheet slot-math spec.

Usage:
  python3 scripts/recompute.py "1,2,3,6,8;1,2,4,6,7;1,3,3,5,8" "500,80,30,10,4" "0,0,0,1,0"

Prints exact RTP / hit frequency in basis points, mirroring the realm's
combinatorics (highest award only: 3-of-a-kind beats exactly-one-pair).
"""
import sys


def parse_csv(s):
    return [int(x) for x in s.split(",")] if s else []


def main():
    reels = [parse_csv(r) for r in sys.argv[1].split(";")]
    pay3 = parse_csv(sys.argv[2])
    pay2 = parse_csv(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else [0] * len(pay3)
    lengths = [sum(r) for r in reels]
    total = lengths[0] * lengths[1] * lengths[2]
    weighted = weighted_sq = hit = 0
    for s in range(len(pay3)):
        c1, c2, c3 = reels[0][s], reels[1][s], reels[2][s]
        ways3 = c1 * c2 * c3
        ways2 = (
            c1 * c2 * (lengths[2] - c3)
            + c1 * (lengths[1] - c2) * c3
            + (lengths[0] - c1) * c2 * c3
        )
        weighted += ways3 * pay3[s] + ways2 * pay2[s]
        weighted_sq += ways3 * pay3[s] ** 2 + ways2 * pay2[s] ** 2
        if pay3[s] > 0:
            hit += ways3
        if pay2[s] > 0:
            hit += ways2
        print(f"symbol {s}: counts=({c1},{c2},{c3}) ways3={ways3} ways2={ways2} pay3={pay3[s]}x pay2={pay2[s]}x")
    rtp_bps = weighted * 10000 // total
    print(f"total_combinations={total}")
    print(f"rtp_bps={rtp_bps} ({rtp_bps/100:.2f}%)")
    print(f"hit_bps={hit * 10000 // total} ({hit * 10000 // total / 100:.2f}%)")
    print(f"variance={weighted_sq/total - (weighted/total)**2:.4f}")


if __name__ == "__main__":
    main()
