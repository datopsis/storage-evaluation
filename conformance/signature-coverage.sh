#!/usr/bin/env bash
# Source: datopsis/seaweedfs-ubi
# Path: tests/signature-coverage.sh
# Commit: f14386e430e14f79cc5e89869d8d36b1ed82f31e
# Changes: Normalize endpoint/credential contract; Extract shared client and secret-log assertions; adapter supplies setup, logs and teardown.
set -euo pipefail
CONFORMANCE_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "${ADAPTER:?set ADAPTER to the engine adapter directory}/signature-coverage.sh"
main() {
	adapter_start
	local status=0
	"$PYTHON" "${CONFORMANCE_ROOT}/lib/sigcoverage.py" \
		"${S3_ENDPOINT}" "$config" "$bucket" || status=$?

	if [ "$status" -ne 0 ]; then
		printf '\nGateway log tail:\n%s\n' "$(adapter_logs 2>&1 | tail -15)"
	fi

	local secret
	secret="$("$PYTHON" -c "import json,sys; print(json.load(open(sys.argv[1]))['identities'][1]['credentials'][0]['secretKey'])" "$config")"
	if adapter_logs 2>&1 | grep -qF "$secret"; then
		printf 'FAIL  the signer secret key never appears in the gateway log\n'
		status=1
	else
		printf 'ok    the signer secret key never appears in the gateway log\n'
	fi

	return "$status"
}
main "$@"
