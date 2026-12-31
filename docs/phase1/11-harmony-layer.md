# 11. Harmony layer

Date: 2026-12-31. Source: [When in Rome](https://github.com/MarkGotham/When-in-Rome) at `1c61fe41b8c2`.

## What it is

504 Roman-numeral analyses by people (no machine-made ones), about 31,000 chords, tied to our scores:

| Source id | Analyses | Analysts | Licence |
|---|---|---|---|
| `wir_tymoczko` | 371 chorales, WTC I fugues 19 and 22, WTC II fugues 7, 11, 16, 23, 24 | Dmitri Tymoczko and colleagues | Published in When in Rome (CC BY-SA 4.0). The analysts state no licence of their own; the project owner chose on 2026-12-31 to publish them with credit |
| `wir_bcmh` | second analysis of 100 chorales | Bach Chorales Melody-Harmony Corpus, converted by Néstor Nápoles López | CC BY 4.0 |
| `wir_gotham` | 24 WTC I preludes, Ciaccona (BWV 1004/5), Crucifixus (BWV 232) | Mark Gotham and colleagues | CC BY-SA 4.0 |

`data/harmony/<id>.tsv` holds the chords, `index.csv` the analyses, `alignments.csv` the other transcriptions
that share the timeline. Columns are in `docs/DATA_DICTIONARY.md`; results are in `reports/harmony/summary.md`.

## How the chords are placed

1. Each analysis is matched to a movement by its collection's own number: the Riemenschneider number is the
   file number of our Sapp 370 chorales, and the WTC goes by book and number. Chorale 150 is not in that set
   and uses BWV 27/6 from Tobi's Notenarchiv.
2. Bars are matched by printed number. A bar split by a repeat sign keeps its number in both, so the half
   after the sign belongs to the same bar. Onsets are in written order, with repeats not unfolded.
3. The placement is tested on the notes: chord tones must fit the sounding notes better there than one or
   two beats or bars away, for the whole piece and for every stretch of 12 chords.
4. Where that fails, a search finds the path through the score that fits best and may jump at a cost.

## What the check found

493 of the 503 analyses with a score sit correctly by bar number alone. Ten needed the search, and
all ten then pass the check:

| Analysis | Difference from our edition |
|---|---|
| Chorales 121, 253, 272, 333 | The analysis gives a repeat once that our score writes out, or numbers its second ending differently |
| Chorales 179, 344 | Written in other note values (chorale 179 at double, 344 in 12/8 against 4/4 with triplets) |
| Chorales 197, 280, 359 | Irregular bars (an added beat, a change to 3/4, a half bar) are counted differently |
| Ciaccona | Our edition counts the pickup as bar 1, so its numbers run one ahead |

The onsets hold in 1,442 of the 1,504 pairs of analysis and open transcription (reference included), 32 of them
transposed. In the rest the transcription repeats, bars or harmonises differently; use the reference there.

## Limits

- An analysis is a reading. Files are kept as published, slips included. In chorale 3 of the BCMH set the
  return to A minor in bar 7 is missing, and in chorale 46 bar 7 moves to E where the music is in D, so
  those bars are spelled in the wrong key. `weak_bars` in the index lists such stretches.
- The Crucifixus has no score in the corpus: BWV 232 holds only one Mutopia movement. Its chords have bars and
  beats but no onsets until that movement is imported (Tobi's Notenarchiv has all 25).

## Rebuild

```bash
python scripts/harmony/make_harmony_config.py <When-in-Rome clone>   # writes harmony/harmony.yaml
python scripts/harmony/build_harmony.py                              # fetch, place, check, report
```
