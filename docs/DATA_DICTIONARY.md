# Data dictionary

What each file in a release contains, column by column. `tests/unit/test_release.py` checks that every
column the pipeline writes is listed here, so this file has to change when a format changes.

Identifiers used throughout:

| Identifier | Form | Meaning |
|---|---|---|
| Work | `W00001` | One catalogue work (one BWV or Anhang number, or one collection) |
| Version | `W00001.V1` | A version of a work (most works have one) |
| Movement | `W00001.V1.M05` | A movement of a version; `M` + order number |
| Transcription | `T000171` | One encoding of one movement from one source. `T5xxxxx` are this project's OMR outputs |
| Source | `sapp370`, `mutopia`, ... | A pinned upstream source; `source_id` in `sources/manifests/<source_id>.jsonl` |

## Catalogue (`catalogue/`)

The JSON Schema for all entities is `catalogue/schema/catalogue.schema.json`. Fields not listed below are
defined there but not yet filled.

### `works.jsonl` (one JSON object per line)

| Field | Meaning |
|---|---|
| `id` | Work identifier |
| `bwv` | BWV number as catalogued (`"1007"`, `"Anh. 113"`, `"153"`) |
| `title` | Title. Cantatas catalogued from chorale sources may carry a placeholder `BWV n` |
| `genre` | Broad genre (`keyboard`, `organ`, `vocal`, `chorale`, `chamber/orchestral`, ...). `unknown` for Anhang entries not yet classified |
| `subgenre` | Finer genre where known (`four-part chorale`, `fugue`, ...) |
| `authenticity` | `authentic` or `disputed`, from the BWV list |
| `completeness` | `complete`, or `fragment`/`lost` where known; empty for Anhang entries not yet assessed |
| `acquisition_status` | `none` = seeded from the BWV list with no transcription; `complete` = covered by the OMR layer |
| `is_collection` | `true` for collection works (e.g. WTC I) whose parts are separate works |
| `parent_work` | Work id of the collection this work belongs to |
| `notes` | Free-text cataloguing notes |

### `versions.jsonl`

| Field | Meaning |
|---|---|
| `id` | Version identifier |
| `work_id` | Parent work |
| `label` | Version label (e.g. `early version`); null for the only or main version |

### `movements.jsonl`

| Field | Meaning |
|---|---|
| `id` | Movement identifier |
| `version_id` | Parent version |
| `order` | Order within the version (1-based) |
| `title` | Movement title |
| `nominal_voices` | Number of contrapuntal voices the movement is written in, where known; used to grade voice identity |
| `other_ids` | Identifiers in other numbering schemes: `breitkopf371` (Riemenschneider/Breitkopf chorale number), `bga` (Bach-Gesellschaft Ausgabe volume), `bwv_as_given` (BWV/movement as the source wrote it), `kern_sct`, `sapp_file`, `chorale_corpus`, `music21` (that source's file key) |
| `provisional` | `true` when the movement was catalogued from a source's own metadata and its order and title are not yet checked |
| `notes` | Free-text notes |

### `crosswalk_chorales.csv`

Links the four-part chorales across numbering schemes by melody fingerprint.

| Column | Meaning |
|---|---|
| `scheme` | Numbering scheme of the claimed identifier (`music21`, `chorale_corpus`, ...) |
| `key` | That scheme's file key |
| `claimed_id` | BWV/movement the source claims |
| `breitkopf_no` | Breitkopf/Riemenschneider number of the best melody match |
| `pivot_bwv` | BWV/movement of that match in the reference (Sapp 370) |
| `title` | Chorale title |
| `score` | Melody-fingerprint similarity of the best match (0-1) |
| `runner_up` | Similarity of the second-best match |
| `soprano_exact` | `True` if the soprano lines are identical |
| `pivot_duplicates` | Other reference chorales with the same melody |
| `id_check` | `agree` or `differs`: does the claimed id match the best match? |
| `status` | `matched` or `review` |

## Event tables (`data/canonical/events/<transcription>.tsv`)

One row per note or rest, in written order (repeats not unfolded). Tab-separated, UTF-8, header row.
Times are exact rationals in whole-note units (`"3/8"`); the `_float` columns are conveniences.
`data/derived/voices_separated/<transcription>.tsv` has the same columns.

| Column | Type | Meaning |
|---|---|---|
| `transcription_id` | str | Transcription the event belongs to |
| `seq` | int | Position of the event in the file (0- or 1-based depending on converter; unique and ordered) |
| `part_id` | str | Part (instrument or staff group) as encoded |
| `staff` | str | Staff within the part as encoded (`1`, `upper`, `left`, ...); empty if the format has none |
| `voice_id` | str | Contrapuntal voice. Never a staff or MIDI channel. Kern spines are `k1`...; inferred voices are `sep1`... |
| `voice_source` | enum | `explicit` (encoded by the source), `inferred` (assigned by an algorithm), `ambiguous` |
| `measure_label` | str | Bar number as printed/encoded; empty if the source has none |
| `measure_index` | int | Sequential bar index from the start (pickup = 0 where encoded) |
| `onset` | rational | Start time from the beginning of the movement |
| `duration` | rational | Written duration (0 for grace notes) |
| `metric_position` | rational | Offset within the bar |
| `is_rest` | bool | `true` for a rest |
| `is_grace` | bool | `true` for a grace note |
| `is_chord_member` | bool | `true` when the note sounds with another note of the same voice at the same onset |
| `step` | str | Pitch letter `A`-`G` (empty for rests) |
| `alter` | int | Accidental in semitones (-2 to 2) |
| `octave` | int | Scientific octave (middle C = C4) |
| `midi` | int | MIDI key number of the spelled pitch |
| `tie` | enum | `start`, `stop`, `continue`, or empty |
| `ornaments` | list | Comma-separated ornaments as written (`trill`, `mordent`, `mordent_upper`, `turn`, ...); never realised |
| `articulations` | list | Comma-separated articulations (`staccato`, `accent`, ...) |
| `fermata` | bool | `true` if the event carries a fermata |
| `lyric` | str | Lyric syllable (not yet filled in this release) |
| `key_sig` | str | Key signature in effect, as the converter reports it (kern style `[f#c#]`; `[]` = none). Empty = not reported |
| `time_sig` | str | Time signature in effect (`4/4`, `c`, ...). Empty = not reported |
| `clef` | str | Clef in effect (`G2`, `F4`, `C3`, `Gv2` = octave-transposing treble). Empty = not reported |
| `editorial` | bool | Encoder marked the event as editorial (not yet set by any converter) |
| `provenance` | str | Where the event comes from in the original file: kern line/column, LilyPond file:line:column, MusicXML element |
| `warnings` | list | Semicolon-separated conversion warnings for this event |
| `event_id` | str | `<transcription_id>:<seq>`, unique across the corpus |
| `onset_float` | float | `onset` as a decimal |
| `duration_float` | float | `duration` as a decimal |

`data/derived/voices_musicxml/<transcription>.mxl` is a compressed MusicXML rendering of each open
event table, with one part per voice.

## Harmony (`data/harmony/`)

Roman-numeral analyses by named analysts, placed on the timeline of one transcription. How they were
matched and checked: `docs/phase1/11-harmony-layer.md`.

### `<harmony id>.tsv`: one row per chord

To join with an event table, take the row's `onset` and `duration` and the notes of the
`reference_transcription` (see `index.csv`) that sound in that span. Use `variant = 0` for one continuous
reading.

| Column | Meaning |
|---|---|
| `harmony_id` | Analysis identifier, `H00001` form |
| `seq` | Row number in the file |
| `variant` | 0 = the analyst's main reading; 1, 2, ... = alternative readings of that bar |
| `measure`, `beat` | Bar and beat as the analyst wrote them (compound metres count dotted beats) |
| `measure_index` | Bar index in the reference transcription's event table |
| `onset`, `duration` | Start and length in whole notes on the reference transcription's timeline. Empty if there is no score |
| `metric_position` | Offset within that bar |
| `key` | Key in force: capital = major, lower case = minor (`Bb`, `f#`) |
| `numeral` | Roman numeral in one spelling (`viiø7`, `V65`) |
| `numeral_as_written` | The analyst's own spelling (`vii/o7`, `V6/5`) |
| `root`, `bass`, `chord_tones` | Note names of the chord, from bass upwards |
| `quality` | Chord type as named by music21 |
| `inversion` | 0 = root position |
| `applied_to` | For applied chords, the degree they point to (`V` in `V7/V`) |
| `is_pivot` | `true` if this row rereads the chord just before it in the new key (same onset, both rows kept) |
| `phrase_end` | `true` if the analyst marked a phrase end or repeat after this chord |
| `form` | The analyst's form label in force, if any |
| `onset_float`, `duration_float` | Decimals of `onset` and `duration` |

### `index.csv`: one row per analysis

| Column | Meaning |
|---|---|
| `harmony_id`, `movement_id`, `bwv`, `title` | The analysis and the movement it belongs to (empty if the movement has no score) |
| `source`, `tier`, `licence`, `attribution` | Source, tier, licence and the credit to give when reusing it |
| `analyst`, `proofreader` | As named in the file |
| `raw_path` | The original RomanText file |
| `reference_transcription` | Transcription whose timeline the onsets use |
| `status` | `aligned`, `check` (placement not confirmed) or `no_score` |
| `method` | `bar-numbers` (placed by printed bar number) or `realigned` (bar numbers differ from our edition) |
| `note_value_scale` | Factor from the analyst's note values to the score's |
| `chord_fit` | Share of sounding note time that belongs to the chords. Passing and neighbour notes keep it under 1 |
| `weak_bars` | Bars where under half of the sounding notes fit the chords |
| `problems` | Chords that could not be placed |
| `chords`, `alternative_chords` | Rows with `variant` 0 and above 0 |
| `keys` | Sequence of keys in the main reading |
| `parse_warnings` | Lines of the file that are not RomanText |

### `alignments.csv`: one row per analysis and open transcription of the movement

| Column | Meaning |
|---|---|
| `harmony_id`, `transcription`, `source` | The pair compared |
| `is_reference` | `true` for the reference transcription |
| `onset_offset` | Add this to the harmony onsets to match this transcription |
| `transposition` | Semitones to move the chords up for this transcription |
| `chord_fit` | Fit after both. 0 = the two overlap too little to compare |
| `usable` | `true` if the fit is within 3 points of the reference: the onsets can be used there |

## Raw files and manifests

`data/raw/<source_id>/<commit>/...` holds original files, unchanged. Each has a row in
`sources/manifests/<source_id>.jsonl`:

| Field | Meaning |
|---|---|
| `source_id` | Source |
| `url` | Upstream repository or page |
| `commit` | Pinned commit, release or engine version |
| `path` | Path inside the upstream source |
| `archive_path` | Path in this repository |
| `sha256` | SHA-256 of the file |
| `bytes` | File size |
| `licence` | Upstream licence, or the permission it is released under |
| `tier` | `open_core` (in the release) or `restricted_local` (used for checking only; the bundle keeps open rows only) |
| `item` | Upstream item the file belongs to |
| `acquired_at` | UTC time of acquisition |
| `adapter` | Acquisition adapter and version |

`sources/source_registry.json` describes every source audited (maintainer, licence, tier, counts,
genres, voice grade). `sources/permissions/` holds the permissions that put sources in the open tier.

## Grades

Each transcription has a quality grade and a voice grade (`bachcorpus.pipeline.grade`).
Agreement is measured only against an *independent* transcription (a different encoding lineage).

| Quality | Meaning |
|---|---|
| A | No validation errors, at least 99.5% pitch/onset agreement, and the timelines stay aligned |
| B | No validation errors and at least 97% agreement (or A-level agreement with timeline drift) |
| C | Validation errors, or 90-97% agreement |
| D | Under 90% agreement |
| Unverified | No independent transcription to compare with (C if validation fails) |

| Voice | Meaning |
|---|---|
| A | At least 99% of notes have an explicit voice, the voice count equals `nominal_voices`, and voice consistency with a trustworthy independent transcription is at least 0.98 |
| B | At least 90% explicit and consistency at least 0.9 |
| C | Voices must be inferred or are ambiguous |

Validation checks bar lengths against the time signature, ties, overlaps within a voice and voice
continuity. It never applies style rules such as parallel fifths.

## Reports

### `reports/bulk/transcriptions.csv` (open rows only in a release)

| Column | Meaning |
|---|---|
| `transcription` | Transcription id |
| `movement_id`, `bwv` | Movement and its BWV/movement label |
| `source`, `tier`, `licence`, `format` | Source, tier, licence and file format |
| `arrangement` | Non-empty if the file is an arrangement, not Bach's own scoring (excluded from coverage) |
| `match_status` | How the file was matched to the catalogue |
| `notes` | Number of notes |
| `main_voices` | Number of voices carrying most of the notes |
| `errors` | Number of validation errors |
| `explicit_voice_share` | Share of notes with an explicit voice |
| `best_agreement` | Best pitch/onset agreement with an independent transcription |
| `voice_consistency` | Voice agreement with that transcription |
| `voice_grade`, `quality_grade` | Grades (above) |
| `timeline_drift` | `True` if the alignment needed drift tolerance |
| `voice_separated` | `True` if a voice-separated layer was made |
| `error` | Conversion error, if any |

### `reports/bulk/movements.csv`

| Column | Meaning |
|---|---|
| `movement_id`, `bwv`, `work_bwv`, `group`, `title`, `nominal_voices` | Movement and catalogue context |
| `transcriptions`, `converted` | Transcriptions found (all tiers) and converted |
| `open_transcriptions` | Open, non-arrangement transcriptions |
| `best_open_quality`, `best_open_voice` | Best grades among open transcriptions |
| `best_quality_any` | Best quality grade in any tier |
| `max_agreement` | Highest pairwise agreement for the movement |
| `voice_separated_layer` | `True` if an inferred-voice layer exists |

### `reports/bulk/coverage.csv`

| Column | Meaning |
|---|---|
| `group`, `bwv_range` | Genre group and its BWV range |
| `works_with_data`, `movements` | Works and movements with any transcription |
| `movements_with_open_text` | Movements with an open transcription |
| `open_quality_A_or_B` | Movements whose best open transcription is quality A or B |
| `open_voice_grade_A` | Movements whose best open transcription is voice grade A |
| `verified_A_or_B_any_tier` | Movements with quality A or B in any tier |
| `restricted_only` | Movements with restricted transcriptions only |

`reports/bulk/coverage_bwv.md` compares the catalogue with the full BWV list;
`reports/bulk/missing_bwv.csv` lists works with no source (`bwv`, `genre`).

### `reports/omr/omr_works.csv`

| Column | Meaning |
|---|---|
| `bwv`, `bga`, `section` | Work, BGA volume and the section title in the scan |
| `batch`, `status` | Processing batch and status (`done`) |
| `transcription` | OMR transcription id (`T5xxxxx`) |
| `pages`, `pages_without_output`, `bga_pages` | Pages processed, pages OMR failed on, BGA page range |
| `notes`, `bars` | Notes and bars recognised |
| `bar_fill` | Share of bars whose length matches the time signature |
| `quality_grade` | Grade (above), from agreement with an independent transcription where one exists |
| `agreement_tobi` | Pitch/onset agreement with the Tobi's Notenarchiv transcription of the same work |
| `broken_ties`, `overlaps` | Validation counts |
| `validation_ok` | `True` if validation found no errors |

## Release files (`release/`)

### `work_status.csv`: one row per catalogue work

| Column | Meaning |
|---|---|
| `work_id`, `bwv`, `title`, `genre`, `authenticity` | From the catalogue |
| `status` | `open` (at least one open transcription), `restricted_only` (data exists but may not be released), `conversion_failed` (a transcription exists but could not be converted), `none` (no transcription) |
| `coverage` | `full` or `partial` (only some movements, e.g. cantata chorales); empty when there is no data |
| `movements_with_data` | Movements with any transcription |
| `open_transcriptions`, `restricted_transcriptions` | Counts |
| `open_sources`, `restricted_sources` | Semicolon-separated sources in each tier |
| `best_open_quality`, `best_open_voice` | Best grades among open transcriptions |
| `omr_only` | `true` if the only open data is OMR |
| `omr_grade`, `omr_agreement_tobi` | OMR grade and agreement (see `omr_works.csv`) |

### `omr_review.csv`: OMR works to review

Same columns as `omr_works.csv` (subset), plus `review_reason`. Sorted with D first, then C, then
unverified, lowest agreement first.

### Other release files

`LIMITATIONS.md` (what is missing or unverified), `RELEASE_NOTES.md`, and in the bundle `README.md`,
`release_manifest.json` (version, commit, counts, excluded sources) and `SHA256SUMS`.
