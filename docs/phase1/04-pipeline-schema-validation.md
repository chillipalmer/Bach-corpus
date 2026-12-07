# 04 — Repository, pipeline, canonical schema and validation

Status: draft for review

## Repository

The brief's §18 layout is adopted with four changes:

1. `data/restricted/` and `data/raw/<restricted-source>/` are **git-ignored**. CI fails if any file whose manifest tier is `restricted_local` is tracked.
2. `data/raw/` holds the open tier only. Large files go through **release archives (Zenodo DOI per release)** rather than Git LFS, because LFS bandwidth on a public repo is metered and LFS breaks easily in forks. Manifests and checksums stay in git, so anyone can rebuild.
3. `catalogue/` adds `editions.jsonl`, `transcriptions.jsonl`, `claims.jsonl`, `crosswalk.csv`.
4. The Python package lives in `src/bachcorpus/`, and the scripts in `scripts/` become thin CLI entry points (`bachcorpus acquire|convert|validate|report`).

Because this repository is **public**, no restricted file, and no derivative that reproduces restricted content note-for-note, may be committed. Aggregate statistics computed from restricted data (counts, validation reports listing discrepancy locations) are fine to publish.

## Pipeline

```
discover ─► acquire ─► archive ─► convert ─► normalise ─► validate ─► cross-verify ─► grade ─► promote ─► report
 (registry)  (adapters) (immutable)  (per format)  (canonical)  (per file)   (across sources)   (A–D)   (preferred)
```

| Stage | Input → output | Key rules |
|---|---|---|
| discover | source registry → candidate list | Per-source adapter enumerates items and records licence per item |
| acquire | candidate → raw file + manifest row | Throttle per host (default 1 req/s, honour robots.txt and Retry-After), retries with exponential backoff, timeouts, resumable. One failure never aborts the batch. Git sources pinned to a commit |
| archive | → `data/raw/<source>/<commit>/<original path>` | Write-once. Manifest: url, commit, original filename, SHA-256, size, licence, tier, acquired_at, adapter version |
| convert | raw → MusicXML 4.0 + event table | Converter chosen per format (below). Every warning logged to the manifest |
| normalise | → canonical | IDs, metadata, voice IDs. No transposition, quantisation or simplification of archival content |
| validate | canonical → report | Per-file structural and musical checks (below) |
| cross-verify | ≥2 transcriptions of one movement → discrepancy list | musicdiff alignment + event-level comparison |
| grade | → quality A–D, voice A–C | Documented rubric |
| promote | → `is_preferred` | Preference criteria recorded and reversible |
| report | → `reports/*.md|json|csv` | Coverage, licences, discrepancies, missing works |

All steps are idempotent and keyed by content hash: re-running skips unchanged inputs. Each derived file records `{inputs: [sha256], tool, tool_version, params}`, so the corpus is reproducible from manifests and scripts.

### Converters (to be benchmarked in the pilot, not assumed)

| Input | Primary path | Fallback / check |
|---|---|---|
| kern | converter21 → music21 → MusicXML | Verovio kern→MEI; humlib validation |
| MuseScore (mscx) | MuseScore 3.6.2/4 CLI → MusicXML; ms3 → TSV events | Compare ms3 notes TSV vs our events |
| LilyPond (Mutopia) | `convert-ly` → LilyPond **event-listener** (`event-listener.ly` writes note events with pitch spelling, duration, voice context) → our event table → MusicXML via music21 | python-ly MusicXML export (experimental). Differential check against kern where both exist |
| MusicXML / MEI | music21 / converter21 | Verovio |
| OMR output | Audiveris/homr MusicXML | Always `quality_grade = Unverified` until reviewed |

**The LilyPond path is the biggest technical risk.** If the pilot shows the event listener loses ornaments or voice context, the fallback is to treat Mutopia as a lower-grade open source and lean on the CC0 MuseScore projects and OMR.

## Canonical representation

Three layers, all keyed by the same IDs:

1. **Original files** (`data/raw/`): untouched.
2. **Canonical MusicXML 4.0** (`data/canonical/musicxml/<movement_id>/<transcription_id>.musicxml`): one file per transcription, with original spelling, written pitch, written repeats, and editorial marks kept as `<editorial>` or with a `print-object`/`@type="editorial"` attribute where supported.
3. **Event table** (`data/canonical/events/<transcription_id>.parquet`, schema below): the lossless analysis surface.

### Event table (one row per note or rest)

| Field | Type | Notes |
|---|---|---|
| `event_id` | str | `<transcription_id>:<seq>` |
| `movement_id`, `transcription_id` | str | |
| `part_id`, `staff`, `voice_id` | str | `voice_id` = contrapuntal voice (`S`,`A`,`T`,`B`, `V1`…, `ped`), **not** staff or MIDI channel |
| `voice_source` | enum | `explicit` (encoded) · `inferred` (algorithm) · `ambiguous` |
| `measure_number`, `measure_index` | str, int | label as printed vs sequential index |
| `onset`, `duration` | **rational** (`"3/8"`) | Whole-note units from movement start, written order |
| `metric_position` | rational | Offset within measure |
| `is_rest`, `is_grace`, `is_chord_member` | bool | |
| `step`, `alter`, `octave` | str, int, int | Spelled pitch (written) |
| `midi_written`, `midi_sounding` | int | Sounding differs for transposing instruments |
| `tie` | enum | `start|stop|continue|null` |
| `tuplet` | str | e.g. `3:2` |
| `dots` | int | |
| `ornaments`, `articulations` | list[str] | Written, never realised |
| `slur_ids`, `fermata` | | |
| `lyric_syllable`, `lyric_syllabic`, `lyric_verse`, `language` | | Melisma derivable from syllable plus ties |
| `figured_bass` | str | |
| `key_sig`, `time_sig`, `clef` | | In effect at onset |
| `editorial` | bool | Encoder marked as editorial |
| `repeat_context` | | Volta number / da capo segment |
| `provenance` | str | Original element ID (kern token line/spine, xml:id, LilyPond origin) |
| `warnings` | list[str] | Conversion warnings for this event |

Repeat-expanded ("unfolded") tables are **derived** (`data/derived/unfolded/`) and never replace written order.

## Validation methodology

### Per-file checks

| Check | Implementation | Bach-aware exception |
|---|---|---|
| Parse succeeds, schema-valid MusicXML/MEI | xsd/RNG | — |
| Measure duration = time signature | sum of durations per voice per measure | pickups, final incomplete bars paired with anacrusis, recitative, cadenzas, free/unmeasured passages (flagged, not failed) |
| Ties connect equal pitches | event scan | ties across voice changes flagged |
| No overlapping notes within a voice | per `voice_id` | chords within a voice allowed |
| Voice continuity | gaps without rests | temporary rests in fugues are normal |
| Range plausibility | per voice/instrument | warn only |
| Lyrics present for vocal parts | | instrumental doubling parts exempt |
| Ornament/lyric/voice counts preserved across conversion | raw vs canonical counts | — |
| Repeat structure resolvable | volta/DC graph | — |

Theory-based rules (parallel fifths, unresolved dissonance) are **never** used as validation failures. They can be computed as analysis later.

### Cross-source verification

1. Align two transcriptions of the same movement by measure, then by onset (musicdiff).
2. Classify differences: pitch, spelling, rhythm, missing/added note, voice assignment, accidental, ornament, articulation, tie, repeat, measure count.
3. Separate *editorial* differences (expected between BGA and NBA) from *errors*, using the edition each transcription claims.
4. Unresolved items go to `reports/discrepancies/<movement_id>.json` for human review against a PD scan. Majority vote is never treated as proof.
5. Manual corrections are recorded as patch records: original value, corrected value, reason, evidence (scan URL + page), reviewer, date. They are applied as an overlay so the raw file stays untouched.

### Round-trip tests

For each format path: raw → canonical → MusicXML → re-parse → events, with an event-level diff equal to zero for pitch spelling, onset, duration, voice, tie, lyric and ornament presence. Tolerated losses get documented per converter.

### Fixtures (pilot)

Chorale with fermatas, lyrics and pickup (BWV 269); 2-voice invention (BWV 772); 3-voice sinfonia with voice crossing (BWV 795); 4- and 5-voice fugues (BWV 846, 849); organ piece with pedal (BWV 599); solo-violin chords (BWV 1004 Ciaccona excerpt); grace notes and ornaments (Goldberg Aria); tuplets (BWV 1001); repeats with voltas (a suite dance); a fragment (BWV 1080 Contrapunctus 14).

## Technology stack

Python ≥3.11, music21, converter21, musicdiff, lxml, Pydantic v2 (generating the JSON Schema), Polars + Parquet, SQLite, pytest, Ruff, uv for locking. External CLIs pinned in a container image: MuseScore 3.6.2 / 4.x, LilyPond 2.24, Verovio, humlib, Audiveris. GPL tools (ms3, MuseScore, Audiveris) are invoked as subprocesses, so the package can be MIT-licensed.

## Licences for this repository

- Code: **MIT**.
- Catalogue metadata and open-tier canonical data: **CC BY-SA 4.0**. This is the least restrictive licence compatible with the BY-SA inputs (Mutopia, When in Rome, Wikipedia). Per-file attribution and upstream licence are kept in manifests, and the PD/CC0 subset can be exported separately under CC0.

## CI (GitHub Actions)

- On every push: Ruff, pytest (unit + small fixtures), JSON Schema validation of the catalogue, manifest integrity (checksums of tracked files), restricted-file guard, duplicate IDs, small conversion round-trips.
- Manual (`workflow_dispatch`): acquisition per source, bulk conversion, full validation, coverage report, release build (Zenodo).
