# 10. Tobi's Notenarchiv layer

Date: 2026-12-13. Imported first into the restricted layer; the same day the maintainer gave permission
for any use without attribution (sources/permissions/2026-12-13-tobi.md), so the layer is open tier.

## Why

A survey of symbolic sources for the 443 works still missing after the OMR scale-up found one source
that covers almost all of them: Tobi's Notenarchiv (https://tobis-notenarchiv.de/wp/bach-archiv/), hand
entered in Capella from Bach's autographs, copies and the Bach-Gesellschaft Ausgabe, and published as
MusicXML 2.0 (one zip per movement or work). Mutopia had 2 pieces left, the music21 corpus and OpenScore
none. The site states CC BY-NC-SA 4.0, but the maintainer has allowed this project any use without
attribution, so the files are open tier: the extracted MusicXML is committed under `data/raw/tobi/`
(the downloaded zips are git-ignored and can be rebuilt from `sources/tobi/downloads.jsonl`).

## Pipeline

1. `python scripts/tobi/crawl_index.py` reads the site's index pages (no score downloads) and writes
   `sources/tobi/index.csv`: 2,965 MusicXML zips with BWV number and Tobi's row label.
2. `python scripts/tobi/fetch.py <csv with a bwv column>` downloads the zips for those works into
   `data/raw/tobi/<site path>`, extracts the MusicXML and logs each zip in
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

- Tobi layer: 1,231 movements, 2.21 million notes (event tables in data/canonical, MusicXML in data/derived). 1,012 pass validation (grade Unverified: no second
  source), 217 fail (grade C), mostly zero-length notes and ties without a continuation left by the
  Capella-to-MusicXML converter; 2 files with a 3/2 tuplet attribute music21 cannot read.
- Coverage against the BWV list: missing works 443 -> 10 (all 453 newly covered works open tier). Anhang:
  178 -> 43 missing. What is left is mostly lost works (BWV 247, 1083, 1121, 1127 and lost passions).
- OMR cross-check (148 works): median pitch/onset agreement 94.6%; grades A 4, B 23, C 63, D 58.
  The lowest scores are mostly chamber works with figured bass and works whose BGA section and Tobi's files
  differ in scope (repeats, alternative versions), so D marks works to look at, not proof of a bad OMR text.

## Open points

- Movements follow Tobi's files: some hold two numbers (e.g. BWV 1/3-4), and they are not yet matched to a
  movement list.

## Fill of works already in the catalogue (2026-12-13)

Approved by the project owner before tagging v0.1. `make_tobi_config.py` also fills 120 works that already
had movements: 103 cantatas catalogued with their chorales only, and 17 works held only in restricted
sources (BWV 54, 106, 808-813, 815, 831, 898-902, 904, Anh. 78). Their files were downloaded with
`fetch.py` (749 zips). Each plain, numbered Tobi file n goes to movement M<n>: as a second transcription
when that movement exists (the chorales, and the restricted-only works' movements), otherwise as a new
movement. A single file for a whole work becomes movement M00 "Complete work". Alternative versions
(e.g. BWV_0106_01_Guilmant-ActusTragicus, an arrangement) and part extracts are left out. A cantata stub's
note changes to say its chorales come from the chorale corpora and the rest from Tobi's files.

## BWV 232, and transposing instruments (2027-01-01)

The Mass in B minor counted as open but held one movement: the Mutopia file catalogued as movement 1 is no. 10,
the Quoniam. It is now `W00432.V1.M10` (transcription `T002269` keeps its id), and Tobi's 25 movements fill the rest
(`T601891`-`T601915`, 96,000 notes). All convert; 19 pass validation, and 6 have small overlaps or open ties.

Comparing the two Quoniam scores showed that the converter kept transposing parts at written pitch: the horn in D
was in C. With the shift from the file's `<transpose>` applied, agreement rises from 83.8% to 99.3%. Tobi's files
give the horn as +2 semitones where it sounds 10 below, so upward shifts of horns are taken an octave lower.
The option is `sounding_pitch` in the pipeline config.

### All other transposing parts

`make_tobi_config.py` turns `sounding_pitch` on for every file with a `<transpose>`. Each part was tested first:
all twelve shifts against the notes that sound with it, its key signature against the score's, and unisons with
other parts for the octave. The files' own values hold, with these exceptions.

- Pure octave shifts (continuo, cello, double bass, tenor) are not applied. Those parts are already at the pitch the
  rest of the corpus uses; the value only tells a player to double lower.
- An upward shift of a horn is taken an octave lower, unless its clef already sounds an octave down (BWV 205).
- Six parts are set by hand in `PART_SHIFTS`: the file is wrong in BWV 53 (bells), 60/1 (horn), 67/7 (tenor) and
  195/6 (timpani), and has no value in BWV 56/5 (horn) and 69/6 (timpani). The bells' octave in BWV 53 is a guess.

File sets used to compare a whole work with the OMR layer stay at written pitch, as the scans are.

## More incomplete works filled (2027-01-01)

Seventeen works that looked open held only a chorale or one movement, or nothing: BWV 36a, 36c, 69a, 70, 80a, 115, 153,
154, 155, 156, 164, 176, 180, 1046a, 1056, 1068 (`PARTIAL`), and BWV 232 above. Three more had been reduced to their
first file because their names use hyphens (`BWV_0037-1`, `BWV_0047-1`, `BWV_0248-1-01`): BWV 37, 47 and the
Christmas Oratorio. Together 147 files, about 260,000 notes; 120 pass validation and 27 have overlaps or open
ties. Alternative versions (`BWV_1056_2a`, `BWV_1068_02_2`) are left out.

Three movements moved to their real number: the last chorale of BWV 70 (M01 to M11), the Air of BWV 1068 (M01 to
M02, 99.8% agreement with Tobi's file) and the Mutopia chorale of BWV 248 (M60 to M12, where it matches).

## Chorale numbers (2027-01-01)

The chorale corpora gave some chorales a movement number that did not fit the cantata, so one movement held two pieces
or the same piece stood under two numbers. Each chorale was compared with every Tobi file of its work and moved to the
movement with the same notes (`CHORALE_MOVEMENT` in `scripts/bulk/make_bulk_config.py`; Breitkopf numbers in brackets):

| Chorale | Was | Now |
|---|---|---|
| Wie schön leuchtet der Morgenstern (86, 195) | 36/1 and 36/5 | 36/4 |
| Das neugeborne Kindelein (178) | 122/1 | 122/6, with 53 |
| Erschienen ist der herrliche Tag (17) | 145/5 | 145/7 |
| Jesus, meine Zuversicht (338) | 145/8 | 145/1 |
| O Herre Gott, dein göttlich Wort (14) | 185/5 | 184/5 |
| Liebster Immanuel (194) | 123/16 | 123/6 |

BWV 145 follows Tobi's numbering, which counts the two opening movements. Transcription ids do not change. A Tobi file
that covers several numbers sits under its first one, so the chorale it contains can still have its own movement.
