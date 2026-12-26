#!/usr/bin/env bash
# Source: datopsis/seaweedfs-ubi
# Path: tests/sts.sh
# Commit: f14386e430e14f79cc5e89869d8d36b1ed82f31e
# Changes: Normalize endpoint/credential contract; Extract fixtures and lifecycle; expose mandatory process/port inspection hooks without changing expected flags or ports.
#
# Qualify STS credential vending in the separated-role production profile.
#
# The gateway runs with operator-supplied static identities (-config), an
# advanced IAM file holding the role, its permission policy, and the STS signing
# key (-iam.config), and a TLS certificate on its only client listener, which
# also serves STS. tests/lib/stschecks.py then attacks the vended sessions:
# table scoping, read-only scoping, policy intersection, trust, forgery,
# expiry, restart persistence, signing-key rotation, and request integrity of a
# DeleteObjects body. Every identity, key, certificate, and bucket is generated
# for this run and removed afterwards.
#
# The run takes about 17 minutes, most of it waiting for a 900-second session
# (the AssumeRole minimum) to expire.
#
# Usage:
#   tests/sts.sh
#
# Environment:
#   CONTAINER_RUNTIME  podman (default) or docker
#   IMAGE              image under test (default localhost/seaweedfs-ubi:development)
#   STS_HOST_PORT      host port for the TLS gateway (default 18603)
#   PROBE_HOST_PORT    host port for the default-profile probe (default 18604)

set -euo pipefail

REPO_ROOT="$CONFORMANCE_ROOT"
CONTAINER_RUNTIME="${CONTAINER_RUNTIME:-podman}"
IMAGE="${IMAGE:-localhost/seaweedfs-ubi:development}"
STS_HOST_PORT="${STS_HOST_PORT:-18603}"
PROBE_HOST_PORT="${PROBE_HOST_PORT:-18604}"

PYTHON=""
WORK=""
SUFFIX="$$"
PREFIX="seaweedfs-ubi-sts-${SUFFIX}"
NETWORK="${PREFIX}-net"
GATEWAY="${PREFIX}-s3"
PROBE="${PREFIX}-probe"
GATEWAY_CN="seaweedfs-s3.test"

RESTRICTED=(--read-only --cap-drop=ALL --security-opt=no-new-privileges)

runtime() {
	MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' "$CONTAINER_RUNTIME" "$@"
}

ssl() {
	MSYS2_ARG_CONV_EXCL='/CN=' openssl "$@"
}

cleanup() {
	local name
	for name in "$GATEWAY" "$PROBE" "${PREFIX}-filer" "${PREFIX}-volume" "${PREFIX}-master"; do
		runtime rm -f "$name" >/dev/null 2>&1 || true
	done
	for name in master volume filer config rotated probe; do
		runtime volume rm -f "${PREFIX}-${name}" >/dev/null 2>&1 || true
	done
	runtime network rm -f "$NETWORK" >/dev/null 2>&1 || true
	[ -n "$WORK" ] && rm -rf "$WORK"
}
trap cleanup EXIT

resolve_python() {
	local candidate
	for candidate in python3 python; do
		if command -v "$candidate" >/dev/null 2>&1 &&
			"$candidate" -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)' >/dev/null 2>&1; then
			printf '%s' "$candidate"
			return 0
		fi
	done
	return 1
}

listening_ports() {
	runtime exec "$1" cat /proc/net/tcp /proc/net/tcp6 2>/dev/null |
		"$PYTHON" "${CONFORMANCE_ROOT}/lib/listening_ports.py"
}

wait_for_port() {
	local container="$1" port="$2" waited=0
	while [ "$waited" -lt 90 ]; do
		listening_ports "$container" | grep -qx "$port" && return 0
		[ "$(runtime inspect "$container" --format '{{.State.Status}}' 2>/dev/null)" = "exited" ] && return 1
		sleep 2
		waited=$((waited + 2))
	done
	return 1
}

start_role() {
	local name="$1" port="$2"
	shift 2
	runtime run -d --name "$name" --network "$NETWORK" --network-alias "$name" \
		"${RESTRICTED[@]}" "$@" >/dev/null
	wait_for_port "$name" "$port" || {
		printf 'REFUSED: %s did not start\n%s\n' "$name" "$(runtime logs "$name" 2>&1 | tail -8)" >&2
		exit 1
	}
}

# A private CA valid for one day and a gateway certificate with the SANs the
# client uses. Nothing here outlives the run.
generate_certificates() {
	local dir="$1" output
	if ! output="$(ssl req -x509 -newkey rsa:2048 -nodes -days 1 \
		-keyout "${dir}/ca.key" -out "${dir}/ca.crt" \
		-subj "/CN=seaweedfs-ubi-sts-ca" 2>&1)"; then
		printf 'REFUSED: could not create the CA\n%s\n' "$output" >&2
		return 1
	fi
	cat >"${dir}/gateway.cnf" <<-CNF
		[req]
		distinguished_name = dn
		[dn]
		[ext]
		subjectAltName = DNS:${GATEWAY_CN}, DNS:localhost, IP:127.0.0.1
		extendedKeyUsage = serverAuth
	CNF
	if ! output="$(ssl req -newkey rsa:2048 -nodes \
		-keyout "${dir}/gateway.key" -out "${dir}/gateway.csr" \
		-subj "/CN=${GATEWAY_CN}" -config "${dir}/gateway.cnf" 2>&1)"; then
		printf 'REFUSED: could not create the gateway key\n%s\n' "$output" >&2
		return 1
	fi
	if ! output="$(ssl x509 -req -in "${dir}/gateway.csr" -days 1 \
		-CA "${dir}/ca.crt" -CAkey "${dir}/ca.key" -CAcreateserial \
		-extfile "${dir}/gateway.cnf" -extensions ext \
		-out "${dir}/gateway.crt" 2>&1)"; then
		printf 'REFUSED: could not sign the gateway certificate\n%s\n' "$output" >&2
		return 1
	fi
}

# The static identities, the role, and two STS signing keys (the second for the
# rotation check). The signing key is operator secret material: it is generated
# here, mounted read-only, and never placed in an image or an argument.
write_configs() {
	"$PYTHON" - "$WORK" <<-'PYTHON'
		import base64, json, os, secrets, sys

		work = sys.argv[1]
		tag = secrets.token_hex(4)
		bucket, other = f"sts-warehouse-{tag}", f"sts-other-{tag}"

		def identity(name, actions):
		    return {"name": name, "actions": actions, "credentials": [{
		        "accessKey": f"{name}{secrets.token_hex(8)}",
		        "secretKey": secrets.token_urlsafe(32)}]}

		s3 = {"identities": [
		    identity("setup", ["Admin", "Read", "List", "Tagging", "Write"]),
		    # The catalog's own identity: it reads and writes table metadata in
		    # the warehouse bucket itself, and vends sessions through the role.
		    identity("vendor", [f"{a}:{bucket}" for a in ("Read", "List", "Tagging", "Write")]),
		    identity("outsider", [f"Read:{other}"]),
		]}

		role_arn = "arn:aws:iam::000000000000:role/lakekeeper-vended"
		warehouse = {"Version": "2012-10-17", "Statement": [
		    {"Effect": "Allow",
		     "Action": ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject", "s3:DeleteObject",
		                "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"],
		     "Resource": [f"arn:aws:s3:::{bucket}/tables/*"]},
		    {"Effect": "Allow", "Action": ["s3:ListBucket"],
		     "Resource": [f"arn:aws:s3:::{bucket}"],
		     "Condition": {"StringLike": {"s3:prefix": ["tables/*"]}}},
		    {"Effect": "Allow", "Action": ["s3:GetBucketLocation"],
		     "Resource": [f"arn:aws:s3:::{bucket}"]},
		]}
		trust = {"Version": "2012-10-17", "Statement": [{
		    "Effect": "Allow",
		    "Principal": {"AWS": "arn:aws:iam::000000000000:user/vendor"},
		    "Action": ["sts:AssumeRole"]}]}

		def iam(key):
		    return {
		        "sts": {"tokenDuration": "1h", "maxSessionLength": "12h",
		                "issuer": "seaweedfs-ubi-sts-qualification",
		                "signingKey": base64.b64encode(key).decode()},
		        "policy": {"defaultEffect": "Deny", "storeType": "memory"},
		        "policies": [{"name": "warehouse-tables", "document": warehouse}],
		        "roles": [{"roleName": "lakekeeper-vended", "roleArn": role_arn,
		                   "trustPolicy": trust, "attachedPolicies": ["warehouse-tables"]}],
		    }

		first, second = secrets.token_bytes(32), secrets.token_bytes(32)
		os.makedirs(os.path.join(work, "rotated"))
		for path, data in (
		    ("s3.json", s3), ("iam.json", iam(first)),
		    (os.path.join("rotated", "iam.json"), iam(second)),
		    ("run.json", {"bucket": bucket, "other_bucket": other}),
		):
		    with open(os.path.join(work, path), "w", encoding="utf-8") as handle:
		        json.dump(data, handle, indent=2)
		# Kept only so the log check can search for both keys.
		with open(os.path.join(work, "signing-keys"), "w", encoding="utf-8") as handle:
		    for key in (first, second):
		        handle.write(base64.b64encode(key).decode() + "\n")
		# A security.toml that makes a signing key available to upstream's
		# implicit STS path, for the default-profile probe.
		with open(os.path.join(work, "security.toml"), "w", encoding="utf-8") as handle:
		    handle.write('[jwt.filer_signing]\nkey = "%s"\n' % secrets.token_urlsafe(32))
	PYTHON
}

# Seed a named volume from a tar stream: portable across rootless runtimes.
seed_volume() {
	local volume="$1" directory="$2"
	shift 2
	runtime volume create "$volume" >/dev/null
	local seeder
	seeder="$(runtime create -v "${volume}:/cfg" "$IMAGE" version)"
	"$PYTHON" - "$directory" "$@" <<-'PYTHON' | runtime cp - "${seeder}:/cfg"
		import io, os, sys, tarfile
		directory, names = sys.argv[1], sys.argv[2:]
		buffer = io.BytesIO()
		with tarfile.open(fileobj=buffer, mode="w") as archive:
		    for name in names:
		        source, _, target = name.partition("=")
		        data = open(os.path.join(directory, source), "rb").read()
		        info = tarfile.TarInfo(target or source)
		        info.size = len(data)
		        info.mode = 0o644
		        archive.addfile(info, io.BytesIO(data))
		sys.stdout.buffer.write(buffer.getvalue())
	PYTHON
	runtime rm -f "$seeder" >/dev/null 2>&1 || true
}

start_gateway() {
	local volume="$1"
	start_role "$GATEWAY" 8333 -v "${volume}:/etc/seaweedfs:ro" \
		-p "127.0.0.1:${STS_HOST_PORT}:8333" \
		"$IMAGE" s3 -filer="${PREFIX}-filer:8888" -ip.bind=0.0.0.0 \
		-config=/etc/seaweedfs/s3.json -iam.config=/etc/seaweedfs/iam.json \
		-cert.file=/etc/seaweedfs/gateway.crt -key.file=/etc/seaweedfs/gateway.key
	local waited=0
	while [ "$waited" -lt 60 ]; do
		curl -s -o /dev/null --max-time 5 --cacert "${WORK}/ca.crt" \
			"https://127.0.0.1:${STS_HOST_PORT}/" && return 0
		sleep 2
		waited=$((waited + 2))
	done
	printf 'REFUSED: the TLS gateway did not answer\n%s\n' "$(runtime logs "$GATEWAY" 2>&1 | tail -8)" >&2
	exit 1
}

adapter_start() {
	STS_ENDPOINT="https://127.0.0.1:${STS_HOST_PORT}"
	PROBE_ENDPOINT="http://127.0.0.1:${PROBE_HOST_PORT}"
	PYTHON="$(resolve_python)" || {
		printf 'REFUSED: a Python 3 interpreter is required\n' >&2
		exit 2
	}
	command -v openssl >/dev/null 2>&1 || {
		printf 'REFUSED: openssl is required\n' >&2
		exit 2
	}
	runtime image exists "$IMAGE" 2>/dev/null || {
		printf 'REFUSED: %s does not exist. Run scripts/build.sh first.\n' "$IMAGE" >&2
		exit 2
	}

	WORK="$(mktemp -d)"
	generate_certificates "$WORK"
	write_configs
	cp "${WORK}/gateway.crt" "${WORK}/gateway.key" "${WORK}/rotated/"
	cp "${WORK}/s3.json" "${WORK}/rotated/"

	printf 'Qualifying STS credential vending on %s\n\n' "$IMAGE"

	runtime network create "$NETWORK" >/dev/null
	local name
	for name in master volume filer; do
		runtime volume create "${PREFIX}-${name}" >/dev/null
	done
	start_role "${PREFIX}-master" 9333 -v "${PREFIX}-master:/data" \
		"$IMAGE" master -mdir=/data -ip="${PREFIX}-master"
	start_role "${PREFIX}-volume" 8080 -v "${PREFIX}-volume:/data" \
		"$IMAGE" volume -dir=/data -ip="${PREFIX}-volume" -mserver="${PREFIX}-master:9333" -max=8
	start_role "${PREFIX}-filer" 8888 -v "${PREFIX}-filer:/data" \
		"$IMAGE" filer -ip="${PREFIX}-filer" -master="${PREFIX}-master:9333" -defaultStoreDir=/data

}

adapter_logs() { runtime logs "$GATEWAY"; }
adapter_start_probe() {
    seed_volume "${PREFIX}-probe" "$WORK" s3.json security.toml
    start_role "$PROBE" 8333 -v "${PREFIX}-probe:/etc/seaweedfs:ro" \
        -p "127.0.0.1:${PROBE_HOST_PORT}:8333" \
        "$IMAGE" s3 -filer="${PREFIX}-filer:8888" -ip.bind=0.0.0.0 -config=/etc/seaweedfs/s3.json
}
adapter_default_sts_disabled() {
    local cmdline
    cmdline="$(runtime exec "$PROBE" cat /proc/1/cmdline | tr '\0' ' ')"
    [[ " $cmdline " == *" -iam=false "* ]]
}
adapter_stop_probe() { runtime rm -f "$PROBE" >/dev/null; }
adapter_start_gateway() {
    seed_volume "${PREFIX}-config" "$WORK" s3.json iam.json gateway.crt gateway.key
    seed_volume "${PREFIX}-rotated" "${WORK}/rotated" s3.json iam.json gateway.crt gateway.key
    start_gateway "${PREFIX}-config"
}
adapter_listener_restriction() {
    local ports
    ports="$(listening_ports "$GATEWAY" | sort -n | tr '\n' ' ')"
    [ "$ports" = "8333 18333 " ]
}
adapter_iam_readonly() {
    local cmdline
    cmdline="$(runtime exec "$GATEWAY" cat /proc/1/cmdline | tr '\0' ' ')"
    [[ " $cmdline " == *" -iam.readOnly=true "* && " $cmdline " != *" -iam=false "* ]]
}
adapter_restart() {
    runtime restart "$GATEWAY" >/dev/null
    wait_for_port "$GATEWAY" 8333 || return 1
    sleep 3
}
adapter_rotate() {
    runtime rm -f "$GATEWAY" >/dev/null
    start_gateway "${PREFIX}-rotated"
}
