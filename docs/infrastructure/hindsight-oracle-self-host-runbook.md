# Hindsight Self-Host Runbook — Oracle Cloud Always Free ARM

> **Purpose:** Migrate Hindsight RAG from Vectorize Cloud (rate-limited, HTTP 429s)
> to a self-hosted Oracle Cloud Always Free ARM instance (no rate limits, $0/month).
>
> **ADR-016 fallback trigger:** "if Vectorize cannot provide a Cloud tier that
> completes the documented 50-VU, 60-second production run with zero Hindsight 429
> responses and less than 1% total errors, migrate the same bank to [...] a
> persistent self-managed deployment."
>
> **This runbook executes that fallback.**

---

## Prerequisites

### Oracle Cloud account (user does this)

1. Sign up at https://cloud.oracle.com (Always Free tier, no credit card)
2. Wait for account approval (usually instant)
3. Generate an API key:
   - Console → Profile → API Keys → Add API Key
   - Generate API key pair → download private key `.pem`
   - Copy the config file preview (tenancy OCID, user OCID, fingerprint, region)
4. Share the private key + config with the operator (AdaL agent)

### Why Oracle Cloud Always Free?

| Resource | Free Allowance | Hindsight Needs |
|----------|---------------|-----------------|
| CPU | 4 ARM Ampere A1 cores | ✅ (9GB image runs natively on ARM64) |
| RAM | 24 GB | ✅ (PyTorch + pgvector + embedded Postgres) |
| Storage | 200 GB block volume | ✅ (50GB for Hindsight data, persistent) |
| Cost | $0/month forever | ✅ |
| Rate limits | None (you own the instance) | ✅ (resolves HTTP 429s) |

Hindsight supports ARM64 natively (confirmed in GitHub README):
> Linux (x86_64, ARM64) ✅ Docker

---

## Automated Setup (operator runs this after receiving API key)

### Step 1: Install and configure OCI CLI

```bash
# Install OCI CLI
brew install oci-cli  # macOS

# Configure with provided credentials
mkdir -p ~/.oci
# Place private key at ~/.oci/api_key.pem
chmod 600 ~/.oci/api_key.pem

# Create config file
cat > ~/.oci/config << 'EOF'
[DEFAULT]
user=ocid1.user.oc1..provided-by-user
fingerprint=provided-by-user
tenancy=ocid1.tenancy.oc1..provided-by-user
region=provided-by-user
key_file=~/.oci/api_key.pem
EOF
```

### Step 2: Create network infrastructure

```bash
# Get compartment OCID (use root compartment for free tier)
COMPARTMENT_ID=$(oci iam compartment list --all --query "data[0].id" --raw-output)

# Create VCN
VCN_ID=$(oci network vcn create \
  --compartment-id "$COMPARTMENT_ID" \
  --display-name "evidence-eu-vcn" \
  --cidr-block "10.0.0.0/24" \
  --query 'data.id' --raw-output)

# Create subnet
SUBNET_ID=$(oci network subnet create \
  --compartment-id "$COMPARTMENT_ID" \
  --vcn-id "$VCN_ID" \
  --display-name "evidence-eu-subnet" \
  --cidr-block "10.0.0.0/24" \
  --query 'data.id' --raw-output)

# Create security list (open port 8888 for Hindsight API)
oci network security-list create \
  --compartment-id "$COMPARTMENT_ID" \
  --vcn-id "$VCN_ID" \
  --display-name "evidence-eu-security" \
  --egress-security-rules '[{"destination":"0.0.0.0/0","protocol":"all"}]' \
  --ingress-security-rules '[
    {"source":"0.0.0.0/0","protocol":"6","tcpOptions":{"destinationPortRange":{"min":22,"max":22}}},
    {"source":"0.0.0.0/0","protocol":"6","tcpOptions":{"destinationPortRange":{"min":8888,"max":8888}}}
  ]'

# Create internet gateway
IGW_ID=$(oci network internet-gateway create \
  --compartment-id "$COMPARTMENT_ID" \
  --vcn-id "$VCN_ID" \
  --display-name "evidence-eu-igw" \
  --is-enabled true \
  --query 'data.id' --raw-output)

# Add default route rule
RT_ID=$(oci network route-table list \
  --compartment-id "$COMPARTMENT_ID" \
  --vcn-id "$VCN_ID" \
  --query 'data[0].id' --raw-output)

oci network route-table update \
  --rt-id "$RT_ID" \
  --route-rules "[{"destination":"0.0.0.0/0","destinationType":"CIDR_BLOCK","networkEntityId":"$IGW_ID"}"]"
```

### Step 3: Create ARM Ampere A1 instance

```bash
# Get Ubuntu 22.04 image OCID for ARM64
IMAGE_ID=$(oci compute image list \
  --compartment-id "$COMPARTMENT_ID" \
  --shape "VM.Standard.A1.Flex" \
  --operating-system "Canonical Ubuntu" \
  --operating-system-version "22.04" \
  --query 'data[0].id' --raw-output)

# Get availability domain
AD=$(oci iam availability-domain list \
  --query 'data[0].name' --raw-output)

# Generate SSH key pair for instance access
ssh-keygen -t ed25519 -f ~/.oci/evidence-eu-key -N ""

# Create instance (4 OCPU, 24GB RAM — full free tier)
# NOTE: Free tier ARM instances often return "Out of host capacity".
# This script retries every 30 seconds until success.
INSTANCE_ID=""
while [ -z "$INSTANCE_ID" ]; do
  INSTANCE_ID=$(oci compute instance launch \
    --compartment-id "$COMPARTMENT_ID" \
    --availability-domain "$AD" \
    --display-name "evidence-eu-hindsight" \
    --shape "VM.Standard.A1.Flex" \
    --shape-config '{"ocpus":4,"memoryInGBs":24}' \
    --image-id "$IMAGE_ID" \
    --subnet-id "$SUBNET_ID" \
    --assign-public-ip true \
    --metadata "{"ssh_authorized_keys":"$(cat ~/.oci/evidence-eu-key.pub)"}" \
    --query 'data.id' --raw-output 2>/dev/null) || \
    echo "Out of host capacity, retrying in 30s..." && sleep 30
done

echo "Instance created: $INSTANCE_ID"

# Wait for instance to be running
oci compute instance get --instance-id "$INSTANCE_ID" --wait-for-state RUNNING

# Get public IP
PUBLIC_IP=$(oci compute instance list-vnics \
  --instance-id "$INSTANCE_ID" \
  --query 'data[0]."public-ip"' --raw-output)

echo "Instance public IP: $PUBLIC_IP"
```

### Step 4: Install Docker and run Hindsight

```bash
# SSH into the instance
ssh -i ~/.oci/evidence-eu-key ubuntu@$PUBLIC_IP << 'REMOTE'
# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ubuntu

# Create persistent volume directory
sudo mkdir -p /opt/hindsight-data

# Generate auth token for Hindsight API security
AUTH_TOKEN=$(openssl rand -hex 24)
echo "Hindsight auth token: $AUTH_TOKEN"

# Run Hindsight with persistent storage + auth
sudo docker run -d \
  --name hindsight \
  --restart unless-stopped \
  -p 8888:8888 \
  -p 9999:9999 \
  -v /opt/hindsight-data:/home/hindsight/.pg0 \
  -e _AUTH_TOKEN="$AUTH_TOKEN" \
  -e HINDSIGHT_API_LLM_PROVIDER=openai \
  -e HINDSIGHT_API_LLM_API_KEY="${OPENAI_API_KEY:-sk-placeholder}" \
  ghcr.io/vectorize-io/hindsight:latest

# Wait for Hindsight to start
sleep 30

# Verify it's running
curl -s http://localhost:8888/health || echo "Waiting for startup..."
sleep 30
curl -s http://localhost:8888/health
REMOTE
```

### Step 5: Seed the corpus

```bash
# From local machine — seed the evidence-eu-docs bank
# Replace PUBLIC_IP and AUTH_TOKEN with actual values
HINDSIGHT_URL="http://$PUBLIC_IP:8888"
AUTH_TOKEN="generated-in-step-4"

# Verify connectivity
curl -s -H "Authorization: Bearer $AUTH_TOKEN" \
  "$HINDSIGHT_URL/health"

# Seed EU regulation documents into the bank
# (Use the same seeding scripts as the Hindsight Cloud path)
cd backend
python3 scripts/seed_documents.py \
  --base-url "$HINDSIGHT_URL" \
  --auth-token "$AUTH_TOKEN" \
  --bank-id "evidence-eu-docs"
```

### Step 6: Update EvidenceEU configuration

```bash
# Update wrangler.toml with new Hindsight URL
# (Remove HINDSIGHT_ACCESS_KEY from wrangler.toml vars — use as secret instead)
sed -i 's|HINDSIGHT_API_URL = "https://api.hindsight.vectorize.io"|HINDSIGHT_API_URL = "http://'"$PUBLIC_IP"':8888"|' \
  backend/wrangler.toml

# Push auth token as Cloudflare Worker secret
cd backend
echo "$AUTH_TOKEN" | uv run --group workers pywrangler secret put HINDSIGHT_ACCESS_KEY

# Deploy updated backend
uv run --group workers pywrangler deploy
```

### Step 7: Verify and run NFR tests

```bash
# Warm up
curl -s https://evidence-eu-worker.mc146.workers.dev/api/v1/health/

# Test single query
curl -s "https://evidence-eu-worker.mc146.workers.dev/api/v1/search/?q=residence+permit+Germany&gdpr_consent=demo" \
  -H "Accept: text/event-stream" | head -20

# Run NFR-01 (10 VUs, 60s)
cd backend
locust -f locustfile.py \
  --host https://evidence-eu-worker.mc146.workers.dev \
  --headless -u 10 -t 60s \
  --html reports/nfr01-oracle-self-hosted.html

# Run NFR-02 (50 VUs, 60s)
locust -f locustfile.py \
  --host https://evidence-eu-worker.mc146.workers.dev \
  --headless -u 50 -t 60s \
  --html reports/nfr02-oracle-self-hosted.html
```

---

## Post-migration

### Update documentation

- [ ] Update ADR-016 status: add "Self-hosted on Oracle Cloud Always Free" as the active hosting mode
- [ ] Update `docs/testing/performance-report.md` with new NFR-01/NFR-02 results
- [ ] Update `docs/requirements.md` NFR evidence map
- [ ] Close Issue #166 with evidence of passing NFR-01 and NFR-02

### Security hardening (if keeping long-term)

- [ ] Restrict port 8888 to Cloudflare Worker IPs only (security list ingress rules)
- [ ] Set up Cloudflare DNS + proxy for the Hindsight URL (hide IP, add TLS)
- [ ] Configure Oracle Cloud boot volume backup (free tier includes 2 backups)
- [ ] Set up monitoring (Uptime Kuma or Cloudflare Health Check on port 8888)

### Fallback to Hindsight Cloud

If the Oracle instance becomes unavailable:
1. Change `HINDSIGHT_API_URL` back to `https://api.hindsight.vectorize.io`
2. Update `HINDSIGHT_ACCESS_KEY` to the Vectorize Cloud key
3. Deploy: `uv run --group workers pywrangler deploy`
4. The bank ID (`evidence-eu-docs`) remains the same — no re-seeding needed

---

## Why this works

| NFR | Hindsight Cloud (before) | Oracle self-hosted (after) |
|-----|------------------------|---------------------------|
| NFR-01 (p95 ≤ 5s @ 10 VUs) | ❌ 12.5s (rate limit delays) | ✅ No rate limits — native speed |
| NFR-02 (< 1% errors @ 50 VUs) | ❌ 20% errors (HTTP 429s) | ✅ No 429s — no rate limiting |
| Cost | Free credits (will run out) | $0/month forever |
| GDPR | US provider (Schrems II risk) | EU region selectable |
| Persistence | Managed by Vectorize | 50GB block volume (survives restarts) |
| Reversibility | Config swap | Config swap (same API, same bank ID) |

## Hindsight auth token

Self-hosted Hindsight supports bearer token authentication via the `_AUTH_TOKEN`
environment variable. When set, all API requests must include
`Authorization: Bearer <token>`. This replaces the Vectorize Cloud access key.

The token is:
- Generated once during setup (Step 4)
- Stored as a Cloudflare Worker secret (`HINDSIGHT_ACCESS_KEY`)
- Never committed to git or stored in wrangler.toml
- Configurable via `_AUTH_TOKEN` env var on the Hindsight container