#!/usr/bin/env bash
# Source: datopsis/seaweedfs-ubi
# Path: tests/iceberg.sh
# Commit: f14386e430e14f79cc5e89869d8d36b1ed82f31e
# Changes: Normalize endpoint/credential contract; Extract storage fixture configuration and startup only.
IMAGE="${IMAGE:-localhost/seaweedfs-ubi:development}"

seed_s3_config() {
	local seeder
	runtime volume create "$CONFIG_VOLUME" >/dev/null
	seeder="$(runtime create -v "${CONFIG_VOLUME}:/cfg" "$IMAGE" version)"
	"$PYTHON" - "$ACCESS_KEY" "$SECRET_KEY" <<-'PYTHON' | runtime cp - "${seeder}:/cfg"
		import io, json, sys, tarfile
		config = {"identities": [{
		    "name": "iceberg",
		    "credentials": [{"accessKey": sys.argv[1], "secretKey": sys.argv[2]}],
		    "actions": ["Admin", "Read", "Write", "List", "Tagging"],
		}]}
		data = json.dumps(config).encode()
		buffer = io.BytesIO()
		with tarfile.open(fileobj=buffer, mode="w") as archive:
		    info = tarfile.TarInfo("s3.json")
		    info.size = len(data)
		    info.mode = 0o640
		    info.uid = 1000
		    info.gid = 0
		    archive.addfile(info, io.BytesIO(data))
		sys.stdout.buffer.write(buffer.getvalue())
	PYTHON
	runtime rm -f "$seeder" >/dev/null
}

adapter_start_storage() {
	seed_s3_config
	runtime run -d --name "$STORAGE" --network "$NETWORK" --network-alias "$STORAGE" \
		--read-only --cap-drop=ALL --security-opt=no-new-privileges \
		-v "${DATA_VOLUME}:/data" -v "${CONFIG_VOLUME}:/etc/seaweedfs:ro" \
		-p 127.0.0.1::8333 \
		-e SEAWEEDFS_UBI_STANDALONE=true \
		"$IMAGE" mini -dir=/data -s3.config=/etc/seaweedfs/s3.json >/dev/null
	local s3_binding
	s3_binding="$(runtime port "$STORAGE" 8333/tcp)"
	S3_ENDPOINT="http://127.0.0.1:${s3_binding##*:}"
}
