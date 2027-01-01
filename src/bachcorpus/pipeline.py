"""Pilot pipeline: acquire -> convert -> validate -> cross-verify -> grade -> report.

Driven by a YAML config (see pilot/pilot.yaml). Outputs:
- data/raw/... and data/restricted/raw/...                 immutable archive (via acquire.py)
- data/canonical/events/<T>.tsv                              open-tier event tables
- data/derived/voices_musicxml/<T>.musicxml                  open-tier voice-separated MusicXML
- data/restricted/canonical/events/<T>.tsv                   restricted-tier (git-ignored)
- reports/pilot/*.json|md                                    validation, comparison, grades
Restricted note content never leaves data/restricted; reports contain only statistics and locations.
"""

from __future__ import annotations

import json
import posixpath
from dataclasses import dataclass
from pathlib import Path

import yaml

from .acquire import GitSource, acquire, load_manifest
from .compare import compare
from .events import write_events
from .validate import validate


@dataclass
class Ctx:
    root: Path
    cache: Path
    config: dict


def load_config(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def sources_with_items(cfg: dict) -> list[GitSource]:
    items: dict[str, list[str]] = {}
    for mv in cfg["movements"]:
        for t in mv["transcriptions"]:
            items.setdefault(t["source"], [])
            if t["item"] not in items[t["source"]]:
                items[t["source"]].append(t["item"])
    out = []
    for sid, s in cfg["sources"].items():
        if sid in items:
            out.append(GitSource(sid, s["url"], s["commit"], s["licence"], s["tier"], items[sid]))
    return out


def run_acquire(ctx: Ctx) -> list[dict]:
    return [acquire(s, ctx.root, ctx.cache) for s in sources_with_items(ctx.config)]


def convert(fmt: str, path: Path, tid: str, opts: dict | None = None):
    opts = opts or {}
    if fmt == "kern":
        from .kern import parse_kern
        return parse_kern(path, tid)
    if fmt == "mscx":
        from .mscx import parse_mscx
        return parse_mscx(path, tid)
    if fmt == "ms3-notes-tsv":
        from .mscx import parse_notes_tsv
        return parse_notes_tsv(path, tid)
    if fmt == "lilypond":
        from .lily import parse_ly
        ev, meta = parse_ly(path, tid, exclude_staves=tuple(opts.get("exclude_staves", ())),
                            score_no=opts.get("score_no"), cache_dir=opts.get("_lily_cache"))
        if len(meta.get("scores", [])) > 1 and opts.get("score_no") is None:
            meta["warnings"].append(f"file contains {len(meta['scores'])} \\score blocks; all were read")
        return ev, meta
    if fmt == "omr-pages":
        from .omr import parse_omr_pages
        return parse_omr_pages(path, tid)
    if fmt == "musicxml-set":
        from .fileset import parse_file_set
        return parse_file_set(path, tid)
    if fmt in ("musicxml", "mxl"):
        from .m21 import parse_music21
        return parse_music21(path, tid, sounding_pitch=bool(opts.get("sounding_pitch")),
                             overrides=opts.get("part_shifts"))
    raise ValueError(f"unknown format {fmt}")


def archived_path(ctx: Ctx, manifest: dict, t: dict) -> tuple[Path, str, str]:
    file_rel = t["item"] if "file" not in t else posixpath.normpath(f"{t['item']}/{t['file']}")
    row = manifest.get((t["source"], file_rel))
    if row is None:
        raise FileNotFoundError(f"{t['source']}:{file_rel} not in manifest (acquire first)")
    return ctx.root / row["archive_path"], row["tier"], row["licence"]


def run_pilot(ctx: Ctx, jobs: int = 1) -> dict:
    """Process every movement (convert, validate, compare, grade). Movements are independent, so
    with jobs > 1 they run in parallel worker processes; output order follows the config."""
    manifest = load_manifest(ctx.root)
    mvs = ctx.config["movements"]
    if jobs <= 1:
        out = [process_movement(ctx, manifest, mv) for mv in mvs]
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=jobs) as ex:
            out = list(ex.map(process_movement, [ctx] * len(mvs), [manifest] * len(mvs), mvs, chunksize=4))
    return {"movements": out}


def process_movement(ctx: Ctx, manifest: dict, mv: dict) -> dict:
    mres = {"movement_id": mv["id"], "bwv": mv.get("bwv"), "title": mv["title"],
            "nominal_voices": mv.get("nominal_voices"), "transcriptions": [], "comparisons": []}
    loaded = {}
    for t in mv["transcriptions"]:
        tres = {"id": t["id"], "source": t["source"], "format": t["format"],
                "lineage": t.get("lineage") or ctx.config["sources"][t["source"]].get("lineage", t["source"]),
                **{k: t[k] for k in ("arrangement", "match_status", "score_no") if k in t}}
        try:
            path, tier, licence = archived_path(ctx, manifest, t)
            events, meta = convert(t["format"], path, t["id"], {**t, "_lily_cache": ctx.cache.parent / "lily"})
            tres.update(tier=tier, licence=licence)
            tres["validation"] = validate(events, mv.get("nominal_voices"))
            if meta.get("errors"):
                tres["validation"]["errors"] = [f"conversion: {x}" for x in meta["errors"][:20]] + \
                    tres["validation"]["errors"]
                tres["validation"]["ok"] = False
            tres["conversion_warnings"] = meta.get("warnings", [])[:20]
            base = ctx.root / ("data" if tier == "open_core" else "data/restricted")
            write_events(events, base / "canonical" / "events" / f"{t['id']}.tsv")
            if tier == "open_core":
                from .musicxml import write_musicxml
                try:
                    tres["musicxml_warnings"] = write_musicxml(
                        events, ctx.root / "data/derived/voices_musicxml" / f"{t['id']}.mxl",
                        title=f"{mv['title']} [{t['id']}]")
                except Exception as exc:  # noqa: BLE001
                    tres["musicxml_warnings"] = [f"failed: {exc}"]
            loaded[t["id"]] = events
        except Exception as exc:  # noqa: BLE001  (one failure must not stop the pilot)
            tres["error"] = f"{type(exc).__name__}: {exc}"
        mres["transcriptions"].append(tres)
    ids = [t["id"] for t in mv["transcriptions"] if t["id"] in loaded]
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            c = compare(loaded[a], loaded[b])
            c.update(a=a, b=b)
            mres["comparisons"].append(c)
    for tres in mres["transcriptions"]:
        if "validation" in tres:
            tres["grades"] = grade(tres, mres)
            maybe_separate(ctx, tres, mres, loaded.get(tres["id"]))
    return mres


def maybe_separate(ctx: Ctx, tres: dict, mres: dict, events) -> None:
    """Open transcriptions whose engraved voices are not grade A get an additional, clearly
    labelled inferred voice layer (voice ids sep1..sepN, voice_source "inferred"). The canonical
    event table keeps the engraved voices untouched."""
    nominal = mres.get("nominal_voices")
    if events is None or tres.get("tier") != "open_core" or not nominal or tres["grades"]["voice"] == "A":
        return
    from .voicesep import separate
    sep, meta = separate(events, nominal)
    write_events(sep, ctx.root / "data/derived/voices_separated" / f"{tres['id']}.tsv")
    tres["voice_separation"] = {"layer": f"data/derived/voices_separated/{tres['id']}.tsv",
                                "voices": nominal, "overflow_notes": meta["overflow_notes"],
                                "method": "bachcorpus.voicesep (streaming assignment, tuned defaults)"}


def grade(tres: dict, mres: dict) -> dict:
    """Pilot grading rubric (documented in docs/phase1/06-pilot-report.md).

    Voice grade: A = main voice count equals the catalogue and >=99% of notes have explicit voice
    identity and cross-source voice consistency (where measured) >= 0.98; B = voices explicit but count
    or consistency off; C = voices ambiguous / must be inferred.
    Quality grade: A = no validation errors and >=99.5% pitch/onset agreement with an independent
    transcription and no timeline drift (see compare.py; drift caps the grade at B);
    B = no errors and >=97%; C = errors or <97%; Unverified = no independent comparison.
    """
    v = tres["validation"]
    nominal = mres.get("nominal_voices")
    n = max(v["n_notes"], 1)
    explicit = v["voice_source"].get("explicit", 0) / n
    lineage = {t["id"]: t.get("lineage") for t in mres["transcriptions"]}
    # only comparisons with an independent transcription (different encoding lineage) verify anything
    comps = [c for c in mres["comparisons"] if tres["id"] in (c["a"], c["b"])
             and (lineage.get(c["a"]) is None or lineage.get(c["a"]) != lineage.get(c["b"]))]
    best = max(comps, key=lambda c: c["pitch_onset_agreement"], default=None)
    count_ok = nominal is None or len(v["main_voices"]) == nominal
    # Voice consistency only counts against this transcription when the partner is itself a
    # trustworthy voice reference (explicit voices, voice count equal to the catalogue).
    others = {t["id"]: t for t in mres["transcriptions"] if "validation" in t}
    ref_vcs = []
    for c in comps:
        pid = c["b"] if c["a"] == tres["id"] else c["a"]
        pv = others[pid]["validation"]
        p_explicit = pv["voice_source"].get("explicit", 0) / max(pv["n_notes"], 1)
        if p_explicit >= 0.99 and (nominal is None or len(pv["main_voices"]) == nominal) and \
                c["voice_consistency"] is not None:
            ref_vcs.append(c["voice_consistency"])
    vc = max(ref_vcs) if ref_vcs else None
    if explicit >= 0.99 and count_ok and (vc is None or vc >= 0.98):
        vg = "A"
    elif explicit >= 0.9 and (vc is None or vc >= 0.9):
        vg = "B"
    else:
        vg = "C"
    if best is None:
        qg = "Unverified" if v["ok"] else "C"
    elif v["ok"] and best["pitch_onset_agreement"] >= 0.995:
        qg = "A"
    elif v["ok"] and best["pitch_onset_agreement"] >= 0.97:
        qg = "B"
    elif best["pitch_onset_agreement"] >= 0.9:
        qg = "C"
    else:
        qg = "D"
    drift = bool(best and best.get("alignment") == "drift-tolerant")
    if drift and qg == "A":
        qg = "B"  # notes agree but the timelines drift apart somewhere: a real discrepancy to locate
    return {"timeline_drift": drift,"voice": vg, "quality": qg, "explicit_voice_share": round(explicit, 4),
            "best_agreement": best["pitch_onset_agreement"] if best else None,
            "voice_consistency": vc, "main_voice_count": len(v["main_voices"])}


def save_results(ctx: Ctx, results: dict) -> Path:
    """Full results (with note-level examples) go to the git-ignored restricted folder; the public
    file keeps statistics and locations only."""
    import copy

    out = ctx.root / ctx.config.get("report_dir", "reports/pilot")
    results_file = ctx.config.get("results_file", "pilot_results.json")
    (out / "restricted").mkdir(parents=True, exist_ok=True)
    (out / "restricted" / "results_full.json").write_text(
        json.dumps(results, indent=1, default=str, ensure_ascii=False))
    public = copy.deepcopy(results)
    for m in public["movements"]:
        for c in m["comparisons"]:
            c.pop("examples", None)
    (out / results_file).write_text(json.dumps(public, indent=1, default=str, ensure_ascii=False))
    return out
