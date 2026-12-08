"""Acquisition: pinned git sources -> immutable raw archive + manifest.

- Every source is pinned to a full commit hash; files are fetched with a blob-less, depth-1 fetch so
  only the requested files are downloaded (no bulk clone of large repositories such as Mutopia).
- Files are written once to   <tier root>/<source_id>/<commit[:12]>/<original path>
  where tier root is data/raw (open_core) or data/restricted/raw (restricted_local, git-ignored).
- One manifest row per file (sources/manifests/<source_id>.jsonl): url, commit, original path,
  SHA-256, size, licence, tier, acquired_at, adapter version. Re-running is a no-op when the file and
  manifest row already exist with the same checksum; an existing file with a different checksum is an
  error (raw files are never overwritten).
- A failure for one item is recorded and does not abort the rest.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

ADAPTER_VERSION = "git-pinned/0.2"
TIER_ROOT = {"open_core": Path("data/raw"), "restricted_local": Path("data/restricted/raw")}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class GitSource:
    source_id: str
    url: str
    commit: str
    licence: str
    tier: str
    items: list[str] = field(default_factory=list)


def _run(cmd, cwd, retries=3):
    delay = 2.0
    for attempt in range(retries):
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        if r.returncode == 0:
            return r
        if attempt < retries - 1:
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"{' '.join(cmd)} failed: {r.stderr[-400:]}")


def fetch_paths(src: GitSource, cache: Path) -> Path:
    """Blob-less depth-1 fetch of the pinned commit, then check out only the requested paths."""
    repo = cache / src.source_id
    if not (repo / ".git").exists():
        repo.mkdir(parents=True, exist_ok=True)
        _run(["git", "init", "-q"], repo)
        _run(["git", "remote", "add", "origin", src.url], repo)
    have = subprocess.run(["git", "cat-file", "-e", f"{src.commit}^{{commit}}"], cwd=repo, capture_output=True)
    if have.returncode != 0:
        _run(["git", "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", src.commit], repo)
    _run(["git", "checkout", "-q", src.commit, "--", *src.items], repo)
    return repo


MUTOPIA_LICENCE_RE = r'(?:license|copyright|mutopiacopyright)\s*=\s*"([^"]+)"'


def resolve_licence(src: GitSource, item_dir: Path) -> str:
    """Per-item licence. For Mutopia the licence is declared in the piece's LilyPond header, which
    may live in an included file (.ly, .ily, .lyi). The `license` field wins over `copyright`."""
    if src.licence != "per-item:mutopia-header":
        return src.licence
    import re

    files = sorted(x for x in item_dir.rglob("*") if x.suffix in (".ly", ".ily", ".lyi")) \
        if item_dir.is_dir() else [item_dir]
    texts = [f.read_text(encoding="utf-8", errors="replace") for f in files]
    for pattern in (r'\blicen[cs]e\s*=\s*"([^"]+)"', MUTOPIA_LICENCE_RE):
        for t in texts:
            m = re.search(pattern, t)
            if m:
                return m.group(1)
    return "UNMARKED"


OPEN_LICENCES = ("Public Domain", "Creative Commons Attribution", "CC0", "CC-BY", "CC BY")


def effective_tier(src_tier: str, licence: str) -> str:
    """An item can only be open if its own licence is open (no NC/ND, not unmarked)."""
    if src_tier != "open_core":
        return src_tier
    import re

    if re.search(r"NonCommercial|NoDerivatives|\bNC\b|\bND\b|UNMARKED", licence) or \
            not licence.startswith(OPEN_LICENCES):
        return "restricted_local"
    return "open_core"


def acquire(src: GitSource, root: Path, cache: Path) -> dict:
    report = {"source": src.source_id, "added": 0, "unchanged": 0, "failed": []}
    tier_root = TIER_ROOT.get(src.tier)
    if tier_root is None:
        report["failed"].append(f"tier {src.tier} is not acquirable")
        return report
    try:
        repo = fetch_paths(src, cache)
    except RuntimeError as e:
        report["failed"].append(str(e))
        return report
    manifest_path = root / "sources" / "manifests" / f"{src.source_id}.jsonl"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if manifest_path.exists():
        for line in manifest_path.read_text().splitlines():
            r = json.loads(line)
            existing[(r["commit"], r["path"])] = r
    new_rows = []
    for item in src.items:
        p = repo / item
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
        if not files:
            report["failed"].append(f"{item}: not found at {src.commit[:12]}")
            continue
        licence = resolve_licence(src, p)
        tier = effective_tier(src.tier, licence)
        for f in files:
            rel = f.relative_to(repo).as_posix()
            dest = root / TIER_ROOT[tier] / src.source_id / src.commit[:12] / rel
            digest = sha256(f)
            if dest.exists():
                if sha256(dest) != digest:
                    report["failed"].append(f"{rel}: archived copy differs; refusing to overwrite")
                    continue
                if (src.commit, rel) in existing:
                    report["unchanged"] += 1
                    continue
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)
                dest.chmod(0o444)
            new_rows.append({
                "source_id": src.source_id, "url": src.url, "commit": src.commit, "path": rel,
                "archive_path": dest.relative_to(root).as_posix(), "sha256": digest,
                "bytes": f.stat().st_size, "licence": licence, "tier": tier, "item": item,
                "acquired_at": datetime.now(UTC).isoformat(timespec="seconds"),
                "adapter": ADAPTER_VERSION,
            })
            report["added"] += 1
    if new_rows:
        with open(manifest_path, "a", encoding="utf-8") as fh:
            for r in new_rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return report


def load_manifest(root: Path) -> dict[tuple[str, str], dict]:
    out = {}
    for mf in sorted((root / "sources" / "manifests").glob("*.jsonl")):
        for line in mf.read_text().splitlines():
            r = json.loads(line)
            out[(r["source_id"], r["path"])] = r
    return out
