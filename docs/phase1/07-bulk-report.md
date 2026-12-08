# Phase 1 bulk acquisition: report

Date: 2026-12-07 (UTC). Branch `phase1/bulk`. Approved by Noah ("You can do bulk"), order priority 1
(chorales, inventions/sinfonias, WTC, Art of Fugue, Musical Offering), then 2, then 3. Because the
harvest is automatic, priorities 1 and 2 ran together; priority 3 (vocal works beyond chorales) is mostly
a gap (see below).

Reproduce: `python scripts/bulk/make_bulk_config.py` (writes `bulk/bulk.yaml`, `catalogue/*.jsonl`,
`reports/bulk/harvest.json`), then `bachcorpus acquire bulk/bulk.yaml` and
`bachcorpus pilot bulk/bulk.yaml --jobs 4`, then `python scripts/reporting/summarise_bulk.py`.

## What was built

| | Count |
|---|---|
| Works catalogued | 591 (pilot IDs W00001-W00065 unchanged) |
| Movements | 976 |
| Transcriptions | 2,557: 848 open, 1,709 restricted (local only) |
| Raw files archived (SHA-256 manifests) | 2,834 across 13 pinned sources |
| Cross-source comparisons | 3,778 |
| Conversion failures | 0 of the catalogued transcriptions (10 Mutopia files did not render, see below) |

Full numbers: [reports/bulk/summary.md](../../reports/bulk/summary.md); per-row data in
`reports/bulk/{coverage,movements,transcriptions}.csv`; matching decisions in `reports/bulk/harvest.json`.

## Priority 1 results (movements)

| Group | Movements | With open text | Open text verified A/B | Open voice grade A | Verified A/B, any tier |
|---|---|---|---|---|---|
| Chorales (Breitkopf 370, by BWV) | 364 | 351 | 311 | 349 | 338 |
| Inventions and Sinfonias | 30 | 30 | 28 | 18 | 29 |
| WTC I (preludes + fugues) | 48 | 30 | 22 | 5 | 27 |
| WTC II | 48 | 6 | 5 | 1 | 5 |
| Art of Fugue | 20 | 17 | 15 | 14 | 16 |
| Musical Offering (ricercars, trio sonata) | 6 | 2 | 2 | 1 | 2 |

"Verified" = an independent second transcription agrees on at least 97% of notes (pitch and onset).
WTC II and the Musical Offering are thin in the open tier because Mutopia only has a few of them;
the restricted kern files cover all 96 WTC movements.

Priority 2 highlights: English/French suites 89 movements (19 with open text), solo violin 31 (23),
cello suites 43 (15, 39 verified in some tier), Goldberg 31 (all open, none verifiable: only one
independent source), Brandenburg 21 (3 open), plus 122 organ movements (120 open, single source).

## Automatic voice separation (Noah's decision)

`src/bachcorpus/voicesep.py` re-voices open transcriptions whose engraved voices are not grade A. Output
is a separate, labelled layer (`data/derived/voices_separated/<T>.tsv`, voice ids `sep1..sepN`,
`voice_source = inferred`); the canonical event tables keep the engraved voices. Kern voice labels are
used only as an answer key to score it (`reports/voicesep/eval.md`):

| Group | Engraved voices agree with key | Separated agree with key |
|---|---|---|
| Inventions (tuning set) | 0.999 | 0.995 |
| Sinfonias (tuning set) | 0.963 | 0.993 |
| WTC fugues (held out) | 0.837 | 0.866 |

It clearly helps three-voice sinfonias; on fugues it is only a modest gain (4 of 8 better, 4 worse), so
separated fugue voices stay voice grade C until a better method is evaluated. 34 layers were written
(only movements with a known voice count get one).

## Method notes

* Chorales: the Sapp 370 files are the pivot; music21, Chorale Corpus and DCML attach by the fingerprint
  crosswalk (`catalogue/crosswalk_chorales.csv`). "review" matches are attached but flagged
  (`match_status`), and most quality-D grades come from them (wrong pairings show up as low agreement;
  they are not transcription errors). MuseData's 185 chorales attach by BWV; 9 could not be placed
  uniquely.
* Mutopia: every piece is rendered once with LilyPond (cached by content digest). Each score block is
  fingerprinted (skyline and bass-line intervals, transposition-invariant) and attached to the best
  movement of the same BWV number, or becomes a new movement. 227 blocks attached, 296 new movements,
  9 arrangements for other instruments not catalogued. New movements are marked `provisional`: titles and
  order come from Mutopia headers and file names.
* Timeline drift: 133 comparisons found the two sources' timelines drifting apart (a bar of different
  length, a pickup counted differently). Comparison now aligns onset sequences when exact matching fails,
  reports both numbers, and caps such transcriptions at quality B so the discrepancy stays visible.

## Gap fixes (2026-12-08, Noah: "Fix the gaps")

Re-run after the fixes: 596 works, 991 movements, 2,586 transcriptions (913 open, 1,673 restricted),
3,791 comparisons, 0 conversion failures. Tables above are from the first run; current numbers are in
`reports/bulk/summary.md` and `reports/bulk/coverage_bwv.md`. Transcription IDs minted in the bulk run
(T000169 onwards) were re-minted in this run and are now treated as stable.

| Gap | What was done | Result |
|---|---|---|
| 35 "unmarked" Mutopia transcriptions | Licence reader now also reads included header files (.ily) and prefers the `license` field | All 6 pieces declare Public Domain or CC BY-SA; moved to the open tier |
| 10 Mutopia files failing to render | Compatibility shims for page-header functions removed in LilyPond 2.24; convert-ly on included files; main-file choice fixed (Art of Fugue XVI-XVIII, Partita 1) | 9 of 10 render; BWV 1056 arioso (an arrangement) still fails on old syntax |
| Brandenburg cross-checks | `\transposition` is now applied, so transposing instruments (horns) are logged at concert pitch | Horn parts now match; remaining differences are real: part layout (MuseData has separate violone/continuo), the violino piccolo encoding, and dotted-vs-triplet notation in No. 5/iii |
| Source independence | Each transcription has an encoding lineage (Sapp Humdrum, CCARH/MuseData, Huron, DCML, music21, or the Mutopia engraver). Only agreement across lineages counts as verification | Conservative: DCML's two chorale corpora count as one lineage; music21's chorale provenance is undocumented and is its own lineage |
| No BWV list | `scripts/reporting/coverage_vs_bwv.py` compares against albertms10/bachproject (1,263 works without lost works and fragments; no licence stated, so used as reference only, nothing copied but BWV numbers) | 477 works full with open text, 45 full but restricted only, 123 partial (mostly cantatas with chorales only), 618 missing. Gaps listed in `reports/bulk/missing_bwv.csv` |
| Vocal works | Searched GitHub (the only reachable host) for open cantata/Passion/mass encodings | None found beyond Mutopia. Options put to Noah: CPDL via his computer, KernScores if Sapp agrees, OMR from BGA scans, or defer |

Priority 1 after the fixes (movements with open text verified A/B by an independent lineage):
chorales and other vocal movements 311 of 373, Inventions and Sinfonias 28 of 30, WTC I 23 of 48,
WTC II 5 of 48, Art of Fugue 15 of 21, Musical Offering 2 of 6. Solo violin went from 23 to 31 movements
with open text (licence fix), cello suites from 15 to 42.

## Remaining problems

1. Vocal works beyond chorales: waiting on Noah's choice of source.
2. WTC II and the Musical Offering canons have little or no open text anywhere reachable.
3. Movement order and titles for works catalogued only from Mutopia are provisional (the BWV list has
   no movement lists); 15 catalogued keys (mostly Anhang) are not in the reference list.
4. Organ works have a single open source, so they stay Unverified however clean they are. (Goldberg and
   WTC II now have a second open engraving; see "Instrumental gaps" below.)

## Licence update: KernScores encodings opened (2026-12-08)

Craig Sapp agreed to reuse of the KernScores encodings and regards them as public domain, attribution not
required (record: `sources/permissions/2026-12-08-sapp.md`). Moved to the open tier: the 370 chorales,
Art of Fugue, Musical Offering, MuseData chorales and Brandenburgs, WTC and Inventions.

## Instrumental gaps: second pass (2026-12-08)

Searched GitHub for further LilyPond / MusicXML / kern collections covering the missing instrumental works.
Added (pinned commits, `scripts/bulk/make_bulk_config.py`, `extra_lilypond`):

| Source | Licence | Tier | Transcriptions |
|---|---|---|---|
| Knute Snortum: WTC I, WTC II, Goldberg, Inventions, Sinfonias | CC BY-SA 4.0 | open_core | 160 |
| madrisan/open-scores (keyboard, organ, a few cantata movements) | CC BY-NC-SA 4.0 | restricted_local | 149 |

Matching rules: each score block is fingerprinted and attached to an existing movement only when the match
is confident (>=0.55, margin >=0.05). New movements are created only for works not catalogued before this
pass; unmatched blocks inside already catalogued works are logged, not catalogued (51, mostly madrisan WTC
fugues whose layout defeats the fingerprint), as are arrangements (Busoni, Liszt, Kempff, Petri, etc.) and
files that name a different BWV than their folder. Transcription IDs from earlier runs are unchanged.

Results (open text, independent cross-check against a different lineage):

| Collection | Movements | Verified A/B before | After |
|---|---|---|---|
| WTC I | 48 | 27 | 43 |
| WTC II | 48 | 5 | 39 |
| Goldberg Variations | 31 | 0 | 31 |
| Sinfonias | 15 | 14 | 15 |
| Art of Fugue | 21 | 16 | 20 |

Corpus-wide, movements verified A/B rose from 515 to 604. Coverage against the BWV list: 11 works gained
restricted-only text (BWV 831, 898-902, 904, the BWV 106 Sonatina, BWV 54 aria, among others), so missing
works fell from 618 to 607. No new open text was found for the missing organ, chamber, concerto or cantata
works on GitHub: those wait on the KernScores download (which will also fetch its instrumental collections)
and later OMR.

Voice grades: 23 movements, mostly WTC preludes, dropped from voice A to B because the new engravings
assign notes to voices differently (voice consistency 0.83-0.97). Preludes have free voice-leading, so this
is editorial variation rather than an error, but grade A previously rested on a single reference.
