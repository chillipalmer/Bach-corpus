# Phase 1: OMR scale-up on the instrumental gaps (milestone M9b)

Date: 2026-12-10. Branch `claude/project-thread-5qy3qo` (from `phase1/bulk`).

## Result

148 instrumental works that had no transcription now have one, read by OMR (homr 0.7.1) from the
Bach-Gesellschaft Ausgabe (BGA): 1,086 pages, about 478,000 notes. Works missing from the corpus fell
from 607 to 443 of 1,263 listed (`reports/bulk/coverage_bwv.md`); works with a full, open transcription
rose from 513 to 677.

| Group | Works | Pages | Bar fill | Pass validation |
|---|---|---|---|---|
| Organ (BGA 15, 38, 40) | 57 | 444 | 80% | 14 |
| Chamber (BGA 9, 43/1) | 18 | 238 | 85% | 6 |
| Keyboard (BGA 3, 36, 42) | 73 | 404 | 76% | 28 |

Genres now closed or nearly closed: organ sonatas, organ partitas and keyboard fugues (all), organ
preludes and fugues (4 left), keyboard concertos (1 left), chamber works for several instruments (6 left).
Per-work table: `reports/omr/omr_scaleup.md` and `reports/omr/omr_works.csv`.

## Quality: what is and is not known

- No OMR transcription has an independent source, so none is graded above **Unverified**. 100 of the 148
  fail validation (grade **C**), nearly all because of ties that lead nowhere (729 in all): homr often
  reads a slur as a tie. Voices are homr's staff voices and are marked `inferred` (voice grade C).
- Accuracy checks on BLB scans against open answer keys (method of `scripts/evaluation/omr_benchmark.py`):
  two-staff keyboard pages 93-100% of notes found (Invention 1: 100%; Sinfonia 9: 99% and 93%), in line
  with the pilot. Three-staff organ pages are weaker: Orgelbüchlein BWV 599 85%; Passacaglia BWV 582
  96%, 69% and 56% on three pages (dense fugal texture; the Mutopia answer key is itself grade C).
- Bar fill (share of bars whose content fills exactly one bar) is an answer-key-free screen for rhythm
  errors; it is blind to pitch. 55 works are at 90% or more; the weakest (BWV 1032, 907, 960, 540, 915,
  921, 981, 908) are under 45% and need a look before any use.
- Treat this layer as a draft for checking, not as verified data. Each work is one stream of all its
  pages (movement split is a later step).

## Sources

- **Scans**: Badische Landesbibliothek Karlsruhe, *Johann Sebastian Bach's Werke* (copy DonMusDr 3032),
  all 59 BGA volumes, Public Domain Mark 1.0. Read through the library's OAI-PMH METS records (volume
  structure, page ids) and `/download/webcache/0/<page>` (full-size page photographs), at most one request
  per 1.5 s. Every scan is pinned by URL and SHA-256 in `omr/blb_scans_manifest.csv`; the images stay in
  `data/cache` (not committed). Source registry entry `blb-bga-omr`.
- **Why not IMSLP**: IMSLP's API answers, but its file downloads now sit behind a browser check; we do not
  work around it. Wikimedia Commons holds only one BGA volume.
- **Mapping** (`omr/blb_map.yaml`): each work points to a BLB section, checked against the BGA contents
  on IMSLP and the key in the BWV list. 29 works share a section with others (eight little preludes and
  fugues BWV 553-560, flute sonatas BWV 1033-1035, BWV 1023/1026, the 16 concertos BWV 972-987); their
  page ranges were read off contact sheets (each piece starts at the top of a page). BWV 918 and 919 share
  a page and are held until split by system.

## Method

`scripts/omr/run_omr.py omr/blb_map.yaml` fetches each page, crops the photograph to the printed page
(`scripts/omr/prep.py`: largest bright region, greyscale, 2,500 px wide) and runs homr. Outputs per work:
`data/raw/omr_homr/<bwv>/pNNN.mxl` and `index.json` (page order, scan ids and checksums, engine version),
listed in `sources/manifests/omr_homr.jsonl`. `scripts/omr/make_omr_config.py` writes `omr/omr.yaml`
(transcription IDs T500001+, reserved for OMR) and the catalogue movements; `bachcorpus pilot omr/omr.yaml`
converts (format `omr-pages`, `src/bachcorpus/omr.py`), validates and grades; `scripts/omr/report_omr.py`
writes the reports. Runtime: about 20 s per page with one homr process on 4 CPUs.

Regenerating the bulk config (`scripts/bulk/make_bulk_config.py`) rewrites the catalogue: re-run
`make_omr_config.py` afterwards to add the OMR movements back.

## Not done yet

- Orchestral scores (concertos, orchestral suites) held back, as planned.
- Chorale preludes BWV 690-765 (82 works, BGA 40; mostly one-page pieces that share pages), canons,
  lute works, BWV 918/919.
- Movement splitting, tie clean-up (slur vs tie), and cross-checks against any second source.
- Vocal works: the same BLB copy has every cantata volume, if KernScores stays unavailable.
