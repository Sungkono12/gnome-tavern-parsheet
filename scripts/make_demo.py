#!/usr/bin/env python3
"""Generate demo/parsheet-demo.mp4: captioned slides with the real
on-chain numbers from the live Onyx deployment. Requires Pillow + ffmpeg.
"""
import os
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (18, 16, 28)
FG = (240, 235, 220)
ACCENT = (255, 190, 60)
GREEN = (90, 220, 140)
RED = (255, 100, 100)
MUTED = (170, 165, 190)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
TITLE = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 54)
HEAD = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 40)
BODY = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 30)
MONO = ImageFont.truetype(f"{FONT_DIR}/DejaVuSansMono.ttf", 26)
SMALL = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 24)

# (seconds, title, [(text, color, font), ...])
SLIDES = [
    (8, "ParSheet", [
        ("Slot Math Registry & Audit Escrow on Gno.land", ACCENT, HEAD),
        ("", FG, BODY),
        ('"96% RTP!" — says who?', FG, BODY),
        ("Publish the math. Let the chain recompute it.", FG, BODY),
        ("", FG, BODY),
        ("Gnome Tavern Hackathon · DoraHacks x Gno.land", MUTED, SMALL),
    ]),
    (10, "The problem", [
        ("Slot games are sold on a claimed RTP that", FG, BODY),
        ("nobody can check: reel strips and paytables", FG, BODY),
        ("stay secret, so the claim is pure marketing.", FG, BODY),
        ("", FG, BODY),
        ("ParSheet makes the math public, immutable,", FG, BODY),
        ("and machine-verified — on-chain.", ACCENT, BODY),
    ]),
    (11, "How it works", [
        ("Publisher registers the full spec:", FG, BODY),
        ("reels  1,2,3,6,8;1,2,4,6,7;1,3,3,5,8", FG, MONO),
        ("pay3   500,80,30,10,4    pay2  0,0,0,1,0", FG, MONO),
        ("", FG, BODY),
        ("The realm enumerates the exact combinatorics:", FG, BODY),
        ("RTP 93.90% · hit 25.71% · 8000 combinations", GREEN, BODY),
        ("No simulation. No floating point. Exact integers.", MUTED, SMALL),
    ]),
    (11, "Live on Onyx testnet", [
        ("#1 Tavern Classic   claimed 93.90%", FG, MONO),
        ("   computed 93.90%  ->  VERIFIED", GREEN, MONO),
        ("", FG, BODY),
        ("#2 Inflated Claim   claimed 96.00%", FG, MONO),
        ("   computed 77.30%  ->  MISMATCH", RED, MONO),
        ("", FG, BODY),
        ("Claims off by >0.50pp are flagged in public, forever.", MUTED, SMALL),
    ]),
    (11, "Audit escrow (real ugnot)", [
        ("1. Anyone escrows a bounty for a game", FG, BODY),
        ("2. Independent auditor submits a verdict", FG, BODY),
        ("   + report URI + SHA-256 hash", FG, BODY),
        ("3. Funder approves — or auditor claims", FG, BODY),
        ("   after 7 silent days", FG, BODY),
        ("4. No audit in time -> funder refunds", FG, BODY),
    ]),
    (11, "Full cycle, already executed", [
        ("Escrow #1: 2 GNOT bounty on game #1", FG, BODY),
        ("Auditor verdict: match (report hash on-chain)", FG, BODY),
        ("Funder approved -> auditor PAID", GREEN, BODY),
        ("", FG, BODY),
        ("Escrow #2: 1 GNOT on the flagged game", ACCENT, BODY),
        ("still OPEN — realm balance = exactly that escrow", FG, BODY),
    ]),
    (10, "Built to be trusted", [
        ("Pure Gno realm, standard library only", FG, BODY),
        ("IsUserCall guard before trusting OriginSend", FG, BODY),
        ("Escrow settles before SendCoins: no double-pay", FG, BODY),
        ("Bounded inputs: predictable gas, no overflow", FG, BODY),
        ("8/8 gno tests pass · lint clean · CI green", GREEN, BODY),
    ]),
    (9, "Try it yourself", [
        ("onyx.testnets.gno.land/r/", FG, MONO),
        ("g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet", ACCENT, MONO),
        ("", FG, BODY),
        ("github.com/Sungkono12/gnome-tavern-parsheet", FG, MONO),
        ("", FG, BODY),
        ("Audit the flagged game. Claim the open bounty.", GREEN, BODY),
    ]),
]


def render(idx, title, lines):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACCENT)
    d.text((70, 60), title, font=TITLE, fill=FG)
    y = 190
    for text, color, font in lines:
        for chunk in textwrap.wrap(text, 58) or [""]:
            d.text((70, y), chunk, font=font, fill=color)
            y += 46
    d.text((70, H - 60), "ParSheet · Gnome Tavern · Onyx testnet (onyx-1)",
           font=SMALL, fill=MUTED)
    path = f"/tmp/parsheet-slide-{idx}.png"
    img.save(path)
    return path


def main():
    os.makedirs("demo", exist_ok=True)
    inputs, filters = [], []
    for i, (secs, title, lines) in enumerate(SLIDES):
        png = render(i, title, lines)
        inputs += ["-loop", "1", "-t", str(secs), "-i", png]
        filters.append(f"[{i}:v]fps=30,format=yuv420p[v{i}]")
    concat = "".join(f"[v{i}]" for i in range(len(SLIDES)))
    filters.append(f"{concat}concat=n={len(SLIDES)}:v=1:a=0[outv]")
    total = sum(s for s, _, _ in SLIDES)
    cmd = ["ffmpeg", "-y", *inputs,
           "-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=stereo",
           "-filter_complex", ";".join(filters),
           "-map", "[outv]", "-map", f"{len(SLIDES)}:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-shortest", "demo/parsheet-demo.mp4"]
    subprocess.run(cmd, check=True)
    print(f"wrote demo/parsheet-demo.mp4 ({total}s)")


if __name__ == "__main__":
    main()
