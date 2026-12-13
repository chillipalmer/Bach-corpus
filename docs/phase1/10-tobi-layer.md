# 10. Tobi's Notenarchiv layer (restricted tier)

Date: 2026-12-13. Approved by the project owner: import into the restricted layer now; the owner asks
the maintainer, Tobias Schölkopf, for permission to use the files in the open tier.

## Why

A survey of symbolic sources for the 443 works still missing after the OMR scale-up found one source
that covers almost all of them: Tobi's Notenarchiv (https://tobis-notenarchiv.de/wp/bach-archiv/), hand
entered in Capella from Bach's autographs, copies and the Bach-Gesellschaft Ausgabe, and published as
MusicXML 2.0 (one zip per movement or work). Mutopia had 2 pieces left, the music21 corpus and OpenScore
none. Licence: CC BY-NC-SA 4.0 with "Quelle: www.tobis-notenarchiv.de" on derived works, so the files are
restricted tier: they live only in `data/restricted/` (git-ignored) and nothing of their note content is
committed. Manifests, the index of URLs and the statistics in the reports are committed.

## Pipeline

1. `python scripts/tobi/crawl_index.py` reads the site's index pages (no score downloads) and writes
   `sources/tobi/index.csv`: 2,965 MusicXML zips with BWV number and Tobi's row label.
2. `python scripts/tobi/fetch.py <csv with a bwv column>` downloads the zips for those works into
   `data/restricted/raw/tobi/<site path>`, extracts the MusicXML and logs each zip in
   `sources/tobi/downloads.jsonl`. Run on 2026-12-13 for the missing list (1,234 zips, Anhang included)
   and the 148 OMR works (180 zips); no download failed.
3. `python scripts/tobi/make_tobi_config.py` writes the manifest (`sources/manifests/tobi.jsonl`, one row
   per MusicXML file plus one file-set index per work), the pipeline config `tobi/tobi.yaml` and the
   catalogue entries: every work that had no transcription gets one movement per Tobi file, in file order,
   titled from Tobi's page (541 works, 1,231 movements; T600001+). Instrument part extracts (`_Vl`, `_Fl`,
   `_VdG`) duplicate the full score and are left out; other lettered files are alternative versions and
   are kept as their own movements.
4. `python scripts/omr/make_omr_config.py omr/blb_map.yaml` now adds, for each OMR work, Tobi's files
   joined end to end (format `musicxml-set`, `src/bachcorpus/fileset.py`) as a second transcription, so the
   OMR text is graded by agreement with an independent encoding (T690001+).
5. `bachcorpus pilot tobi/tobi.yaml --jobs 4` and `bachcorpus pilot omr/omr.yaml --jobs 4`, then
   `scripts/omr/report_omr.py` and `scripts/reporting/coverage_vs_bwv.py`.

## Results

- Tobi layer: 1,231 movements, 2.21 million notes. 1,012 pass validation (grade Unverified: no second
  source), 217 fail (grade C), mostly zero-length notes and ties without a continuation left by the
  Capella-to-MusicXML converter; 2 files with a 3/2 tuplet attribute music21 cannot read.
- Coverage against the BWV list: missing works 443 -> 10 (453 works full but restricted only). Anhang:
  178 -> 43 missing. What is left is mostly lost works (BWV 247, 1083, 1121, 1127 and lost passions).
- OMR cross-check (148 works): median pitch/onset agreement 94.6%; grades A 4, B 23, C 63, D 58.
  The lowest scores are mostly chamber works with figured bass and works whose BGA section and Tobi's files
  differ in scope (repeats, alternative versions), so D marks works to look at, not proof of a bad OMR text.

## Open points

- Permission request to the maintainer (project owner). With permission, the source moves to `open_core`
  in `make_tobi_config.py` and the registry, and the pipeline is re-run; nothing else changes.
- Movements follow Tobi's files: some hold two numbers (e.g. BWV 1/3-4), and they are not yet matched to a
  movement list.
- The 111 cantatas held only as chorales could take Tobi's full scores too (not done: not in the approved
  scope).
