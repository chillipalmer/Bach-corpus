# Phase 1: OMR pilot (milestone M9) and full BWV catalogue (M1)

Date: 2026-12-10. Branch `phase1/bulk`.

## M1: every BWV work is catalogued

`scripts/bulk/make_bulk_config.py` (`seed_bwv`) now adds a catalogue entry for every work in the BWV
list that had none: 831 works, 176 of them Anhang. Seeded works carry `acquisition_status: none` and the
title "BWV n" until titles are checked against BWV3 / Bach Digital (the reference list states no licence,
so only BWV numbers are taken from it). Work IDs already published are kept when the catalogue is
regenerated. Catalogue: 1,436 works. Coverage (`reports/bulk/coverage_bwv.md`) now also reports the
Anhang separately.

## M9: OMR pilot

### Test set

21 pages from 9 works of the Bach-Gesellschaft Ausgabe (public domain, IMSLP; file numbers and SHA-256
in `omr/bga_scans_manifest.csv`): Invention 1, Sinfonia 9, WTC I C minor fugue, WTC II C major prelude
and fugue, Contrapunctus 1, Ricercar a 3, the first chorales of BGA 39 (in C clefs), Brandenburg 3/i
(full orchestral score) and the Goldberg Aria. Pages were rendered at about 300 dpi. Scans are kept
locally in `data/cache/omr/scans`, not committed.

Answer keys are open-core transcriptions already in the corpus, mostly the Humdrum encodings, graded
A/B where possible (exceptions: WTC II prelude BWV 870/1 is grade C because editions differ; Brandenburg 3
is single-source).

### Method

`scripts/evaluation/omr_benchmark.py omr/pilot.yaml`. Each engine's MusicXML is converted to events and
aligned with the answer key on pitch order. Recall = answer-key notes found, precision = OMR notes that
are right, rhythm = share of steps between consecutive matched notes with the same time interval.

### Results (`reports/omr/pilot.md`)

| Engine | Pages read | Recall | Precision | Rhythm right | Time per page |
|---|---|---|---|---|---|
| homr 0.7.1 | 21/21 | 93.8% | 90.0% | 96.0% | ~1.5 min |
| Audiveris 5.9 | 21/21 | 62.6% | 51.6% | 64.4% | ~45 s |
| oemer 0.1.8 | 6/9 tried | 59.1% | 33.2% | 50.7% | ~7 min, 6 GB RAM |

homr is far ahead. On keyboard and chamber-texture pages (Inventions, Sinfonias, WTC, Ricercar,
chorales, Goldberg Aria) it is at 96-100% of notes with 98-100% rhythm, close to a second engraved
source. It is weaker on dense four-staff C-clef score (Art of Fugue pages 2-3: 63-84% recall) and on the
ten-staff Brandenburg score (71-80%). It assigns voices by staff, so voice identity still has to come from
automatic voice separation.

Audiveris splits voices badly (often 3-4 times too many) and loses rhythm on dense pages. oemer is slow,
memory-hungry and failed on a third of the pages.

### Recommendation

- Use homr for the instrumental gaps, starting with keyboard, organ and chamber works (two or three
  staves). Treat OMR output as a new lineage (`omr:homr`): it can be verified only against an independent
  source, and stays Unverified otherwise.
- Hold back orchestral scores and four-staff open score until a better setup is tested (higher dpi,
  per-system cropping).
- Candidates: `reports/omr/candidates.md` lists 322 instrumental works with no transcription, in three
  priority bands; the BGA volume column is a genre-level hint to check before fetching scans.

### Tool notes

Audiveris 5.9.0 (Ubuntu 24.04 package). homr 0.7.1 and oemer 0.1.8 from PyPI. oemer needs OpenCV < 5, an
existing output folder, and a one-line fix for newer OpenCV line output (`np.ravel` in `bbox.find_lines`).
Fetching scans needs network access to IMSLP, which the cloud environment does not have; this test set
was downloaded on a local machine.
