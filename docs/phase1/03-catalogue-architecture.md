# 03 — Catalogue architecture

Status: draft for review · Draft schema: [`catalogue/schema/catalogue.schema.json`](../../catalogue/schema/catalogue.schema.json)

## Design principles

- **BWV is an attribute, not a key.** One BWV number can cover a collection (BWV 846–869 are numbers within the WTC; BWV 1079 is a whole collection). One composition can carry several numbers (BWV 653/653a/653b; BWV 1006/1006a; BWV³ renumberings and `Anh.` moves). Stable internal IDs are minted once and never reused.
- **Facts carry provenance.** Any field that scholars dispute (date, authenticity, scoring, parentage) is stored as one or more `claims`, each with a source and confidence. A "current view" value is derived from them.
- **null means unknown.** No defaults are inferred.

## Entity model (FRBR-like, adapted to music)

```
Work ──< Version ──< Movement
  │         │            │
  │         └──< Edition (published or manuscript source, e.g. BGA vol. xiv, NBA, P 415)
  │                         │
  └── relationships         └──< Transcription (one digital encoding by one encoder/project)
                                         │
                                         └──< File (one immutable raw artefact, checksummed)
```

| Entity | ID pattern | Meaning | Examples |
|---|---|---|---|
| **Work** | `W00001` | A composition as an abstract entity, or a **collection** (`is_collection: true`) | WTC I (collection); Fugue in C major from WTC I; Cantata BWV 140 |
| **Version** | `W00001.V1` | A distinct compositional state of a work by the composer: early/late version, revision, parody | BWV 1006 vs 1006a; BWV 653 vs 653b |
| **Movement** | `W00001.V1.M03` | An ordered constituent of a version. Nested `section` allowed (aria → ritornello is out of scope for now) | Cantata 140, no. 7 chorale |
| **Edition** | `E0001` | A **source of the text**: manuscript, print, or modern edition. Linked to Bach Digital source IDs where available | BGA vol. 39; Breitkopf 371 Choralgesänge (Dörffel); autograph P 415 |
| **Transcription** | `T000001` | One digital encoding of one movement (or work) from one edition by one encoder | Sapp kern of BWV 269; DCML MSCX of chorale 001 |
| **File** | SHA-256 | Immutable raw artefact. A transcription may consist of several files | `chor001.krn` @ commit `5010ade…` |
| **Source** | slug | A provider/repository in the source registry | `craigsapp-370`, `mutopia` |

### Work fields

`id`, `bwv` (current), `bwv_history[]` (e.g. BWV¹, BWV², BWV³, Anh. numbers with catalogue edition), `bach_digital_id`, `other_ids` (BG, NBA volume, Riemenschneider, Breitkopf numbers, Wikidata QID), `title`, `aliases[]` (with language), `parent_work` (collections), `genre`, `subgenre`, `instrumentation[]` (normalised vocabulary plus original wording), `key`, `date` (`{earliest, latest, text, claims[]}`), `period` (Weimar, Köthen, Leipzig…), `place`, `authenticity` (enum below + claims), `completeness` (`complete|fragment|unfinished|reconstructed|lost`), `relationships[]`, `notes`, `acquisition_status`, `validation_status`, `licence_summary` (derived from transcriptions).

### Authenticity enum (brief §14)

`authentic` · `authentic_borrowed_material` · `bach_arrangement` (of another composer, e.g. Vivaldi concerto transcriptions) · `collaborative` · `disputed` · `formerly_attributed` · `reconstruction` (modern reconstruction or completion) · `other_composer` · `lost`

The default training filter is `authentic` only. Every other value needs an explicit opt-in.

### Relationship types

`version_of`, `revision_of`, `parody_of` (secular to sacred reuse), `arrangement_of`, `transcription_of` (instrumental), `borrows_material_from`, `shares_chorale_melody` (with tune ID such as Zahn number), `same_harmonisation_as`, `part_of_collection`, `reconstruction_of`, `contrafactum_of`, `doubtful_attribution_alternative`.

Relationships form **leakage groups**: the connected components over all types except `part_of_collection`. Future train/test splits must keep each group whole (brief §23). Shared chorale melodies are the obvious case.

### Edition and transcription fields

Edition: `id`, `type` (`autograph|manuscript_copy|first_print|historical_edition|critical_edition|modern_edition`), `siglum` (e.g. D-B Mus.ms. Bach P 415), `bach_digital_source_id`, `title`, `editor`, `publisher`, `year`, `scan_urls[]`, `rights` (for scans).

Transcription: `id`, `movement_id` (or `work_id`), `edition_id` (the editorial basis claimed by the encoder; null if undocumented), `source_id`, `encoder`, `method` (`manual|ocr_omr|conversion|unknown`), `format`, `licence` (SPDX or custom), `tier`, `files[]`, `voice_grade` (A–C, N/A), `quality_grade` (A–D, Unverified; brief §22), `is_preferred` (+ `preference_reason`), `derived_from` (another transcription), `notes`.

## Identifier crosswalk

The chorale audit shows why this matters: three sets use three schemes, and a naive union of BWV strings returns 503 keys for about 370 settings. The crosswalk table (`catalogue/crosswalk.csv`) maps each external key to an internal movement ID:

| scheme | key | movement_id | confidence | evidence |
|---|---|---|---|---|
| breitkopf371 | 1 | W0312.V1.M01 | high | Sapp header `!!!SCT: BWV 269` |
| music21 | bwv66.6 | W0066.V1.M06 | high | filename convention |
| chorale_corpus_B | B001 | W0253.V1.M01 | high | metadata `BWV 253` |

Matching rules: exact identifiers first, then a **musical fingerprint** (soprano pitch-class/rhythm sequence, transposition-invariant) to confirm or catch mislabels. Unresolved matches go to `reports/discrepancies/`.

## Storage

- Authoring format: **JSON Lines**, one file per entity type (`works.jsonl`, `versions.jsonl`, `movements.jsonl`, `editions.jsonl`, `transcriptions.jsonl`, `relationships.jsonl`, `claims.jsonl`). It diffs cleanly in git and is validated by JSON Schema (Pydantic models generate the schema).
- Query format: **SQLite** built from the JSONL in CI (searchable metadata database, §28), plus Parquet exports for analysis.
- Catalogue seeding: Wikipedia list (CC BY-SA) and Wikidata (CC0) for the open catalogue skeleton. Bach Digital IDs are added as cross-references and links, without bulk-copying NC metadata text. BWV³ numbers are entered from the print catalogue as facts with citation.
