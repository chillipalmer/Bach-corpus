# 02 — Coverage audit and gaps

Status: draft · Basis: sources counted in [01-source-audit](01-source-audit.md), 2026-12-07.

> The "approx. size" column comes from standard reference counts and is only there to give a sense of scale. It is **not** the denominator for coverage. The real denominator comes from the master catalogue (milestone M1). Coverage is reported at three levels (work, movement, musical content), never as one BWV percentage.

Legend: ● complete or near-complete · ◐ partial · ○ none verified · (O) open tier · (R) restricted tier

## Coverage matrix by collection

| Collection | Approx. size | Open core | Restricted (local cross-check) | Independent transcriptions | Gap / risk |
|---|---|---|---|---|---|
| Four-part chorales (BWV 250–438 + cantata/passion chorales) | ~370–400 settings | ◐ DCML 361 (CC0; pilot: voices A, rare spelling errors); ◐ Mutopia handful | ● Sapp 370, ● Chorale Corpus 389, ● music21 ~410, ◐ MuseData 185 | 3–4 | Open set needs error correction against PD scans. ID crosswalk essential |
| Inventions & Sinfonias BWV 772–801 | 30 | ● Mutopia (O) | ● KernScores (R) | 2 | LilyPond conversion fidelity |
| WTC I & II BWV 846–893 | 96 | ◐ Mutopia ~20 dirs; ◐ Open WTC I (CC0, files TBC) | ● KernScores 96 (R); ◐ ASAP 58 (R) | 2–3 | **WTC II has no verified open source** |
| Art of Fugue BWV 1080 | ~20 | ◐ Mutopia BWV1080 dir | ● Sapp 20 (no licence) | 2 | Licence request to Sapp |
| Musical Offering BWV 1079 | 13 | ◐ Mutopia BWV1079 dir | ● Sapp 6 (no licence) | 1–2 | Canons need realisation policy: a written puzzle canon is not the same as a resolved canon |
| Goldberg Variations BWV 988 | 32 | ● Mutopia; ● Open Goldberg (CC0, files TBC) | — | 2 | — |
| English / French Suites BWV 806–817 | 12 suites | ◐ Mutopia (806, 807, 814, 816, 817) | ● DCML 178 files (R) | 1–2 | 808–813, 815 open gap |
| Partitas BWV 825–830 | 6 | ● Mutopia | — | 1 | Single source, so no cross-check |
| Organ chorale preludes | ~200 | ● Orgelbüchlein 599–644, ● Leipzig 651–668, ◐ CÜ III 669–689, scattered others (Mutopia) | — | 1 | Single source. Manual/pedal voice identity varies |
| Organ trio sonatas BWV 525–530 | 6 | ◐ Mutopia 528, 529 | — | 1 | 525–527, 530 gap |
| Organ free works (preludes, fugues, toccatas, BWV 582) | ~60 | ◐ Mutopia ~10 | — | 1 | Large gap |
| Solo violin BWV 1001–1006 / cello 1007–1012 / flute 1013 | 13 works | ● Mutopia | ◐ DCML bach_solo (R) | 2 | **Implied polyphony**: voices are not separable from notation. Flag, don't invent |
| Lute works BWV 995–1000 | ~7 | ◐ Mutopia 996–999 | — | 1 | Tablature-origin and arrangement issues |
| Chamber sonatas (violin, flute, gamba) | ~20 | ◐ Mutopia 1017, 1030, 1031 | — | 1 | Mostly gap |
| Brandenburg Concertos BWV 1046–1051 | 6 | ◐ Mutopia 1046, 1047, 1050 | ● MuseData 21 mvts (R) | 1–2 | 1048, 1049, 1051 open gap |
| Orchestral suites BWV 1066–1069 | 4 | ◐ Mutopia 1068 | CCARH (unverified) | 1 | Gap |
| Concertos (violin, keyboard) | ~20 | ◐ Mutopia 1041–1043, 1055, 1056 | — | 1 | Gap |
| Sacred cantatas | ~200 | ○ (Mutopia: BWV 16 only, plus fragments) | KernScores/MuseData (unverified count) | 0–1 | **Largest gap**. Candidates: CCARH (R), OMR of BGA scans |
| Secular cantatas | ~40 | ◐ Mutopia 208 | — | 0–1 | Gap |
| Passions, B-minor Mass, oratorios, Magnificat | ~6 large works | ◐ Mutopia 232, 248 (check completeness) | CCARH: St Matthew, St John, B-minor Mass listed | 1 | Large, multi-movement. Lyrics and vocal identity essential |
| Motets BWV 225–231 | ~7 | ◐ Mutopia 230 | CPDL (unaudited) | 1 | CPDL per-file audit |
| Songs/arias (Schemelli, Notenbüchlein) | ~70 | ◐ Mutopia 454, 508–516 | — | 1 | — |
| Anna Magdalena Notebook (BWV Anh.) | ~20 | ● Mutopia Anh. 113–131 | — | 1 | **Many are not by Bach** (authenticity filter needed) |
| Disputed / spurious (e.g. BWV 565 attribution debate) | — | Present in Mutopia | — | — | Catalogue authenticity field gates training use |
| Lost works | — | catalogue only | — | — | — |

## What is not yet measurable

- **Bach cantatas on KernScores.** CCARH lists "Cantatas" and the three big vocal works in its holdings. The count and licence of the KernScores web copies could not be verified from this environment.
- **Exact Mutopia work-level coverage.** The 265 directories include alternate versions (e.g. 1006a, 1056R, 653b) and arrangements (guitar duos, string ensembles: about 34 pieces mention arrangement or transcription). These must be catalogued as transcriptions, not counted as coverage of the original.
- **PDMX Bach subset.** It could fill gaps, but needs per-file licence and quality screening first.

## Gap-filling strategy (ordered by cost and trust)

1. **Licence requests** (cheap, high value): Sapp (AoF, Musical Offering, 370 chorales), CCARH (derived-feature use).
2. **Mutopia ingestion**: largest open win for keyboard, organ and solo strings.
3. **CC0 MuseScore projects** (Open WTC/Goldberg) and per-file-audited IMSLP/CPDL symbolic files.
4. **OMR of PD scans** (BGA on IMSLP) for cantatas, organ free works, WTC II and the missing suites. Audiveris, homr and oemer get benchmarked on pilot pages, and every OMR output is graded *Unverified* until reviewed.
5. **Manual transcription**: last resort. Track it in `reports/missing_works/`.

## Voice-identity readiness (updated with pilot evidence)

| Grade | Sources | Implication |
|---|---|---|
| A (one stream per voice, explicit) | All kern sources; Chorale Corpus and **DCML chorales** (explicit MuseScore voice per SATB part); Mutopia Inventions and Art of Fugue open score | Chorales, Inventions and AoF are counterpoint-ready in the open core |
| B (voices tied to staves) | Mutopia Sinfonias (middle voice split when it changes hands), music21 | Notes reliable; voice labels need re-assignment |
| C (voices ambiguous) | Mutopia WTC fugues using temporary `<< \\ >>` voices (6 of 8 in the pilot) | Voice separation needed before counterpoint use |
| N/A | Solo strings implied polyphony | Store notated voices only; implied voices in a separate analytical layer later (Phase 2) |
