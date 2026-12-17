from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import urllib.request

from src.config import raw_dir, sources


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_all(force: bool = False) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    timeout = int(os.getenv("REQUEST_TIMEOUT_SEC", "60"))
    manifest_path = raw_dir / "manifest.json"
    existing = {}
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))

    records = {}
    for fname, meta in sources.items():
        dest = raw_dir / fname
        prev = existing.get(fname, {})
        if force or not dest.exists() or dest.stat().st_size == 0:
            print(f"fetching {fname} ...")
            req = urllib.request.Request(
                meta["url"],
                headers={"Accept": meta["accept"], "User-Agent": "imdx-electricity-panel/1.0"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                last_mod = resp.headers.get("Last-Modified", "")
                etag = resp.headers.get("ETag", "")
            dest.write_bytes(data)
            retrieved_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            print(f"using cached {fname}")
            last_mod = prev.get("last_modified", "")
            etag = prev.get("etag", "")
            retrieved_at = prev.get("retrieved_at_utc") or datetime.fromtimestamp(
                dest.stat().st_mtime, tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ")

        records[fname] = {
            "source_name": meta["name"],
            "url": meta["url"],
            "licence": meta["licence"],
            "retrieved_at_utc": retrieved_at,
            "last_modified": last_mod,
            "etag": etag,
            "bytes": dest.stat().st_size,
            "sha256": sha256_file(dest),
        }

    manifest_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"wrote {manifest_path}")
    return manifest_path


if __name__ == "__main__":
    force_flag = os.getenv("FORCE_FETCH", "0") == "1"
    fetch_all(force=force_flag)
