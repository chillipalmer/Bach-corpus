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

## Known gaps and problems

1. Vocal works beyond chorales (cantatas, Passions, masses, motets as full scores) are almost absent:
   only chorale movements are catalogued. No open machine-readable full-score source has been found yet.
2. No complete BWV work list is machine-readable here (Bach Digital / BWV3 unreachable from this
   environment), so coverage is reported per BWV range, not against a definitive list.
3. 35 Mutopia pieces have no licence in their header and are held in the restricted tier until checked.
4. 10 Mutopia files fail to render with LilyPond 2.24 (old syntax): Art of Fugue XVI-XVIII (mirror
   fugues), BWV 36b, 971, 1041, 1047, 1055, 1056 arioso, and one partita file.
5. Brandenburg: Mutopia vs MuseData never reaches agreement (transposing instruments and part layout need
   handling).
6. Two Mutopia files of the same piece may come from the same engraver, so their agreement is not
   independent evidence (BWV 1087 canons, Goldberg guitar version). Independence is not yet modelled.
7. Movement order for works catalogued only from Mutopia is provisional and must be checked against
   BWV3 before IDs are frozen.
