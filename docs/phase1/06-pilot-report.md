# 06 — Pilot report (brief step 6)

Status: pilot complete, awaiting the scale-up review · Run date: 2026-12-07 · Reproduce: `pip install -e ".[convert,dev]"`, then `bachcorpus acquire pilot/pilot.yaml` and `bachcorpus pilot pilot/pilot.yaml` (needs LilyPond ≥ 2.24 for the Mutopia files).

## What the pilot covered

| Group | Movements | Transcriptions per movement | Sources |
|---|---|---|---|
| Four-part chorales | 20 | 4 | Sapp 370 (kern), Chorale Corpus 389 (MuseScore), DCML (MuseScore, **CC0**), music21 (MusicXML) |
| Two-part Inventions BWV 772–786 | 15 | 2 | KernScores (kern), Mutopia (LilyPond, **open**) |
| Sinfonias BWV 787–801 | 15 | 2 | KernScores, Mutopia |
| WTC fugues (3, 4 and 5 voices) BWV 846–851, 856, 870 | 8 | 2 | KernScores, Mutopia |
| Art of Fugue, Contrapunctus 1–4 | 4 | 2 | Sapp (kern), Mutopia |
| Organ (BWV 599, 582), solo violin fugue (BWV 1001/2) | 3 | 1–2 | Mutopia, DCML bach_solo |
| **Total** | **65 movements** | **168 transcriptions** | 174 archived files, 9 sources |

No bulk acquisition happened: each file was fetched individually at a pinned commit. Large repositories (Mutopia, music21) were fetched blob-less, so only the requested files were downloaded.

## What was built

| Component | Where | Notes |
|---|---|---|
| Acquisition with manifests | `src/bachcorpus/acquire.py`, `sources/manifests/*.jsonl` | Pinned commit, SHA-256, size, licence and tier per file. Raw files are read-only and never overwritten. A second run reports 174 unchanged and 0 added |
| Per-item licence gate | same | Mutopia licences are read from each piece's header. Anything not clearly PD/CC0/BY/BY-SA drops to the restricted tier. Example: BWV 850's header says "Creative Commons Share-Alike 4.0", which is ambiguous, so it is held back until reviewed |
| kern parser | `src/bachcorpus/kern.py` | Written in-house. converter21 rejects the WTC files (duplicate `*staff` numbers) |
| MuseScore reader | `src/bachcorpus/mscx.py` | Uses ms3 (GPL, run as an optional dependency). Spelling comes from MuseScore's tonal pitch class |
| LilyPond reader | `src/bachcorpus/lily.py` + `lilypond/event-logger.ly` | LilyPond itself interprets the file. A small Scheme engraver logs every note with exact time, spelled pitch, Voice/Staff context, ties and ornaments. This resolves the risk flagged in doc 04 |
| Canonical events | `data/canonical/events/<T>.tsv` (open tier) | Rational onsets and durations, spelled pitch, voice id + `voice_source`, provenance (kern line/column, LilyPond file:line:col) |
| Voice-separated MusicXML | `data/derived/voices_musicxml/<T>.mxl` (open tier) | One part per voice. Round-trip check on samples: pitch, onset, spelling and duration preserved at 100% |
| Validation, cross-verification, grading | `validate.py`, `compare.py`, `pipeline.py` | See rubric below |
| Chorale ID crosswalk | `catalogue/crosswalk_chorales.csv` | Full chorale sets (1,530 items) matched by soprano + bass fingerprint |
| Tests and CI | `tests/`, `.github/workflows/` | 25 tests, including a kern/LilyPond fixture and repository rules (no restricted file tracked, tracked raw files match manifest checksums). The pilot rerun workflow is manual |

## Results

### Notes agree across independent sources

Mean agreement over all source pairs per group. Pitch+onset counts notes found in both sources at the same exact onset.

| Group | Pairs | Pitch+onset | Spelling | Duration | Ties |
|---|---|---|---|---|---|
| Chorales | 120 | 0.990 (min 0.937) | 0.999 | 0.992 | 0.985 |
| Inventions | 15 | 0.998 | 1.000 | 1.000 | 1.000 |
| Sinfonias | 15 | 0.993 | 1.000 | 0.997 | 0.996 |
| WTC fugues | 8 | 0.996 | 1.000 | 0.997 | 0.997 |
| Art of Fugue | 4 | 0.998 | 1.000 | 0.998 | 0.999 |

Invention 1 matches note for note between the kern and LilyPond sources: 467 of 467 notes, with identical spelling, duration and voice assignment. All the conversion paths are reliable enough to support cross-verification at scale.

### Voices: where counterpoint survives and where it doesn't

Voice consistency = share of matched notes that follow one stable voice-to-voice mapping between two sources. Voice grade per transcription (rubric below).

| Group | Restricted reference (kern) | Open source | Open-source voice grades | Verdict for the open core |
|---|---|---|---|---|
| Chorales | Sapp: explicit SATB spines | DCML (CC0): explicit MuseScore voice per SATB part | **A: 20/20** | Ready. Voices are explicit, and consistency is 1.0 against Chorale Corpus and music21 |
| Inventions | kern: one spine per voice | Mutopia: one Voice context per staff | **A: 15/15** | Ready |
| Art of Fugue 1–4 | Sapp: spine per voice | Mutopia: one staff per voice (open score) | **A: 4/4** | Ready |
| Sinfonias | kern A: 13/15 | Mutopia: voices tied to a staff; the middle voice is split when it changes hands | A: 3, **B: 12** | Notes correct, voices need re-assignment |
| WTC fugues | kern **A: 8/8** | Mutopia: temporary `<< \\ >>` voices that restart every few bars | A: 1, B: 1, **C: 6** | Notes correct (99.6%), but fugal voice identity is lost. Voice consistency against kern goes as low as 0.56 (BWV 851) |
| Solo violin BWV 1001/2 | — | Mutopia and DCML differ (consistency 0.75) | B / C | Expected: implied polyphony. Store as notated, don't invent voices |

**Main finding:** the open sources preserve *notes* almost perfectly, but only some preserve *contrapuntal voices*. Chorales, Inventions and the Art of Fugue open score are counterpoint-ready today. For the WTC fugues and Sinfonias, the only voice-faithful encodings are the restricted kern files. Before scaling, we need a decision on how to get voice labels for open fugue data (see decisions below).

### Discrepancies found (each is a feature of the pipeline, not a bug)

- **Editorial variants between chorale editions.** BWV 386 differs between Sapp (Breitkopf 4th ed.) and the other three sources in about 6% of notes: straight eighths versus dotted rhythms, and a bass passage an octave apart. These are differences between editions, not conversion errors.
- **Transposed sources.** 8 of 120 chorale pairs differ by a constant transposition (±2 or ±4 semitones). The comparator detects and reports this instead of counting it as wrong notes.
- **Written-out versus symbol ornaments.** In Sinfonia 5 (BWV 791), kern writes ornaments out as notes (1/48 durations), while Mutopia keeps the ornament sign. That accounts for most of its 3.4% difference. This is exactly the "written vs realised" distinction the brief asks us to preserve.
- **Enharmonic spellings.** DCML spells D#4 as E♭4 in BWV 153/5. DCML's own README warns about accidental errors, and the comparator flags them; across the 20 pilot chorales they are rare (spelling agreement 99.9%).
- **Broken ties in sources** (one each in kern BWV 800, Mutopia BWV 797 and 582): reported with file locations for review.
- **LilyPond version rot.** Mutopia BWV 599 (written for LilyPond 2.10) defines a variable `q`, which later LilyPond versions reserve. It fails to compile and is graded C. Its header also says notes were distributed between staves *by fingering*, not by voice. That is a useful warning for organ sources.
- **Identifier collisions.** KernScores labels WTC fugues `BWV 846b`, which collides with real BWV³-style version suffixes. Stored as a source-specific ID, never as the BWV.

### Chorale identifier crosswalk (all chorale sets, not just the pilot)

- 297 of 370 Breitkopf settings matched automatically in all three other sources.
- 30 Breitkopf settings have the same soprano and bass as another one (duplicates within the 371 collection).
- 322 items are queued for human review: weak matches, version suffixes, conflicting BWV labels (e.g. music21 `bwv184.5` vs Sapp `185/5`). Details are in [`reports/discrepancies/chorale_ids.md`](../../reports/discrepancies/chorale_ids.md). Nothing was auto-corrected.

## Grading rubric used

- **Voice grade A**: ≥99% of notes have explicit voice identity, main-voice count equals the catalogue, and voice consistency ≥0.98 against any trustworthy voice reference. **B**: voices explicit but count or consistency is off. **C**: voices ambiguous or must be inferred.
- **Quality grade A**: no validation errors and ≥99.5% pitch+onset agreement with an independent source. **B**: ≥97%. **C**: errors or ≥90%. **D**: <90%. **Unverified**: no independent source.
- Quality grades measure *agreement*, not truth. A B-grade chorale often reflects a real editorial variant.

## What is committed versus kept local

Committed: code, catalogue, manifests (for all tiers: URLs and checksums, no content), open-tier raw files, open-tier events and MusicXML, and statistics-only reports. Kept local and git-ignored: all restricted raw files, their events, and note-level comparison examples.

## Decisions needed before scaling (milestone M7)

1. **Voice labels for open fugues and sinfonias.** Options:
   a. Build an automatic voice-separation step, evaluated against the restricted kern files (kern used only as an answer key, never copied).
   b. Hand-correct voice labels for open files using PD scans.
   c. Accept B/C voice grades for those open files and use the restricted kern files only for local research.
   Recommendation: (a) with (c) as the fallback, since it keeps the open core free of NC-derived content.
2. **Mutopia licence edge cases**: the BWV 850 wording ("Creative Commons Share-Alike 4.0") and 11 unmarked pieces. Recommendation: hold them restricted until checked with Mutopia.
3. **Scale-up order.** Recommendation: next the full chorale set (open DCML + crosswalk review), all Inventions and Art of Fugue movements available in Mutopia, then the remaining WTC preludes and fugues.
