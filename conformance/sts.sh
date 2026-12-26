#!/usr/bin/env bash
# Source: datopsis/seaweedfs-ubi
# Path: tests/sts.sh
# Commit: f14386e430e14f79cc5e89869d8d36b1ed82f31e
# Changes: Normalize endpoint/credential contract; Extract shared assertions and lifecycle sequence; replace process/port observations by mandatory adapter inspection hooks with unchanged expectations.
set -euo pipefail
CONFORMANCE_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "${ADAPTER:?set ADAPTER to the engine adapter directory}/sts.sh"
passed=0
failed=0

ok() {
	printf 'ok    %s\n' "$1"
	passed=$((passed + 1))
}

bad() {
	printf 'FAIL  %s\n' "$1"
	shift
	while [ "$#" -gt 0 ]; do
		printf '      %s\n' "$1"
		shift
	done
	failed=$((failed + 1))
}

checks() {
	"$PYTHON" "${CONFORMANCE_ROOT}/lib/stschecks.py" "$1" \
		"${STS_ENDPOINT}" "${WORK}/ca.crt" "${WORK}/s3.json" \
		"${WORK}/run.json" "${WORK}/state.json"
}

probe_default_profile() {
	adapter_start_probe
	if adapter_default_sts_disabled; then
		ok "the default profile explicitly disables implicit STS"
	else
		bad "the default profile explicitly disables implicit STS"
	fi
	local status=0
	"$PYTHON" - "${PROBE_ENDPOINT}" "${WORK}/s3.json" 		"${CONFORMANCE_ROOT}/lib" <<-'PYTHON' || status=$?
		import json, sys, urllib.parse
		sys.path.insert(0, sys.argv[3])
		from sigcoverage import Signer, send
		endpoint, config = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
		setup = next(i for i in config["identities"] if i["name"] == "setup")["credentials"][0]
		host = urllib.parse.urlparse(endpoint).netloc
		failures = 0
		for action in ("AssumeRole", "GetCallerIdentity"):
		    body = urllib.parse.urlencode({"Version": "2011-06-15", "Action": action,
		                                   "RoleSessionName": "probe"}).encode()
		    signer = Signer(host, setup["accessKey"], setup["secretKey"], service="sts")
		    reply = send(endpoint, signer.sign(
		        "POST", "/", headers={"content-type": "application/x-www-form-urlencoded"},
		        body=body, payload_header=False))
		    served = reply.status == 200 or b"<Credentials>" in reply.body \
		        or b"GetCallerIdentityResult" in reply.body
		    verdict = "FAIL " if served else "ok   "
		    failures += served
		    print(f"{verdict} the default profile does not serve STS {action} to an admin "
		          f"over plaintext (HTTP {reply.status})")
		sys.exit(1 if failures else 0)
	PYTHON
	if [ "$status" -eq 0 ]; then
		passed=$((passed + 2))
	else
		failed=$((failed + 1))
	fi
	adapter_stop_probe
}

main() {
	adapter_start
	probe_default_profile

	adapter_start_gateway
	if adapter_listener_restriction; then
		ok "the STS gateway exposes only its selected TLS and internal RPC listeners"
	else
		bad "the STS gateway exposes only its selected TLS and internal RPC listeners"
	fi
	if adapter_iam_readonly; then
		ok "explicit STS configuration enables SDK-shaped STS and pins IAM read-only"
	else
		bad "explicit STS configuration enables SDK-shaped STS and pins IAM read-only"
	fi

	local status=0
	checks issue || status=$?

	printf '\nRestarting the gateway with the same signing key\n'
	adapter_restart || bad "the gateway restarts"
	checks restart || status=$?

	printf '\nWaiting for the short session to expire\n'
	checks expire || status=$?

	# Logs are checked before the rotation restart replaces the container.
	local secret leaked=false
	while IFS= read -r secret; do
		[ -n "$secret" ] || continue
		adapter_logs 2>&1 | grep -qF -- "$secret" && leaked=true
	done < <(cat "${WORK}/signing-keys"; "$PYTHON" - "${WORK}/s3.json" "${WORK}/state.json" <<-'PYTHON'
		import json, sys
		for identity in json.load(open(sys.argv[1], encoding="utf-8"))["identities"]:
		    print(identity["credentials"][0]["secretKey"])
		state = json.load(open(sys.argv[2], encoding="utf-8"))
		for name in ("scoped", "short"):
		    if state.get(name):
		        print(state[name]["SecretAccessKey"])
		        print(state[name]["SessionToken"])
	PYTHON
	)
	if [ "$leaked" = true ]; then
		bad "no signing key, static secret, session secret, or session token appears in the gateway log"
	else
		ok "no signing key, static secret, session secret, or session token appears in the gateway log"
	fi

	printf '\nRotating the STS signing key\n'
	adapter_rotate
	checks rotated || status=$?

	if [ "$status" -ne 0 ] || [ "$failed" -ne 0 ]; then
		printf '\nGateway log tail:\n%s\n' "$(adapter_logs 2>&1 | tail -20)"
	fi
	printf '\nShell-level checks: %s passed, %s failed\n' "$passed" "$failed"
	[ "$status" -eq 0 ] && [ "$failed" -eq 0 ]
}
main "$@"
