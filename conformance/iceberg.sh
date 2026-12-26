#!/usr/bin/env bash
# Source: datopsis/seaweedfs-ubi
# Path: tests/iceberg.sh
# Commit: f14386e430e14f79cc5e89869d8d36b1ed82f31e
# Changes: Authorized UBI database fixture and hash-locked Python runtime; normalize endpoint/credential contract; Extract storage configuration/start into adapter; retain catalog, engine, assertions and exact dependency pins; use upstream bounded OCI pulls.
# Development-only Iceberg/S3 round trip against lakekeeper-ubi and this image.
# The SeaweedFS profile is standalone: this is not multi-host, replication, or
# inter-component security evidence. No image is published by this test.
set -euo pipefail

CONFORMANCE_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "${ADAPTER:?set ADAPTER to the engine adapter directory}/iceberg.sh"
REPO_ROOT="$CONFORMANCE_ROOT"
CONTAINER_RUNTIME="${CONTAINER_RUNTIME:-podman}"
LAKEKEEPER_IMAGE="${LAKEKEEPER_IMAGE:-localhost/lakekeeper-ubi9:development}"
POSTGRES_IMAGE="${POSTGRES_IMAGE:?set the authorized PostgreSQL fixture image}"
ENGINE_IMAGE="docker.io/library/python:3.13.7-slim@sha256:5f55cdf0c5d9dc1a415637a5ccc4a9e18663ad203673173b8cda8f8dcacef689"
PREFIX="conformance-iceberg-$$"
NETWORK="${PREFIX}-net"
STORAGE="${PREFIX}-storage"
DATABASE="${PREFIX}-db"
CATALOG="${PREFIX}-catalog"
ENGINE="${PREFIX}-engine"
DATA_VOLUME="${PREFIX}-data"
CONFIG_VOLUME="${PREFIX}-config"
PYTHON=""
S3_ENDPOINT=""
CATALOG_URL=""

runtime() {
	MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' "$CONTAINER_RUNTIME" "$@"
}

cleanup() {
	runtime rm -f "$ENGINE" "$CATALOG" "$DATABASE" "$STORAGE" >/dev/null 2>&1 || true
	runtime volume rm -f "$DATA_VOLUME" >/dev/null 2>&1 || true
	runtime volume rm -f "$CONFIG_VOLUME" >/dev/null 2>&1 || true
	cleanup_postgres
	runtime network rm -f "$NETWORK" >/dev/null 2>&1 || true
}
trap cleanup EXIT

refuse() {
	printf 'REFUSED: %s\n' "$*" >&2
	exit 2
}

wait_for() {
	local label="$1" waited=0
	shift
	while [ "$waited" -lt 90 ]; do
		if "$@" >/dev/null 2>&1; then return 0; fi
		sleep 2
		waited=$((waited + 2))
	done
	printf 'FAIL  %s did not become ready\n' "$label" >&2
	runtime logs "$label" 2>&1 | tail -20 >&2 || true
	return 1
}

s3_check() {
	"$PYTHON" - "$REPO_ROOT" "$S3_ENDPOINT" "$ACCESS_KEY" "$SECRET_KEY" "$@" <<-'PYTHON'
		import os, sys
		sys.path.insert(0, os.path.join(sys.argv[1], "lib"))
		from s3client import S3Client
		client = S3Client(sys.argv[2], sys.argv[3], sys.argv[4])
		mode = sys.argv[5]
		if mode == "create":
		    response = client.create_bucket("warehouse")
		    if response.status not in (200, 204, 409):
		        raise SystemExit(f"bucket create: HTTP {response.status} {response.text}")
		elif mode == "deny-anonymous":
		    response = S3Client(sys.argv[2], None, None).list_objects("warehouse")
		    if response.status not in (401, 403):
		        raise SystemExit(f"anonymous warehouse listing: HTTP {response.status}")
		elif mode == "head":
		    location = sys.argv[6]
		    if not location.startswith("s3://warehouse/"):
		        raise SystemExit(f"unexpected location: {location}")
		    key = location.removeprefix("s3://warehouse/")
		    response = client.request("HEAD", f"/warehouse/{key}")
		    if response.status != 200:
		        raise SystemExit(f"object head: HTTP {response.status} ({key})")
		else:
		    raise SystemExit(f"unknown S3 check: {mode}")
	PYTHON
}

api() {
	local method="$1" path="$2"
	shift 2
	curl --fail-with-body --silent --show-error --request "$method" "${CATALOG_URL}${path}" "$@"
}

start_engine() {
	# Exact runtime closure and every wheel hash copied from the authorized
	# lakehouse-integration lock. The independent engine remains disposable.
	runtime run -d --name "$ENGINE" --network "$NETWORK" --read-only \
		--user 1000:1000 --cap-drop=ALL --security-opt=no-new-privileges \
		--tmpfs /tmp:rw,nosuid,nodev,size=512m,mode=1777 \
		-e "CATALOG_URI=http://${CATALOG}:8181/catalog" \
		-e "S3_ENDPOINT=http://${STORAGE}:8333" \
		-e "S3_ACCESS_KEY_ID=${ACCESS_KEY}" \
		-e "S3_SECRET_ACCESS_KEY=${SECRET_KEY}" \
		-e PYTHONPATH=/tmp/iceberg \
		-e PIP_DISABLE_PIP_VERSION_CHECK=1 \
		-e PIP_NO_INPUT=1 \
		"$ENGINE_IMAGE" sleep infinity >/dev/null
	runtime cp "${CONFORMANCE_ROOT}/requirements.txt" "${ENGINE}:/tmp/requirements.txt"
	runtime exec "$ENGINE" pip install --quiet --no-input --no-cache-dir \
		--require-hashes --retries 2 --timeout 60 --only-binary=:all: --target /tmp/iceberg -r /tmp/requirements.txt
}

run_engine() {
	runtime exec -i "$ENGINE" python - "$1" \
		<"${REPO_ROOT}/lib/iceberg_roundtrip.py"
}


main() {
	for tool in "$CONTAINER_RUNTIME" curl; do
		command -v "$tool" >/dev/null 2>&1 || refuse "$tool is required"
	done
	for PYTHON in python3 python; do
		command -v "$PYTHON" >/dev/null 2>&1 && break
	done
	command -v "$PYTHON" >/dev/null 2>&1 || refuse "Python 3 is required"
	for image in "$IMAGE" "$LAKEKEEPER_IMAGE"; do
		runtime image exists "$image" || refuse "build $image before running this test"
	done
	ACCESS_KEY="iceberg$("$PYTHON" -c 'import secrets; print(secrets.token_hex(12))')"
	SECRET_KEY="$("$PYTHON" -c 'import secrets; print(secrets.token_urlsafe(36))')"
	POSTGRES_PASSWORD="$postgres_password"
	ENCRYPTION_KEY="$("$PYTHON" -c 'import secrets; print(secrets.token_urlsafe(36))')"
	"$PYTHON" "${SOURCE_ROOT:?}/scripts/lib/download.py" "$CONTAINER_RUNTIME" "$ENGINE_IMAGE"
	local database_url="postgres://lakekeeper:${POSTGRES_PASSWORD}@${DATABASE}:5432/lakekeeper"
	runtime network create "$NETWORK" >/dev/null
	runtime volume create "$DATA_VOLUME" >/dev/null
	adapter_start_storage
	wait_for "$STORAGE" s3_check create
	s3_check deny-anonymous
	printf 'ok    authenticated warehouse bucket exists in guarded standalone S3\n'

	start_postgres
	assert_postgres_contract
	runtime run --rm --network "$NETWORK" --read-only --cap-drop=ALL \
		--security-opt=no-new-privileges \
		-e "LAKEKEEPER__PG_DATABASE_URL_WRITE=${database_url}" \
		-e "LAKEKEEPER__PG_ENCRYPTION_KEY=${ENCRYPTION_KEY}" \
		"$LAKEKEEPER_IMAGE" migrate >/dev/null
	runtime run -d --name "$CATALOG" --network "$NETWORK" --network-alias "$CATALOG" \
		--read-only --cap-drop=ALL --security-opt=no-new-privileges \
		-p 127.0.0.1::8181 \
		-e "LAKEKEEPER__PG_DATABASE_URL_WRITE=${database_url}" \
		-e "LAKEKEEPER__PG_ENCRYPTION_KEY=${ENCRYPTION_KEY}" \
		"$LAKEKEEPER_IMAGE" serve >/dev/null
	wait_for "$CATALOG" runtime exec "$CATALOG" lakekeeper healthcheck -s
	local catalog_binding
	catalog_binding="$(runtime port "$CATALOG" 8181/tcp)"
	CATALOG_URL="http://127.0.0.1:${catalog_binding##*:}"
	api POST /management/v1/bootstrap -H 'content-type: application/json' \
		--data '{"accept-terms-of-use":true}' >/dev/null
	local profile rejected response warehouse_id
	profile="{\"type\":\"s3\",\"bucket\":\"warehouse\",\"region\":\"local\",\"sts-enabled\":false,\"flavor\":\"s3-compat\",\"endpoint\":\"http://${STORAGE}:8333\",\"path-style-access\":true}"
	rejected="$(printf '{"warehouse-name":"rejected","storage-profile":%s,"storage-credential":{"type":"s3","credential-type":"access-key","access-key-id":"wrong","secret-access-key":"wrong"}}' "$profile" |
		curl --silent --show-error --request POST "${CATALOG_URL}/management/v1/warehouse" -H 'content-type: application/json' --data-binary @- -o /dev/null -w '%{http_code}')"
	case "$rejected" in 200 | 201) refuse 'catalog accepted invalid S3 credentials' ;; esac
	response="$(printf '{"warehouse-name":"qualification","storage-profile":%s,"storage-credential":{"type":"s3","credential-type":"access-key","access-key-id":"%s","secret-access-key":"%s"}}' "$profile" "$ACCESS_KEY" "$SECRET_KEY" |
		api POST /management/v1/warehouse -H 'content-type: application/json' --data-binary @-)"
	warehouse_id="$(printf '%s' "$response" | "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin).get("warehouse-id", ""))')"
	[ -n "$warehouse_id" ] || refuse 'catalog did not register the warehouse'
	printf 'ok    Lakekeeper registered the S3 warehouse and rejected invalid credentials\n'

	local written metadata data_file reread
	start_engine
	written="$(run_engine write)"
	printf '%s\n' "$written"
	metadata="$(printf '%s\n' "$written" | sed -n 's/^metadata-location=//p' | head -1)"
	data_file="$(printf '%s\n' "$written" | sed -n 's/^data-file=//p' | head -1)"
	[ -n "$metadata" ] && [ -n "$data_file" ] || refuse 'engine omitted metadata or data file'
	s3_check head "$metadata"
	s3_check head "$data_file"
	printf 'ok    table metadata and Parquet data exist in object storage\n'
	runtime restart "$CATALOG" >/dev/null
	wait_for "$CATALOG" runtime exec "$CATALOG" lakekeeper healthcheck -s
	reread="$(run_engine read)"
	printf '%s\n' "$reread"
	grep -q 'read: 3 rows round-tripped through PyIceberg' <<<"$reread" || refuse 'rows did not survive catalog restart'
	printf 'ok    independent Iceberg client reread rows after catalog restart\n'
	local secret logs name label index
	local -a secret_values=("$ACCESS_KEY" "$SECRET_KEY" "$POSTGRES_PASSWORD" "$ENCRYPTION_KEY")
	local -a secret_labels=('S3 access-key ID' 'S3 secret key' 'database password' 'catalog encryption key')
	for index in "${!secret_values[@]}"; do
		secret="${secret_values[$index]}"
		label="${secret_labels[$index]}"
		for name in "$STORAGE" "$CATALOG"; do
			logs="$(runtime logs "$name" 2>&1)"
			if grep -Fq -- "$secret" <<<"$logs"; then
				refuse "${label} appeared in ${name} logs"
			fi
		done
	done
	printf 'PASS  development Iceberg/S3 round trip (standalone; not release-candidate evidence)\n'
}

# The authorized UBI database uses least-privilege role provisioning and
# packaged extensions. Retain the source fixture contract unchanged.
runtime="$CONTAINER_RUNTIME"
prefix="$PREFIX"
postgres_password="$(python3 -c 'import secrets; print(secrets.token_urlsafe(36))')"
postgres_image="$POSTGRES_IMAGE"
readonly_runtime_args=(--read-only)
no_new_privileges=no-new-privileges
database="$DATABASE"
network="$NETWORK"
repository_root="$CONFORMANCE_ROOT"
source "${CONFORMANCE_ROOT}/lib/postgresql.sh"

main "$@"
