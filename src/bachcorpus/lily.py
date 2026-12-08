"""LilyPond (.ly) -> Event, by running LilyPond itself with an event-logging engraver.

LilyPond has no MusicXML export, and third-party .ly parsers do not evaluate LilyPond's language
(variables, \\relative, \\repeat, music functions). Letting LilyPond interpret the file and logging
what its engravers receive gives exact rational time, spelled pitch and the Voice/Staff contexts.

Steps: copy the piece directory to a scratch dir (raw files stay untouched) -> convert-ly -> lilypond
with -dinclude-settings=event-logger.ly -> parse the TSV.

Voice identity: a LilyPond Voice context. Named voices (\\new Voice = "soprano", or the "one"/"two"
voices created by << { } \\\\ { } >>) keep their name; anonymous contexts get an ordinal. Temporary
<< \\\\ >> voices may represent different contrapuntal lines in different bars, so voice_source is
`explicit` for named voices that persist through the movement and `ambiguous` otherwise (decided in
`assign_voice_sources`).
"""

from __future__ import annotations

import os
import json
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from .events import Event, midi_from_spelling

LOGGER = Path(__file__).parent / "lilypond" / "event-logger.ly"
STEPS = "CDEFGAB"
ORN = {"trill": "trill", "prall": "mordent_upper", "mordent": "mordent", "turn": "turn",
       "reverseturn": "inverted_turn", "prallprall": "trill_short", "upprall": "ornament",
       "downprall": "ornament", "prallmordent": "ornament", "lineprall": "ornament"}
ARTS = {"staccato", "staccatissimo", "tenuto", "accent", "marcato", "portato", "espressivo"}


def _find_version(workdir: Path, ly_file: Path) -> str | None:
    pat = re.compile(r'\\version\s+"([\d.]+)"')
    m = pat.search(ly_file.read_text(errors="replace"))
    if m:
        return m.group(1)
    for f in sorted(workdir.rglob("*version*")) + sorted(workdir.rglob("*.ily")):
        if f.is_file():
            m = pat.search(f.read_text(errors="replace"))
            if m:
                return m.group(1)
    return None


def run_lilypond(ly_file: Path, workdir: Path, timeout: int = 300) -> tuple[Path, list[str]]:
    """Run convert-ly + lilypond on a copy; return path to events TSV and log lines."""
    log: list[str] = []
    vmain = _find_version(workdir, ly_file)
    own_v = re.search(r"\\version\s+\"", ly_file.read_text(errors="replace"))
    cv = subprocess.run(["convert-ly", "-e"] + ([] if own_v or not vmain else [f"--from={vmain}"]) + [str(ly_file)],
                        cwd=workdir, capture_output=True, text=True)
    # Included files are converted too; files without their own \version use the main file's version.
    for f in sorted(x for x in workdir.rglob("*") if x.suffix in (".ly", ".ily", ".lyi") and x != ly_file):
        has_v = re.search(r"\\version\s+\"", f.read_text(errors="replace"))
        if has_v or vmain:
            args = ["convert-ly", "-e"] + ([] if has_v else [f"--from={vmain}"]) + [str(f)]
            subprocess.run(args, cwd=f.parent, capture_output=True, text=True)
    if cv.returncode != 0 and not vmain:
        # convert-ly stops at the last rule it can apply; LilyPond may still read the file correctly,
        # so this is a warning. Real failures show up as LilyPond errors or as cross-source mismatches.
        last = [ln for ln in cv.stderr.splitlines() if ln.strip()][-4:]
        log.append("convert-ly incomplete: " + " / ".join(last))
    out = workdir / "events.tsv"
    env = dict(os.environ, BACHCORPUS_EVENTS=str(out))
    r = subprocess.run(
        ["lilypond", f"-dinclude-settings={LOGGER}", "-dbackend=null", "-o", str(workdir / "out"),
         str(ly_file)],
        cwd=workdir, capture_output=True, text=True, env=env, timeout=timeout,
    )
    # -dbackend=null makes LilyPond fail *after* engraving when it tries to write output; that
    # error (init.ly ... output-stencils) is expected and ignored.
    benign = ("output-stencils", "init.ly:", "Guile signaled an error")
    errs = [ln for ln in r.stderr.splitlines() if " error: " in ln and not any(b in ln for b in benign)]
    warns = [ln for ln in r.stderr.splitlines() if " warning: " in ln]
    log.extend(warns[:10])
    return out, log, errs[:20]


def parse_logger_tsv(tsv: Path, transcription_id: str, score_no: int | None = None,
                     exclude_staves: tuple[str, ...] = ()) -> list[Event]:
    events: list[Event] = []
    instances: dict[str, set[str]] = defaultdict(set)
    detached: dict[tuple[str, str], list[str]] = defaultdict(list)  # (voice ctx, moment) -> post-events
    keys: list[tuple[str, str]] = []
    staff_ord: dict[str, int] = {}
    anon: dict[str, str] = {}
    seq = 0
    for line in tsv.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if len(f) < 17:
            continue
        (sno, kind, now, grace, mpos, bar, dur, nn, alt, octv, vid, vaddr, sid, saddr, inst, arts,
         loc) = f[:17]
        if score_no is not None and int(sno) != score_no:
            continue
        if sid and sid in exclude_staves:
            continue
        if kind in ("art", "tie"):
            detached[(vaddr, now + "|" + grace)].append(arts)
            continue
        skey = sid or saddr
        if skey not in staff_ord:
            staff_ord[skey] = len(staff_ord) + 1
        st = staff_ord[skey]
        if not vid:
            if vaddr not in anon:
                anon[vaddr] = f"anon{len(anon) + 1}"
            vid = anon[vaddr]
        instances[f"st{st}:{vid}"].add(vaddr)
        is_grace = grace not in ("0/1", "0")
        art_list = [a for a in arts.split(",") if a]
        ev = Event(
            transcription_id=transcription_id, seq=seq, part_id=f"st{st}", staff=sid or f"#{st}",
            voice_id=f"st{st}:{vid}", voice_source="explicit", measure_label=bar or None,
            measure_index=int(bar) if bar else 0, onset=Fraction(now),
            duration=Fraction(0) if is_grace else Fraction(dur), metric_position=Fraction(mpos) if mpos else None,
            is_rest=(kind == "rest"), is_grace=is_grace, provenance=loc,
        )
        if kind == "note" and nn != "":
            step = STEPS[int(nn)]
            alter2 = Fraction(alt) * 2
            if alter2.denominator != 1:
                ev.warnings.append(f"microtonal alteration {alt}")
            ev.step, ev.alter, ev.octave = step, int(alter2), int(octv)
            ev.midi = midi_from_spelling(step, ev.alter, ev.octave)
            if len(f) > 17 and f[17]:
                ev.warnings.append(f"transposing instrument: written pitch shifted {f[17]} semitones to concert pitch")
            if "TieEvent" in art_list:
                ev.tie = "start"
            ev.ornaments = [ORN[a] for a in art_list if a in ORN]
            ev.articulations = [a for a in art_list if a in ARTS]
            ev.fermata = "fermata" in art_list
        events.append(ev)
        keys.append((vaddr, now + "|" + grace))
        seq += 1
    _attach_detached(events, keys, detached)
    _close_ties(events)
    assign_voice_sources(events, instances)
    return events


def _attach_detached(events: list[Event], keys: list[tuple[str, str]], detached) -> None:
    for e, key in zip(events, keys, strict=True):
        if e.is_rest or key not in detached:
            continue
        for a in detached[key]:
            if a == "TieEvent":
                e.tie = "start"
            elif a in ORN:
                e.ornaments.append(ORN[a])
            elif a == "fermata":
                e.fermata = True
            elif a in ARTS:
                e.articulations.append(a)


def _close_ties(events: list[Event]) -> None:
    """LilyPond marks only tie starts; mark the receiving note as stop/continue."""
    open_ties: dict[tuple, Event] = {}
    for e in sorted(events, key=lambda x: (x.onset, x.seq)):
        if e.is_rest or e.midi is None:
            continue
        key = (e.voice_id, e.midi, e.onset)
        if key in open_ties:
            e.tie = "continue" if e.tie == "start" else "stop"
            del open_ties[key]
        if e.tie in ("start", "continue"):
            open_ties[(e.voice_id, e.midi, e.end)] = e


def assign_voice_sources(events: list[Event], instances: dict[str, set[str]] | None = None) -> None:
    """A voice is `explicit` only if one LilyPond Voice context carries it through most of the piece.

    Voices stitched together from several temporary contexts (typically << { } \\\\ { } >> passages,
    where "1"/"2" may be different contrapuntal lines in different bars) or short-lived contexts are
    `ambiguous`: the notes are right, but which fugal voice they belong to must be inferred later.
    """
    by_voice = defaultdict(list)
    for e in events:
        by_voice[e.voice_id].append(e)
    total_end = max((e.end for e in events), default=Fraction(0))
    for vid, evs in by_voice.items():
        span = max(e.end for e in evs) - min(e.onset for e in evs)
        n_inst = len(instances.get(vid, ())) if instances else 1
        if n_inst > 1 or (total_end and span < total_end / 2):
            for e in evs:
                e.voice_source = "ambiguous"


def _dir_digest(d: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    for f in sorted(x for x in d.rglob("*") if x.is_file()):
        h.update(str(f.relative_to(d)).encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def lily_log(ly_file: Path, cache_dir: Path | None = None) -> tuple[str | None, list[str], list[str], str]:
    """Run LilyPond with the event logger and return (tsv_text, warnings, errors, tmp_prefix).
    With cache_dir, results are cached by a digest of the piece directory plus the file name."""
    key = None
    if cache_dir is not None:
        import hashlib
        tool = hashlib.sha256(LOGGER.read_bytes() + Path(__file__).read_bytes()).hexdigest()[:8]
        key = f"{_dir_digest(ly_file.parent)[:24]}-{tool}-{ly_file.name}"
        hit = cache_dir / f"{key}.json"
        if hit.exists():
            d = json.loads(hit.read_text())
            return d["tsv"], d["warnings"], d["errors"], d["prefix"]
    tmp = Path(tempfile.mkdtemp(prefix="bc-ly-"))
    try:
        shutil.copytree(ly_file.parent, tmp, dirs_exist_ok=True, symlinks=True)
        tsv, log, lp_errors = run_lilypond(tmp / ly_file.name, tmp)
        text = tsv.read_text() if tsv.exists() else None
        prefix = str(tmp) + "/"
        log = [x.replace(prefix, "") for x in log]
        lp_errors = [x.replace(prefix, "") for x in lp_errors]
        if text is not None:
            text = text.replace(prefix, "")
        if key is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            (cache_dir / f"{key}.json").write_text(json.dumps(
                {"tsv": text, "warnings": log, "errors": lp_errors, "prefix": ""}))
        return text, log, lp_errors, ""
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def parse_ly(ly_file: str | Path, transcription_id: str, keep_workdir: Path | None = None,
             exclude_staves: tuple[str, ...] = (), score_no: int | None = None,
             cache_dir: Path | None = None) -> tuple[list[Event], dict]:
    ly_file = Path(ly_file)
    text, log, errors, _ = lily_log(ly_file, cache_dir)
    if text is None:
        return [], {"warnings": log, "errors": ["no events produced"] + errors}
    with tempfile.TemporaryDirectory(prefix="bc-lyt-") as td:
        tsv = Path(td) / "events.tsv"
        tsv.write_text(text)
        if keep_workdir:
            keep_workdir.mkdir(parents=True, exist_ok=True)
            shutil.copy(tsv, keep_workdir / f"{transcription_id}.lilylog.tsv")
        scores = sorted({int(x.split("\t", 1)[0]) for x in text.splitlines() if x})
        events = parse_logger_tsv(tsv, transcription_id, score_no=score_no, exclude_staves=exclude_staves)
    for e in events:
        if e.provenance:
            e.provenance = e.provenance.lstrip("./")
    return events, {"warnings": log, "errors": errors, "scores": scores}
