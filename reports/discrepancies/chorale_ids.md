# Chorale identifier crosswalk: items for review

Generated from `catalogue/crosswalk_chorales.csv` (fingerprint = soprano + bass interval sequences, pivot = Sapp 370 / Breitkopf numbering).

| Source | Items | Matched automatically | Needs review |
|---|---|---|---|
| music21 | 410 | 322 | 88 |
| chorale_corpus | 389 | 328 | 61 |
| dcml | 361 | 343 | 18 |

- Pivot settings matched in all three other sources: **297 of 370**; in at least one: 339.
- Pivot settings whose soprano and bass are interval-identical to another pivot setting (the 371 collection prints some settings twice, sometimes transposed): **30**.
- Identifier checks on automatic matches: chorale_corpus agree: 186, chorale_corpus agree-work-only: 136, chorale_corpus differs: 6, dcml agree: 218, dcml differs: 125, music21 agree: 298, music21 differs: 8, music21 movement-differs: 16

Interpretation:
- `agree-work-only` (Chorale Corpus) means the source gives only the cantata number, not the movement.
- DCML numbering follows Breitkopf for the first part of the collection and then drifts (e.g. DCML 310 = Breitkopf 311), so DCML numbers cannot be used as Breitkopf numbers.
- `movement-differs` / `differs` cases include genuine version labels (music21 `-sc`, `-lz`, `-w` suffixes are different versions of a movement) and likely mislabels in one source (e.g. music21 `bwv184.5` vs Sapp `185/5`; music21 `bwv123.6` vs Sapp `123/16`). They are listed for human review in `chorale_ids_review.csv` (322 rows); none has been "corrected" automatically.
