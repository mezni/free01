#!/usr/bin/env bash
set -euo pipefail

API_URL="${AGENT_PLATFORM_URL:-http://localhost:8000}"
PORTAL_URL="${AGENT_PLATFORM_PORTAL_URL:-http://localhost:5173}"

printf 'Checking API liveness...\n'
curl --fail --silent --show-error "${API_URL}/health/live"
printf '\nChecking API readiness...\n'
curl --fail --silent --show-error "${API_URL}/health/ready"
printf '\nChecking portal HTTP response...\n'
curl --fail --silent --show-error --output /dev/null --write-out 'HTTP %{http_code}\n' "${PORTAL_URL}/"
printf '\nPlatform shell smoke checks passed. This does not verify agent execution.\n'
