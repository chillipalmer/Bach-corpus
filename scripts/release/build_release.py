"""Build a corpus release: regenerate the release documents and the open-tier data bundle.

Usage:
    python scripts/release/build_release.py            # regenerate docs in release/ and build dist/*.zip
    python scripts/release/build_release.py --docs     # regenerate docs only (no bundle)
    python scripts/release/build_release.py --check    # run the tier guards only; exit 1 on any problem
    python scripts/release/build_release.py --draft    # build dist/*-draft.zip for a preview

What it does (configuration in release/release.yaml):
1. Gives every transcription id its tier from the pipeline results files, and every raw file its tier
   and checksum from sources/manifests.
2. Writes release/work_status.csv (one row per catalogue work: open, restricted only, or no data),
   release/omr_review.csv, release/LIMITATIONS.md and release/RELEASE_NOTES.md from their templates.
3. Collects the bundle from tracked files only (`git ls-files`), filters the manifests and the
   transcription index down to open-tier rows, and refuses to build if any file is restricted, traces
   back to a restricted source, or fails its checksum.
4. Writes dist/bach-corpus-v<version>/ with SHA256SUMS and release_manifest.json, and zips it.

The release is re-cut by re-running this script after the open tier changes; nothing in it is
hand-edited except the templates, the data dictionary and release.yaml.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REL = ROOT / "release"
GRADE_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3, "Unverified": 4, None: 5, "": 5}
ANHANG = "BWV Anhang (doubtful, spurious, lost)"


class GuardError(Exception):
    pass


# --------------------------------------------------------------------------- inputs

def git_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def git_commit() -> tuple[str, bool]:
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip())
    return head, dirty


def load_config() -> dict:
    return yaml.safe_load((REL / "release.yaml").read_text())


def load_manifests() -> dict[str, list[dict]]:
    out = {}
    for mf in sorted((ROOT / "sources/manifests").glob("*.jsonl")):
        out[mf.stem] = [json.loads(x) for x in mf.read_text().splitlines() if x.strip()]
    return out


def load_results(cfg: dict) -> tuple[dict[str, dict], list[dict]]:
    """Transcription id -> {tier, source, movement_id, grades, arrangement}; later files override."""
    trans: dict[str, dict] = {}
    movements: dict[str, dict] = {}
    for rel in cfg["results"]:
        p = ROOT / rel
        if not p.exists():
            continue
        layer = p.parent.name
        for m in json.loads(p.read_text())["movements"]:
            movements.setdefault(m["movement_id"], {"movement_id": m["movement_id"], "transcriptions": {}})
            for t in m["transcriptions"]:
                rec = {"id": t["id"], "tier": t.get("tier"), "source": t.get("source"),
                       "movement_id": m["movement_id"], "arrangement": t.get("arrangement"),
                       "grades": t.get("grades") or {}, "layer": layer}
                trans[t["id"]] = rec
                movements[m["movement_id"]]["transcriptions"][t["id"]] = rec
    return trans, list(movements.values())


def load_jsonl(rel: str) -> list[dict]:
    return [json.loads(x) for x in (ROOT / rel).read_text().splitlines() if x.strip()]


def read_csv(rel: str) -> list[dict]:
    p = ROOT / rel
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# --------------------------------------------------------------------------- guards

def tid_of(path: str) -> str:
    return Path(path).name.split(".")[0]


def guard(files: list[str], cfg: dict, trans: dict, manifests: dict) -> list[str]:
    """Return a list of problems; empty means every file may be released."""
    problems = []
    banned = set(cfg.get("restricted_sources") or [])
    rows = {r["archive_path"]: r for rows in manifests.values() for r in rows}
    harmony = {r["harmony_id"]: r for r in read_csv("data/harmony/index.csv")}
    for f in files:
        if "restricted" in f.split("/") or "/restricted" in f or f.startswith("data/cache"):
            problems.append(f"{f}: restricted path")
            continue
        if f.startswith("data/raw/"):
            r = rows.get(f)
            if r is None:
                problems.append(f"{f}: no manifest entry")
            elif r["tier"] != "open_core":
                problems.append(f"{f}: manifest tier {r['tier']}")
            elif r["source_id"] in banned:
                problems.append(f"{f}: from restricted source {r['source_id']}")
            elif hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != r["sha256"]:
                problems.append(f"{f}: checksum differs from manifest")
        elif f.startswith(("data/canonical/", "data/derived/")):
            t = trans.get(tid_of(f))
            if t is None:
                problems.append(f"{f}: transcription not in any results file")
            elif t["tier"] != "open_core":
                problems.append(f"{f}: transcription tier {t['tier']}")
            elif t["source"] in banned:
                problems.append(f"{f}: from restricted source {t['source']}")
        elif f.startswith("data/harmony/H"):
            h = harmony.get(tid_of(f))
            if h is None:
                problems.append(f"{f}: harmony table not in data/harmony/index.csv")
            elif h["tier"] != "open_core" or rows.get(h["raw_path"], {}).get("tier") != "open_core":
                problems.append(f"{f}: harmony table not open tier")
            elif h["source"] in banned:
                problems.append(f"{f}: from restricted source {h['source']}")
    return problems


# --------------------------------------------------------------------------- derived tables

def norm_bwv(b: str) -> str:
    b = (b or "").strip().replace(" ", "")
    m = re.match(r"^(Anh\.)?0*(\d+)([a-z]?)", b)
    return (("Anh." if m.group(1) else "") + m.group(2) + m.group(3)) if m else b


def best(grades: list[str | None]) -> str:
    gs = [g for g in grades if g]
    return min(gs, key=lambda g: GRADE_ORDER.get(g, 9)) if gs else ""


def work_status(movements: list[dict]) -> list[dict]:
    works = load_jsonl("catalogue/works.jsonl")
    omr_rows = {r["transcription"]: r for r in read_csv("reports/omr/omr_works.csv") if r.get("transcription")}
    by_work = defaultdict(list)
    for m in movements:
        by_work[m["movement_id"].split(".")[0]].append(m)
    out = []
    for w in works:
        ts = [t for m in by_work.get(w["id"], []) for t in m["transcriptions"].values()]
        open_ts = [t for t in ts if t["tier"] == "open_core" and not t.get("arrangement")]
        restr = [t for t in ts if t["tier"] == "restricted_local"]
        failed = [t for t in ts if t["tier"] is None]  # conversion failed, no tier recorded
        status = ("open" if open_ts else "restricted_only" if restr else
                  "conversion_failed" if failed else "none")
        omr = [omr_rows[t["id"]] for t in open_ts if t["id"] in omr_rows]
        omr_only = bool(open_ts) and all(t["source"] == "omr_homr" for t in open_ts)
        out.append({
            "work_id": w["id"], "bwv": w.get("bwv", ""), "title": w.get("title", ""),
            "genre": w.get("genre", ""), "authenticity": w.get("authenticity", ""),
            "status": status,
            "coverage": ("partial" if "only chorale movements" in (w.get("notes") or "") else "full") if ts else "",
            "movements_with_data": len(by_work.get(w["id"], [])),
            "open_transcriptions": len(open_ts), "restricted_transcriptions": len(restr),
            "open_sources": ";".join(sorted({t["source"] for t in open_ts})),
            "restricted_sources": ";".join(sorted({t["source"] for t in restr})),
            "best_open_quality": best([t["grades"].get("quality") for t in open_ts]),
            "best_open_voice": best([t["grades"].get("voice") for t in open_ts]),
            "omr_only": "true" if omr_only else "false",
            "omr_grade": best([r.get("quality_grade") for r in omr]) if omr else "",
            "omr_agreement_tobi": (omr[0].get("agreement_tobi") or "") if omr else "",
        })
    return out


WORK_FIELDS = ["work_id", "bwv", "title", "genre", "authenticity", "status", "coverage", "movements_with_data",
               "open_transcriptions", "restricted_transcriptions", "open_sources", "restricted_sources",
               "best_open_quality",
               "best_open_voice", "omr_only", "omr_grade", "omr_agreement_tobi"]
OMR_FIELDS = ["bwv", "bga", "section", "transcription", "quality_grade", "agreement_tobi", "notes", "bars",
              "bar_fill", "broken_ties", "overlaps", "validation_ok", "review_reason"]


def omr_review() -> list[dict]:
    """OMR works whose grade is not A or B: the human review list."""
    out = []
    for r in read_csv("reports/omr/omr_works.csv"):
        g = r.get("quality_grade") or ""
        if r.get("status") != "done" or g in ("A", "B"):
            continue
        has_ref = "agreement_tobi" in r and r.get("agreement_tobi") not in (None, "")
        reason = {"D": "under 90% pitch/onset agreement with an independent transcription",
                  "C": "90-97% agreement, or validation errors",
                  "Unverified": "no independent transcription to compare with"}.get(g, "no grade")
        if g == "C" and not has_ref:
            reason = "validation errors (bar lengths or ties); no independent transcription"
        out.append({k: r.get(k, "") for k in OMR_FIELDS if k != "review_reason"} | {"review_reason": reason})
    first = {"D": 0, "C": 1, "Unverified": 2}
    out.sort(key=lambda r: (first.get(r["quality_grade"], 3),
                            float(r["agreement_tobi"]) if r.get("agreement_tobi") else 9.0, r["bwv"]))
    return out


# --------------------------------------------------------------------------- documents

def md_table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    return "\n".join(lines)


def fill(template: str, blocks: dict[str, str]) -> str:
    def sub(m):
        key = m.group(1)
        if key not in blocks:
            raise KeyError(f"template placeholder {{{{{key}}}}} has no value")
        return blocks[key]
    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def build_blocks(cfg: dict, date: str, ws: list[dict], omr: list[dict], trans: dict, files: list[str]) -> dict:
    listed = [w for w in ws]
    st = Counter(w["status"] for w in listed)
    missing = read_csv("reports/bulk/missing_bwv.csv")
    miss_main = [m for m in missing if m["genre"] != ANHANG]
    miss_anh = [m for m in missing if m["genre"] == ANHANG]

    # restricted-only works by genre
    ro = [w for w in ws if w["status"] == "restricted_only"]
    ro_g = Counter(w["genre"] for w in ro)
    ro_src = Counter(s for w in ro for s in w["restricted_sources"].split(";") if s)
    ro_note = ""
    if ro:
        top, n = ro_src.most_common(1)[0]
        ro_note = f"The source that holds most of these is `{top}` ({n} work{'s' if n != 1 else ''})."
    ro_table = md_table(["Genre", "Works held only in the restricted tier"],
                        [[g, n] for g, n in ro_g.most_common()] + [["**Total**", len(ro)]]) if ro else \
        "None: every work with data has at least one open transcription."

    # missing works
    if not miss_main:
        miss_text = "None."
    elif len(miss_main) <= 60:
        by_g = defaultdict(list)
        for m in miss_main:
            by_g[m["genre"]].append(m["bwv"])
        miss_text = md_table(["Genre", "BWV"], [[g, ", ".join(dict.fromkeys(b))] for g, b in by_g.items()])
    else:
        c = Counter(m["genre"] for m in miss_main)
        miss_text = md_table(["Genre", "Missing works"], [[g, n] for g, n in c.most_common()]) + \
            "\n\nThe full list is in `reports/bulk/missing_bwv.csv`."

    # OMR review
    g = Counter(r["quality_grade"] or "none" for r in omr)
    omr_all = [r for r in read_csv("reports/omr/omr_works.csv") if r.get("status") == "done"]
    g_all = Counter(r.get("quality_grade") or "none" for r in omr_all)
    omr_counts = ", ".join(f"{k} {g_all[k]}" for k in ["A", "B", "C", "D", "Unverified", "none"] if g_all[k])
    has_agree = any(r.get("agreement_tobi") for r in omr)
    hdr = ["BWV", "BGA", "Section", "Grade"] + (["Agreement"] if has_agree else []) + ["Broken ties", "Reason"]
    omr_rows = [[r["bwv"], r["bga"], r["section"], r["quality_grade"]]
                + ([f"{float(r['agreement_tobi']):.1%}" if r.get("agreement_tobi") else "n/a"] if has_agree else [])
                + [r["broken_ties"], r["review_reason"]] for r in omr]
    omr_table = md_table(hdr, omr_rows) if omr_rows else "None."

    # open transcriptions
    open_t = [t for t in trans.values() if t["tier"] == "open_core"]
    src = Counter(t["source"] for t in open_t)
    q = Counter(t["grades"].get("quality") or "none" for t in open_t)
    v = Counter(t["grades"].get("voice") or "none" for t in open_t)
    events = [f for f in files if f.startswith("data/canonical/events/")]
    partial_open = sum(1 for w in ws if w["status"] == "open" and w["coverage"] == "partial")
    partial_text = (f"For {partial_open} works, mostly cantatas, only the four-part chorale movements are present "
                    "(`coverage = partial` in `release/work_status.csv`). " if partial_open else
                    "No work is known to be only partly present. ")
    failed = [w for w in ws if w["status"] == "conversion_failed"]
    n_failed = sum(1 for t in trans.values() if t["tier"] is None)
    failed_text = (f"{n_failed} transcription(s) could not be converted and are not in the release"
                   + (f"; for {len(failed)} work(s) ({', '.join('BWV ' + w['bwv'] for w in failed)}) that leaves no "
                      "data at all (`status = conversion_failed`)." if failed else ".")) if n_failed else \
        "Every transcription converted."
    omr_only = sum(1 for w in ws if w["omr_only"] == "true")
    head, dirty = git_commit()
    return {
        "version": cfg["version"], "date": date, "title": cfg["title"],
        "commit": head[:12] + (" (uncommitted changes)" if dirty else ""),
        "works_total": str(len(ws)), "works_open": str(st["open"]),
        "works_restricted_only": str(st["restricted_only"]), "works_none": str(st["none"]),
        "works_partial_open": str(partial_open), "partial_text": partial_text, "failed_text": failed_text,
        "works_failed": str(len(failed)),
        "not_released_text": ((f"{st['restricted_only']} works whose only transcriptions are under non-commercial "
                               "licences, and " if st["restricted_only"] else "")
                              + f"{len(miss_main)} listed works with no known source "
                              f"(plus {len(miss_anh)} Anhang entries)."), "works_omr_only": str(omr_only),
        "missing_main": str(len(miss_main)), "missing_anhang": str(len(miss_anh)),
        "restricted_only_table": ro_table, "restricted_only_note": ro_note.strip(), "missing_table": miss_text,
        "omr_review_count": str(len(omr)), "omr_grade_counts": omr_counts or "none",
        "omr_d": str(g["D"]), "omr_c": str(g["C"]), "omr_unverified": str(g["Unverified"]),
        "omr_review_table": omr_table,
        "restricted_sources": ", ".join(f"`{s}`" for s in cfg.get("restricted_sources") or []),
        "open_transcriptions": str(len(open_t)), "event_files": str(len(events)),
        "movements_open": str(len({t["movement_id"] for t in open_t})),
        "open_by_source": md_table(["Source", "Open transcriptions"], [[s, n] for s, n in src.most_common()]),
        "quality_counts": ", ".join(f"{k} {q[k]}" for k in ["A", "B", "C", "D", "Unverified", "none"] if q[k]),
        "voice_counts": ", ".join(f"{k} {v[k]}" for k in ["A", "B", "C", "none"] if v[k]),
    }


def write_docs(cfg: dict, date: str, trans: dict, movements: list[dict], files: list[str]) -> dict:
    ws = work_status(movements)
    write_csv(REL / "work_status.csv", ws, WORK_FIELDS)
    omr = omr_review()
    write_csv(REL / "omr_review.csv", omr, OMR_FIELDS)
    blocks = build_blocks(cfg, date, ws, omr, trans, files)
    for name in ("LIMITATIONS", "RELEASE_NOTES", "BUNDLE_README"):
        tpl = (REL / "templates" / f"{name}.md").read_text()
        out = REL / f"{name}.md" if name != "BUNDLE_README" else None
        text = fill(tpl, blocks)
        if out:
            out.write_text(text)
        else:
            blocks["_bundle_readme"] = text
    return blocks


# --------------------------------------------------------------------------- bundle

def collect(cfg: dict, tracked: list[str]) -> list[str]:
    inc = cfg["include"]
    tracked_set = set(tracked)
    out = []
    for f in inc.get("files", []):
        if f.startswith("release/") or f in tracked_set or (ROOT / f).exists():
            out.append(f)
        else:
            raise GuardError(f"{f}: listed in release.yaml but missing")
    for d in inc.get("dirs", []):
        out += [f for f in tracked if f.startswith(d.rstrip("/") + "/")]
    return sorted(set(out))


def build_bundle(cfg: dict, date: str, files: list[str], manifests: dict, trans: dict, blocks: dict,
                 draft: bool = False) -> Path:
    name = f"bach-corpus-v{cfg['version']}" + ("-draft" if draft else "")
    dist = ROOT / "dist"
    out = dist / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for f in files:
        dst = out / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, dst)
    banned = set(cfg.get("restricted_sources") or [])
    # filtered: manifests with open rows only
    (out / "sources/manifests").mkdir(parents=True, exist_ok=True)
    for sid, rows in manifests.items():
        keep = [r for r in rows if r["tier"] == "open_core" and r["source_id"] not in banned]
        if keep:
            (out / f"sources/manifests/{sid}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep))
    # filtered: transcription index with open rows only
    rows = read_csv("reports/bulk/transcriptions.csv")
    if rows:
        keep = [r for r in rows if r["tier"] == "open_core" and r["source"] not in banned]
        (out / "reports/bulk").mkdir(parents=True, exist_ok=True)
        write_csv(out / "reports/bulk/transcriptions.csv", keep, list(rows[0].keys()))
    (out / "README.md").write_text(blocks["_bundle_readme"])
    # final guard on what actually landed in the bundle
    landed = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    for p in landed:
        if p.startswith("sources/manifests/"):
            for r in load_jsonl_path(out / p):
                if r["tier"] != "open_core" or r["source_id"] in banned:
                    raise GuardError(f"bundle manifest {p} has a restricted row")
    head, dirty = git_commit()
    meta = {"name": name, "version": cfg["version"], "title": cfg["title"], "date": date,
            "git_commit": head, "git_dirty": dirty, "files": len(landed),
            "bytes": sum((out / p).stat().st_size for p in landed),
            "open_transcriptions": int(blocks["open_transcriptions"]),
            "works": {k: int(blocks[f"works_{k}"]) for k in ("total", "open", "restricted_only", "none")},
            "excluded_sources": sorted(banned),
            "licences": {"code": "MIT", "data": "CC BY-SA 4.0 (per-file upstream licences in sources/manifests)"}}
    (out / "release_manifest.json").write_text(json.dumps(meta, indent=2) + "\n")
    landed.append("release_manifest.json")
    sums = "".join(f"{hashlib.sha256((out / p).read_bytes()).hexdigest()}  {p}\n" for p in sorted(landed))
    (out / "SHA256SUMS").write_text(sums)
    zpath = dist / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(landed + ["SHA256SUMS"]):
            z.write(out / p, f"{name}/{p}")
    return zpath


def load_jsonl_path(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


# --------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docs", action="store_true", help="regenerate release documents only")
    ap.add_argument("--check", action="store_true", help="run the tier guards only")
    ap.add_argument("--draft", action="store_true",
                    help="name the bundle -draft (a preview, not for publishing)")
    args = ap.parse_args(argv)
    cfg = load_config()
    date = str(cfg.get("date") or dt.date.today().isoformat())
    tracked = git_files()
    manifests = load_manifests()
    trans, movements = load_results(cfg)
    files = collect(cfg, tracked)
    problems = guard([f for f in files if not f.startswith("release/")], cfg, trans, manifests)
    if problems:
        print(f"{len(problems)} file(s) may not be released:", file=sys.stderr)
        for p in problems[:50]:
            print("  " + p, file=sys.stderr)
        return 1
    if args.check:
        print(f"guards passed: {len(files)} files")
        return 0
    blocks = write_docs(cfg, date, trans, movements, tracked)
    print("docs written: release/LIMITATIONS.md, RELEASE_NOTES.md, work_status.csv, omr_review.csv")
    if args.docs:
        return 0
    zpath = build_bundle(cfg, date, files, manifests, trans, blocks, draft=args.draft)
    print(f"bundle: {zpath.relative_to(ROOT)} ({zpath.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
