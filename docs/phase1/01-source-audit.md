# 01 — Source and tool audit

Status: reviewed (architecture approved 2026-12-07); voice grades updated with pilot evidence, see [06-pilot-report](06-pilot-report.md) · Access date for everything below: **2026-12-07** · Machine-readable version: [`sources/source_registry.json`](../../sources/source_registry.json)

## How this was verified

| Method | Used for | Confidence |
|---|---|---|
| `git clone` of the repository at a recorded commit, then counting files and reading licence files and per-file headers | All GitHub sources | High: numbers below are counted, not quoted |
| Web fetch of the project page (sometimes a cached copy) | Zenodo records, Bach Digital, CPDL, IMSLP, PDMX, Open Goldberg | Medium: must be re-checked live before acquisition |
| Not reachable from the research environment | kern.humdrum.org, bach-digital.de, imslp.org, wikidata.org (network policy) | Low: listed as **unverified** |

No bulk acquisition was done. The clones were used only for inspection and have not been added to this repository.

## Licence tiers (decision)

| Tier | Contents | Where it lives |
|---|---|---|
| **open_core** | Public domain, CC0, CC BY, CC BY-SA (attribution kept, SA obligations tracked per derived file) | Committed to this public repository and released |
| **restricted_local** | CC BY-NC(-SA), CCARH/MuseData licence, no stated licence, unclear chain of title | Local only (`data/restricted/`, git-ignored). Used for cross-checking and non-commercial research, never committed or released |
| **reference_only** | Catalogues, scans, platforms needing per-file audit | Store identifiers and links only |
| **exclude** | Sources whose terms forbid our access pattern (e.g. scraping MuseScore.com) | Not acquired |

An important point: **most of the best-encoded Bach data is not open.** The strongest voice-preserving encodings (KernScores/MuseData, Sapp, Chorale Corpus) are NC or all-rights-reserved. The open core will at first rely on Mutopia (LilyPond), DCML chorales (CC0 but with known errors), CC0 MuseScore projects, and CC BY annotation sets.

## Symbolic score sources

Voice grade = how well contrapuntal voice identity is preserved. **A** means one stream per voice, explicit. **B** means voices exist but share staves or depend on the typesetter. **C** means a closed score or reduction with voices to infer.

| Source | Commit / version | Formats | Counted contents | Editorial basis | Licence | Tier | Voice |
|---|---|---|---|---|---|---|---|
| [Sapp 370 Chorales](https://github.com/craigsapp/bach-370-chorales) | `5010adee06e7` (2026-11-25) | kern | 370 files, 347 BWV tags | Breitkopf 371, 4th ed. (Dörffel c.1875) | CC BY-NC-SA 4.0 | restricted | A |
| [MuseData chorales-185](https://github.com/musedata/humdrum-bach-chorales-185) | `1ffbbe6e7b9d` (2024-08-19) | kern | 185 | BGA xxxix | CCARH licence: academic, single-user, no derivative editions | restricted | A |
| [MuseData Brandenburg](https://github.com/musedata/humdrum-bach-brandenburg) | `ec7aa22c9f27` (2014-06-04) | kern | 21 movements | BGA xix | CCARH licence | restricted | A |
| [KernScores WTC](https://github.com/humdrum-tools/bach-wtc) | `0b4f4d84b90b` (2023-12-10) | kern | 96 (48 preludes and 48 fugues) | BGA xiv | Per file © CCARH 1994/2000 or © D. Huron 1994, "rights to all derivative editions reserved" | restricted | A (fugue voices = spines) |
| [KernScores Inventions/Sinfonias](https://github.com/humdrum-tools/inventions) | `93183f6fdb9a` (2024-04-01) | kern | 15 + 15 | BGA | © D. Huron 1994 | restricted | A |
| [Sapp Art of Fugue](https://github.com/craigsapp/art-of-the-fugue) | `c970eb9e723a` (2025-02-04) | kern | 20 | BGA 25.1 (Rust), BGA 47 | **None stated**, so all rights reserved | restricted (ask) | A |
| [Sapp Musical Offering](https://github.com/craigsapp/bach-musical-offering) | `2487a50d62be` (2024-04-02) | kern | 6 | BGA 31.2 | **None stated** | restricted (ask) | A |
| [Chorale Corpus Bach_JS](https://github.com/Chorale-Corpus/Bach_JS) | `909dc011c716` v1.1 (2026-08-04) | MSCX (authoritative), MEI, MusicXML, TSV | 389 chorales, 303 audio-aligned | Breitkopf ed. 3765 (Alberda) | CC BY-NC-SA 4.0; explicitly bars ML training for commercial products | restricted | A (explicit MuseScore voice per SATB part, 2 staves; corrected after pilot) |
| [DCML bach_chorales](https://github.com/DCMLab/bach_chorales) | `b8169ca06d9e` (2023-09-20) | MSCX, TSV | 361 | Kaiser 2002 (Capella) | **CC0** | open | A (explicit MuseScore voice per SATB part; corrected after pilot). The README warns of "many incorrect accidentals"; the pilot found them rare (99.9% spelling agreement on 20 chorales) |
| [music21 corpus `bach/`](https://github.com/cuthbertLab/music21) | `40e95ae567fe` (2026-11-18) | mxl 408, xml 2, krn 3, rntxt 20 | ~410 chorale movements, keyed `cantata.movement` | Not documented per file (MuseScore 2.1 / Finale exports) | Corpus `license.txt`: some items not for commercial use; no per-file rights | restricted | B |
| [Mutopia BachJS](https://github.com/MutopiaProject/MutopiaProject) | `2144afd6f52d` (2024-11-07) | LilyPond 2.6–2.24 | 265 BWV dirs, 415 pieces, 788 .ly | Varies (mostly BGA) | Per piece: PD 197, CC BY-SA 3.0 174, BY-SA 4.0 14, BY-SA 2.5 14, CC BY 3.0 5, **unmarked 11** | **open** | B overall. Pilot: A for Inventions and Art of Fugue; staff-bound voices in Sinfonias; fugal voices lost in most WTC fugues |
| [DCML bach_solo](https://github.com/DCMLab/bach_solo) | `b8cc9b8922e9` (2026-11-26) | MSCX, TSV | BWV 1001–1013, 136 files (incomplete movement set) | — | CC BY-NC-SA 4.0 | restricted | B |
| [DCML en/fr suites](https://github.com/DCMLab/bach_en_fr_suites) | `9cd6d362ed82` (2025-04-27) | MSCX, TSV | 178 files | — | CC BY-NC-SA 4.0 | restricted | B |
| [ASAP (Bach subset)](https://github.com/fosfrancesco/asap-dataset) | `afc815c75c42` (2023-06-15) | MusicXML, MIDI | 29 WTC prelude/fugue pairs + Italian Concerto | MuseScore community | CC BY-NC-SA 4.0 | restricted | B |
| [Open WTC / Open Goldberg](https://opengoldbergvariations.org/) | — | MuseScore, PDF | WTC I, Goldberg | New edition (2012–15) | **CC0** | open (once source files are located) | B |
| [PDMX](https://zenodo.org/records/15571083) | v9 (2025-06-01) | MXL, MIDI | 250k+ (all composers); 12.29% have licence conflicts | MuseScore user uploads | CC BY 4.0 dataset; per-file licence column | reference | varies |
| [KernScores site](https://kern.humdrum.org/) | unverified | kern | Bach cantatas expected (MuseData derived) | BGA | Mixed, partly behind login | reference | — |
| IMSLP / CPDL | unverified | PDF, some symbolic | — | — | Per file (IMSLP: PD/CC0/BY/BY-SA, NC deprecated; CPDL: GPL-like copyleft) | reference | — |
| MuseScore.com | — | mscz | — | — | Platform ToS | **exclude** (no scraping) | — |

### Annotation layers

| Source | Contents | Licence | Tier |
|---|---|---|---|
| [When in Rome](https://github.com/MarkGotham/When-in-Rome) `1c61fe41b8c2` | Roman-numeral analyses: 371 chorales, 26 WTC I, 5 WTC II, BWV 1004 Ciaccona, B-minor Mass ground | CC BY-SA 4.0; the chorale and fugue analyses (Tymoczko and colleagues) state no licence of their own | open (imported 2026-12-31, see [11](11-harmony-layer.md)) |
| music21 `choraleAnalyses` | 20 Riemenschneider analyses (Jones/Tymoczko) | per music21 corpus | restricted until clarified |
| [BCFB](https://zenodo.org/records/5084914) v2.0 | Figured bass for 139 chorales (MusicXML/kern/MEI, NBA basis) | CC BY 4.0 | open |
| [BCMH](https://github.com/MusicCogCompLab/BCMH) `97dfc249b90a` | 100 chorale reductions + RN | CC BY 4.0. Its scores came from KernScores, whose reuse was agreed 2026-12-08 | open: the Roman numerals only, through When in Rome |
| DCML suites/solo | Harmony, cadence, phrase labels | CC BY-NC-SA 4.0 | restricted |
| [DCML Distant Listening Corpus](https://github.com/DCMLab/distant_listening_corpus) (added 2026-12-12) | Meta-corpus bundling the DCML suites/solo above, plus C.P.E., J.C. and W.F. Bach keyboard works | CC BY-NC-SA 4.0 | restricted |
| [dilemmadata](https://github.com/johentsch/dilemmadata) (added 2026-12-12) | AugmentedNet (353 pieces incl. When in Rome) + DLC merged into one RN format; no Bach beyond the sources above | not stated; per source | reference |
| Commercial printed analyses of the Inventions (added 2026-12-12) | Harmonic analyses sold as sheet music | all rights reserved | reference |

No machine-readable harmonic analysis of the Inventions, the Sinfonias or WTC I Fugue 10 was found (search 2026-12-12). The two-voice harmony used by Punctus is its own reading, checked by hand.

### Catalogue and reference

| Source | Use | Rights note |
|---|---|---|
| Bach Digital (Bach-Archiv Leipzig et al.) | Authoritative work and source IDs (BDW), versions, manuscripts | Reported CC BY-NC 4.0. Store IDs and links, do not bulk-copy into the open catalogue. Live check pending |
| BWV³ (Breitkopf, 2022) | Current numbering and concordances | Print, ©. Cite numbers only |
| Wikidata | Open (CC0) seed for BWV numbers and titles | Unreachable from this environment; verify in pilot |
| Wikipedia "List of compositions by J. S. Bach" | Seed table (BWV, date, genre, scoring) | CC BY-SA 4.0, so it can go in the open catalogue with attribution |

## Key findings

1. **Identifier chaos is real and measurable.** The three main chorale sets use different keys: Breitkopf/Riemenschneider number, a bare BWV such as `BWV 269`, and cantata-movement such as `bwv66.6`. A naive union of their BWV strings gives **503 distinct keys for roughly 370 settings**. A crosswalk table is a prerequisite, not a nice-to-have.
2. **The best voice-preserving data is restricted.** Every A-grade kern source is NC or all-rights-reserved. Two Sapp collections (Art of Fugue, Musical Offering) have *no* licence. That is the cheapest win: ask Craig Sapp.
3. **Mutopia is the backbone of the open core** for organ (complete Orgelbüchlein BWV 599–644, Leipzig chorales 651–668), Inventions/Sinfonias (772–801), Partitas (825–830), Goldberg, cello suites, and solo violin. Its weak point is conversion: there is no robust LilyPond-to-MusicXML path.
4. **The open chorale set (DCML, CC0) has known pitch-spelling errors** (rare in the pilot sample). Fixing it by comparing against restricted sources is fine for *detecting* errors. Copying corrected notes from an NC source into an open file raises a licensing question. The proposed rule: a correction may be applied to the open file only if it is confirmed against a PD scan (BGA/Breitkopf on IMSLP), with the scan cited as the authority.
5. **Cantatas, passions and masses** have no verified open symbolic source. They are CCARH/MuseData (restricted) or need OMR.
6. **DeepBach and BachBot** contribute no independent data. Both reuse the music21 chorales.

## Existing projects and tools: reuse, build on, or replace

| Project | Commit | Licence | What it does | Verdict |
|---|---|---|---|---|
| [music21](https://github.com/cuthbertLab/music21) | `40e95ae567fe` | BSD-3 | Parsing (kern, MusicXML, ABC, MuseData), analysis, export | **Reuse** as the core in-memory model. Fidelity must be measured per format (ornaments, voices) |
| [converter21](https://github.com/gregchapman-dev/converter21) | `3f75379e5e57` | MIT | Better Humdrum/MEI ↔ music21 converters | **Reuse** for kern and MEI import |
| [musicdiff](https://github.com/gregchapman-dev/musicdiff) | `0368856e8561` | MIT | Notation-aware score diff (OMR-NED metric) | **Build on** for cross-source verification (§16) and round-trip tests |
| [ms3](https://github.com/johentsch/ms3) | `44852c798d3f` | GPL-3 | MuseScore → TSV notes/measures/harmonies; DCML standard | **Reuse as an external CLI** (GPL, so keep out of our package imports) |
| [humlib / Humdrum Extras](https://github.com/craigsapp/humlib) | `913e5f97fc5b` | BSD-2 | kern validation, voice tools, conversions | **Reuse** for kern validation |
| [Verovio](https://github.com/rism-digital/verovio) | `1e48ba63d681` | LGPL-3 | kern/MEI/MusicXML/ABC conversion and rendering | **Reuse** for MEI output and visual checks |
| [partitura](https://github.com/CPJKU/partitura) | `427ff875bd5a` | Apache-2.0 | Score/performance structures, note arrays with voice | **Optional** second parser for differential testing |
| [MidiTok](https://github.com/Natooz/MidiTok) / [MusPy](https://github.com/salu133445/muspy) | `4c269c4e204f` / 2024-01 | MIT | Tokenisation, ML datasets | **Out of scope** for Phase 1. Keep the archive tokeniser-independent (§12) |
| [Chorale Corpus meta-repo](https://github.com/Chorale-Corpus/data) | `465e15db7ab6` | per sub-corpus | Multi-composer chorale corpus, Frictionless packaging | **Model to follow** for packaging and metadata. Its Bach data is restricted |
| [DCML corpora](https://github.com/DCMLab/dcml_corpora) | `c38061d9fc7e` | per corpus | Standard layout (MS3 + TSV + metadata.tsv + datapackage) | **Borrow conventions**; don't fork |
| [humdrum-data](https://github.com/humdrum-tools/humdrum-data) | — | — | Makefile-driven fetch of Humdrum repos | **Replace** with our own adapter (we need manifests, checksums, licence gating) |
| [When in Rome](https://github.com/MarkGotham/When-in-Rome) | `1c61fe41b8c2` | CC BY-SA | RN analyses + `remote.json` pointers to external scores | **Reuse** the annotation layer and pattern of remote pointers |
| [Audiveris](https://github.com/Audiveris/audiveris) | `026b901a3662` | AGPL-3 | Classical OMR to MusicXML | **Evaluate** for gaps (cantatas). Run as a separate tool |
| [homr](https://github.com/liebharc/homr) / [oemer](https://github.com/BreezeWhite/oemer) | `e3d6d8208d6c` / `dbe2a933d630` | AGPL-3 / MIT | Neural OMR | **Evaluate** alongside Audiveris on the same pages |
| [PDMX tooling](https://github.com/pnlong/PDMX) | `7abbd6d926d2` | MIT | MuseScore → MusicXML at scale | Reference only |
| DeepBach / BachBot | `6d75cb940f3a` / `6656e866ea67` | MIT | Chorale generation | Not relevant to Phase 1 data |

**No existing project does what the brief asks**: a work/version/edition-aware catalogue across all of Bach with licence tiers, immutable raw archive, voice-identity grading, and cross-source verification. The DCML and Chorale Corpus projects are the closest in spirit, but each covers one repertoire. The proposal is to build a thin orchestration layer and reuse the parsers and diff tools above.

## Open actions before bulk acquisition

1. Ask Craig Sapp for the licence of `art-of-the-fugue` and `bach-musical-offering`, and whether a non-NC licence is possible for the 370 chorales.
2. Ask CCARH whether ML research use and redistribution of *derived features* (not files) is allowed under the MuseData licence.
3. Live-verify Bach Digital terms and any API or OAI-PMH endpoint, plus KernScores Bach holdings (cantatas). This needs a network path this environment lacks.
4. Locate the canonical CC0 source files of Open WTC / Open Goldberg.
5. Resolve the 11 unmarked Mutopia pieces (treat as restricted until then).
