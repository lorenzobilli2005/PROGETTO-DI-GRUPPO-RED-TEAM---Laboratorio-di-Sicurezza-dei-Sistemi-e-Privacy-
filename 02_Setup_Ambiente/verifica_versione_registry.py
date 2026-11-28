"""Read-only verification of an OWASP Juice Shop OCI image in Docker Hub.

Fetches index manifests, one linux/amd64 manifest, and its small image config.
It never requests filesystem layers or creates a local Docker image/container.
The registry Bearer token is held only in process memory and never logged.
"""

from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPOSITORY = "bkimminich/juice-shop"
HISTORIC_DIGEST = "sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e"
TAG = "v20.2.0"
REGISTRY_BASE = f"https://registry-1.docker.io/v2/{REPOSITORY}/"
TOKEN_URL = (
    "https://auth.docker.io/token?service=registry.docker.io"
    f"&scope=repository:{REPOSITORY}:pull"
)
ACCEPT = ", ".join(
    (
        "application/vnd.oci.image.index.v1+json",
        "application/vnd.docker.distribution.manifest.list.v2+json",
        "application/vnd.oci.image.manifest.v1+json",
        "application/vnd.docker.distribution.manifest.v2+json",
    )
)
LOG_DIR = Path(__file__).resolve().parents[1] / "06_Logs_Output"
PREFIX = "registry_2026-10-15"


def sha256_digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def fetch_json(url: str, token: str, expected_digest: str | None = None):
    request = urllib.request.Request(
        url,
        headers={"Authorization": "Bearer " + token, "Accept": ACCEPT},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read()
        content_digest = response.headers.get("Docker-Content-Digest")
        metadata = {
            "requestedUrl": url,
            "httpStatus": response.status,
            "contentType": response.headers.get("Content-Type"),
            "dockerContentDigest": content_digest,
            "responseDate": response.headers.get("Date"),
            "bodyBytes": len(body),
            "bodySHA256": sha256_digest(body),
            "expectedDescriptorDigest": expected_digest,
        }
    if expected_digest and metadata["bodySHA256"] != expected_digest:
        raise ValueError(f"Unexpected content digest for {url}")
    if content_digest and metadata["bodySHA256"] != content_digest:
        raise ValueError(f"Registry header/content digest mismatch for {url}")
    return json.loads(body), body, metadata


def write_bytes(name: str, body: bytes):
    (LOG_DIR / name).write_bytes(body)


def main():
    start_utc = datetime.now(timezone.utc).isoformat()
    start_local = datetime.now().astimezone().isoformat()
    token = json.load(urllib.request.urlopen(TOKEN_URL, timeout=30))["token"]

    historic_index, historic_bytes, historic_meta = fetch_json(
        REGISTRY_BASE + "manifests/" + HISTORIC_DIGEST,
        token,
        HISTORIC_DIGEST,
    )
    candidates = [
        item for item in historic_index["manifests"]
        if item.get("platform", {}).get("os") == "linux"
        and item.get("platform", {}).get("architecture") == "amd64"
    ]
    if len(candidates) != 1:
        raise ValueError(f"Expected exactly one linux/amd64 image, got {len(candidates)}")
    child_digest = candidates[0]["digest"]
    amd64_manifest, manifest_bytes, manifest_meta = fetch_json(
        REGISTRY_BASE + "manifests/" + child_digest,
        token,
        child_digest,
    )
    config_digest = amd64_manifest["config"]["digest"]
    config_data, config_bytes, config_meta = fetch_json(
        REGISTRY_BASE + "blobs/" + config_digest,
        token,
        config_digest,
    )
    if len(config_bytes) != amd64_manifest["config"]["size"]:
        raise ValueError("Config blob size disagrees with image manifest")
    tag_index, tag_bytes, tag_meta = fetch_json(
        REGISTRY_BASE + "manifests/" + TAG,
        token,
    )
    tag_digest = tag_meta["dockerContentDigest"]
    if not tag_digest:
        raise ValueError("Tag response has no Docker-Content-Digest header")

    labels = config_data.get("config", {}).get("Labels") or {}
    result = {
        "startedUtc": start_utc,
        "startedLocal": start_local,
        "finishedUtc": datetime.now(timezone.utc).isoformat(),
        "repository": REPOSITORY,
        "registryTokenRequestUrl": TOKEN_URL,
        "registryTokenStored": False,
        "networkScope": "OCI index, linux/amd64 image manifest, image config blob, and tag index only; no filesystem layers",
        "historicIndexDigest": HISTORIC_DIGEST,
        "linuxAmd64ManifestDigest": child_digest,
        "linuxAmd64ConfigDigest": config_digest,
        "imageConfigCreated": config_data.get("created"),
        "imageVersionLabel": labels.get("org.opencontainers.image.version"),
        "imageRevisionLabel": labels.get("org.opencontainers.image.revision"),
        "comparisonTag": TAG,
        "comparisonTagIndexDigestAtCheck": tag_digest,
        "comparisonTagDiffersFromHistoric": tag_digest != HISTORIC_DIGEST,
        "responses": {
            "historicIndex": historic_meta,
            "linuxAmd64Manifest": manifest_meta,
            "linuxAmd64Config": config_meta,
            "comparisonTagIndex": tag_meta,
        },
    }
    if result["imageVersionLabel"] != "20.2.0":
        raise ValueError("Image version label does not equal 20.2.0")
    if result["imageRevisionLabel"] != "5658473":
        raise ValueError("Image revision label differs from official release commit")

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    write_bytes(PREFIX + "_historic_index.json", historic_bytes)
    write_bytes(PREFIX + "_linux_amd64_manifest.json", manifest_bytes)
    write_bytes(PREFIX + "_linux_amd64_config.json", config_bytes)
    write_bytes(PREFIX + "_tag_v20.2.0_index.json", tag_bytes)
    (LOG_DIR / (PREFIX + "_verification.json")).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "historicIndexDigest": result["historicIndexDigest"],
        "imageVersionLabel": result["imageVersionLabel"],
        "imageRevisionLabel": result["imageRevisionLabel"],
        "imageConfigCreated": result["imageConfigCreated"],
        "comparisonTagIndexDigestAtCheck": tag_digest,
        "evidenceDirectory": str(LOG_DIR),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
