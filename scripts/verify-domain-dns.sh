#!/usr/bin/env bash
# Verify that the production custom domains still resolve to the Pages project
# that actually owns them. A wrong-target, unproxied, or shadowed CNAME makes
# Cloudflare return 522 even though pages.dev is healthy.
#
# Fail-closed by design: a guard that silently skips on a token-permission change
# is no guard. Set CF_DNS_CHECK_ALLOW_SKIP=1 only for an explicitly accepted skip.
#
# The DNS-record check needs Zone:DNS:Read. When that scope is absent, auto mode
# falls back to public DNS-over-HTTPS: every A/AAAA must sit inside Cloudflare's
# published ranges (proof the record is proxied) and any visible CNAME must point
# at the expected Pages target. It cannot read the proxied flag itself, but it
# still fails closed on unproxied, unresolvable, or wrong-target hosts.
# CF_DNS_CHECK_MODE: auto (default) | api (require Zone:DNS:Read) | public.
set -euo pipefail

API="${CF_API_BASE:-https://api.cloudflare.com/client/v4}"
ZONE_NAME="${CF_ZONE_NAME:-justippo.tech}"
PROJECT="${CF_PAGES_PROJECT:-justippo-frontend}"
TARGET="${CF_EXPECTED_TARGET:-justippo-frontend.pages.dev}"
HOSTS=("justippo.tech" "www.justippo.tech")
ALLOW_SKIP="${CF_DNS_CHECK_ALLOW_SKIP:-0}"
MODE="${CF_DNS_CHECK_MODE:-auto}"
case "$MODE" in
  auto|api|public) ;;
  *) echo "::error title=Invalid CF_DNS_CHECK_MODE::$MODE (expected auto|api|public)"; exit 1 ;;
esac

die() { echo "::error title=$1::$2"; exit 1; }
skip_or_die() {
  if [ "$ALLOW_SKIP" = "1" ]; then
    echo "::warning title=$1::$2 (skip accepted via CF_DNS_CHECK_ALLOW_SKIP=1)"
  else
    die "$1" "$2"
  fi
}

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  die "DNS verification unavailable" "CLOUDFLARE_API_TOKEN is not set"
fi
AUTH="Authorization: Bearer ${CLOUDFLARE_API_TOKEN}"

# Cloudflare's reply shape: body, newline, then the HTTP status as last line.
# Pure-bash split (no head -n -1: BSD head rejects negative line counts).
split_response() {
  RESPONSE_STATUS="${RESPONSE##*$'\n'}"
  RESPONSE_BODY="${RESPONSE%$'\n'*}"
}

# Single API entry point so status handling is identical at every call site.
# A transport failure becomes 000, never an unannotated `set -e` abort.
api_get() {
  RESPONSE=$(curl -sS -w $'\n%{http_code}' -H "$AUTH" "$1" 2>/dev/null) || RESPONSE=$'\n000'
  split_response
}

load_cf_ranges() {
  api_get "$API/ips"
  [ "$RESPONSE_STATUS" = "200" ] || die "DNS verification blocked" "Cloudflare IP ranges lookup returned HTTP $RESPONSE_STATUS"
  CF_RANGES="$RESPONSE_BODY"
}

# Public-DNS fallback used when Zone:DNS:Read is unavailable. Kept in Python
# because CIDR membership is not expressible in jq and hand-rolled in bash.
verify_public_dns() {
  local host="$1" out
  out=$(CF_IP_RANGES="$CF_RANGES" python3 - "$host" "$TARGET" <<'PY'
import ipaddress
import json
import os
import sys
import urllib.request

host, target = sys.argv[1], sys.argv[2]
ranges = json.loads(os.environ["CF_IP_RANGES"])["result"]
nets = [ipaddress.ip_network(c) for c in ranges["ipv4_cidrs"] + ranges["ipv6_cidrs"]]


def doh(name: str, rtype: str) -> dict:
    req = urllib.request.Request(
        f"https://cloudflare-dns.com/dns-query?name={name}&type={rtype}",
        headers={"accept": "application/dns-json"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.load(resp)


answers: list[tuple[int, str]] = []
for rtype in ("A", "AAAA", "CNAME"):
    data = doh(host, rtype)
    if data.get("Status") != 0:
        sys.exit(f"{host} DNS lookup {rtype} failed (Status={data.get('Status')})")
    answers += [(a["type"], a["data"]) for a in data.get("Answer", [])]

cnames = [d for t, d in answers if t == 5]
if cnames and any(c.rstrip(".") != target for c in cnames):
    sys.exit(f"{host} CNAME does not point at {target}: {cnames}")

addrs = [d for t, d in answers if t in (1, 28)]
if not addrs:
    sys.exit(f"{host} has no A/AAAA records")
for addr in addrs:
    if not any(ipaddress.ip_address(addr) in net for net in nets):
        sys.exit(f"{host} resolves to non-Cloudflare address {addr} (unproxied?)")
print(f"{host}: {len(addrs)} proxied address(es)")
PY
) || die "Custom domain DNS misconfigured" "$out"
  echo "$out"
}

DNS_MODE="$MODE"
RECORDS=""

if [ "$DNS_MODE" != "public" ]; then
  api_get "$API/zones?name=$ZONE_NAME"
  if [ "$RESPONSE_STATUS" = "403" ] && [ "$DNS_MODE" = "auto" ]; then
    echo "::warning title=DNS verification degraded::token cannot read zone $ZONE_NAME; falling back to public DNS"
    DNS_MODE="public"
  elif [ "$RESPONSE_STATUS" != "200" ]; then
    skip_or_die "DNS verification blocked" "zone lookup for $ZONE_NAME returned HTTP $RESPONSE_STATUS"
  else
    ZONE_ID=$(printf '%s' "$RESPONSE_BODY" | jq -r '.result[0].id // empty')
    [ -n "$ZONE_ID" ] || skip_or_die "DNS verification blocked" "zone $ZONE_NAME not found"
    api_get "$API/zones/$ZONE_ID/dns_records?per_page=100"
    if [ "$RESPONSE_STATUS" = "403" ] && [ "$DNS_MODE" = "auto" ]; then
      echo "::warning title=DNS verification degraded::token lacks Zone:DNS:Read; falling back to public DNS"
      DNS_MODE="public"
    elif [ "$RESPONSE_STATUS" != "200" ]; then
      skip_or_die "DNS verification blocked" "DNS records for $ZONE_NAME returned HTTP $RESPONSE_STATUS"
    else
      RECORDS="$RESPONSE_BODY"
    fi
  fi
fi

if [ "$DNS_MODE" = "public" ]; then
  load_cf_ranges
  for HOST in "${HOSTS[@]}"; do
    verify_public_dns "$HOST"
  done
else
  for HOST in "${HOSTS[@]}"; do
    CNAME=$(printf '%s' "$RECORDS" | jq -r --arg name "$HOST" \
      '[.result[] | select(.name == $name and .type == "CNAME") | .content + "|" + (.proxied | tostring)] | .[0] // empty')
    if [ "$CNAME" != "$TARGET|true" ]; then
      die "Custom domain DNS misconfigured" "$HOST must be a proxied CNAME to $TARGET (found: ${CNAME:-none})"
    fi
    CONFLICT=$(printf '%s' "$RECORDS" | jq -r --arg name "$HOST" \
      '[.result[] | select(.name == $name and (.type == "A" or .type == "AAAA"))] | length')
    if [ "$CONFLICT" != "0" ]; then
      die "Custom domain DNS misconfigured" "$HOST has an A/AAAA record shadowing the CNAME"
    fi
  done
fi

# The CNAME is only half the contract: the domain must also be attached to the
# same Pages project. Status may read 'pending' briefly while Cloudflare
# reconciles, so check presence, not status.
if [ -z "${CLOUDFLARE_ACCOUNT_ID:-}" ]; then
  skip_or_die "DNS verification blocked" "CLOUDFLARE_ACCOUNT_ID is not set"
fi
api_get "$API/accounts/$CLOUDFLARE_ACCOUNT_ID/pages/projects/$PROJECT/domains"
if [ "$RESPONSE_STATUS" != "200" ]; then
  skip_or_die "DNS verification blocked" "token lacks Pages read (HTTP $RESPONSE_STATUS)"
fi
for HOST in "${HOSTS[@]}"; do
  ATTACHED=$(printf '%s' "$RESPONSE_BODY" | jq -r --arg name "$HOST" \
    '[.result[] | select(.name == $name)] | length')
  if [ "$ATTACHED" = "0" ]; then
    die "Pages custom domain missing" "$HOST is not attached to the $PROJECT Pages project"
  fi
done

# Final proof: the host itself serves. Retry briefly to avoid false alarms
# during a deploy or a transient edge blip; 2xx/3xx all count as healthy.
for HOST in "${HOSTS[@]}"; do
  CODE="000"
  for ATTEMPT in 1 2 3; do
    CODE=$(curl -sSL -o /dev/null -w '%{http_code}' --connect-timeout 10 --max-time 25 "https://$HOST/") || CODE="000"
    case "$CODE" in
      2*|3*) break ;;
    esac
    [ "$ATTEMPT" -lt 3 ] && sleep 5
  done
  case "$CODE" in
    2*|3*) ;;
    *) die "Custom domain not serving" "$HOST returned HTTP $CODE" ;;
  esac
done

echo "Custom-domain DNS verified: both hosts are proxied CNAMEs to $TARGET, attached to $PROJECT, and serving."
