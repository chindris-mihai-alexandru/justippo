#!/usr/bin/env bash
# Verify that the production custom domains still resolve to the Pages project
# that actually owns them. A wrong-target, unproxied, or shadowed CNAME makes
# Cloudflare return 522 even though pages.dev is healthy.
#
# Fail-closed by design: a guard that silently skips on a token-permission change
# is no guard. Set CF_DNS_CHECK_ALLOW_SKIP=1 only for an explicitly accepted skip.
set -euo pipefail

API="${CF_API_BASE:-https://api.cloudflare.com/client/v4}"
ZONE_NAME="${CF_ZONE_NAME:-justippo.tech}"
PROJECT="${CF_PAGES_PROJECT:-justippo-frontend}"
TARGET="${CF_EXPECTED_TARGET:-justippo-frontend.pages.dev}"
HOSTS=("justippo.tech" "www.justippo.tech")
ALLOW_SKIP="${CF_DNS_CHECK_ALLOW_SKIP:-0}"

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

api_get "$API/zones?name=$ZONE_NAME"
if [ "$RESPONSE_STATUS" != "200" ]; then
  skip_or_die "DNS verification blocked" "zone lookup for $ZONE_NAME returned HTTP $RESPONSE_STATUS"
fi
ZONE_ID=$(printf '%s' "$RESPONSE_BODY" | jq -r '.result[0].id // empty')
[ -n "$ZONE_ID" ] || skip_or_die "DNS verification blocked" "zone $ZONE_NAME not found"

api_get "$API/zones/$ZONE_ID/dns_records?per_page=100"
if [ "$RESPONSE_STATUS" != "200" ]; then
  skip_or_die "DNS verification blocked" "token lacks Zone:DNS:Read (HTTP $RESPONSE_STATUS)"
fi
RECORDS="$RESPONSE_BODY"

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
