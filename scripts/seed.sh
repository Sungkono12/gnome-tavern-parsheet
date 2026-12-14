#!/usr/bin/env bash
# Seed the live ParSheet realm with demo data and run one full audit-escrow
# cycle on the Onyx testnet. Requires: gnokey on PATH, keys "parsheet"
# (publisher/funder, funded) and "parsheet-auditor" in the keybase.
# Optional env: REMOTE (default official Onyx RPC), PARSHEET_PASS_FILE /
# AUDITOR_PASS_FILE (files containing the key passwords; otherwise gnokey
# prompts interactively).
set -euo pipefail

PKG="gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet"
REMOTE="${REMOTE:-https://rpc.onyx.testnets.gno.land:443}"
CHAINID="onyx-1"
AUDITOR_ADDR="g1wuqvpx6ec8mv4luxx0ducsmrdrza0l8jh0lysv"
REPORT_URI="https://github.com/Sungkono12/gnome-tavern-parsheet/blob/main/docs/audit-report-tavern-classic.md"
REPORT_HASH="9643084a55693f403d5c9f9f01aa4ffadd76eafcd794a08c80fa25c06b8b44a6"
DEADLINE_14D=$(( $(date -u +%s) + 14*24*3600 ))
DEADLINE_21D=$(( $(date -u +%s) + 21*24*3600 ))

call() { # key func send_amount args...
  local key="$1" func="$2" send="$3"; shift 3
  local passfile=""
  [ "$key" = "parsheet" ] && passfile="${PARSHEET_PASS_FILE:-}"
  [ "$key" = "parsheet-auditor" ] && passfile="${AUDITOR_PASS_FILE:-}"
  local extra=()
  [ -n "$send" ] && extra+=(-send "$send")
  echo "== $func as $key =="
  if [ -n "$passfile" ]; then
    printf '%s\n' "$(cat "$passfile")" | gnokey maketx call -pkgpath "$PKG" -func "$func" \
      "${extra[@]}" "$@" -gas-fee 30000ugnot -gas-wanted 20000000 \
      -chainid "$CHAINID" -remote "$REMOTE" -insecure-password-stdin "$key"
  else
    gnokey maketx call -pkgpath "$PKG" -func "$func" \
      "${extra[@]}" "$@" -gas-fee 30000ugnot -gas-wanted 20000000 \
      -chainid "$CHAINID" -remote "$REMOTE" "$key"
  fi
}

REELS="1,2,3,6,8;1,2,4,6,7;1,3,3,5,8"

# 1) Honest game: claimed 93.90% == computed 93.90% -> VERIFIED
call parsheet RegisterGame "" -args "Tavern Classic" -args "$REELS" \
  -args "500,80,30,10,4" -args "0,0,0,1,0" -args 9390 -args 0

# 2) Inflated claim: claimed 96.00%, computed 77.30% -> MISMATCH (demo)
call parsheet RegisterGame "" -args "Inflated Claim Demo" -args "$REELS" \
  -args "400,60,25,8,3" -args "0,0,0,1,0" -args 9600 -args 0

# 3) Fund the auditor key with gas money from the publisher (3 GNOT)
echo "== send 3 GNOT to auditor =="
if [ -n "${PARSHEET_PASS_FILE:-}" ]; then
  printf '%s\n' "$(cat "$PARSHEET_PASS_FILE")" | gnokey maketx send -to "$AUDITOR_ADDR" \
    -send 3000000ugnot -gas-fee 5000ugnot -gas-wanted 2000000 \
    -chainid "$CHAINID" -remote "$REMOTE" -insecure-password-stdin parsheet
else
  gnokey maketx send -to "$AUDITOR_ADDR" -send 3000000ugnot \
    -gas-fee 5000ugnot -gas-wanted 2000000 \
    -chainid "$CHAINID" -remote "$REMOTE" parsheet
fi

# 4) Escrow a 2 GNOT audit bounty for game #1
call parsheet FundAudit "2000000ugnot" -args 1 -args "$DEADLINE_14D"

# 5) Independent auditor submits verdict + report, and attests
call parsheet-auditor SubmitAudit "" -args 1 -args "match" \
  -args "$REPORT_URI" -args "$REPORT_HASH"
call parsheet-auditor Attest "" -args 1 -args true -args "$REPORT_HASH"

# 6) Funder approves -> escrow pays the auditor
call parsheet ApproveAudit "" -args 1

# 7) Leave a real open bounty on the flagged game #2 (1 GNOT, 21 days)
call parsheet FundAudit "1000000ugnot" -args 2 -args "$DEADLINE_21D"

echo "Done. Board: https://onyx.testnets.gno.land/r/g1avp90jw3dpk3ddwhmccarsc0ggv2esuga738zw/parsheet"
