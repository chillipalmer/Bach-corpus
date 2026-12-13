# 05 — Roadmap with measurable milestones

Status: M0 approved 2026-12-07. Pilot (M3–M6) done, see [06-pilot-report](06-pilot-report.md). M1 done 2026-12-10: every BWV work is catalogued (see [08-omr-pilot](08-omr-pilot.md)). M9 OMR pilot done 2026-12-10: homr recommended. M9b OMR scale-up done 2026-12-10: 148 gap works transcribed from BGA scans (BLB Karlsruhe), see [09-omr-scaleup](09-omr-scaleup.md). M2: Noah is contacting Craig Sapp. Bulk (M7) approved 2026-12-08 and run for priorities 1-2, see [07-bulk-report](07-bulk-report.md). M10 release tooling added 2026-12-13 (`scripts/release/build_release.py`, see [release/README](../../release/README.md)); v0.1 not yet published; released without a DOI (Noah, 2026-12-13).

| # | Milestone | Depends on | Done when (measurable) |
|---|---|---|---|
| **M0** | Architecture review | docs 01–05 | Noah signs off, or lists changes that get folded in |
| **M1** | Repository skeleton and catalogue v0 | M0 | Package, CI green; Pydantic models + JSON Schema; catalogue seeded with **all BWV 1–1128 + Anh. entries** as works (from Wikipedia/Wikidata, with Bach Digital IDs as links), each with genre, authenticity and `completeness`; ≥95% of WTC, Inventions, AoF, Musical Offering, chorale movements resolved to movement level; crosswalk covers the 3 chorale numbering schemes with 0 unresolved for pilot items |
| **M2** | Licence actions | M0 (can run in parallel with M1) | Requests sent to Sapp and CCARH; Open WTC/Goldberg source files located; every pilot source has a recorded tier |
| **M3** | Pilot acquisition (brief step 6) | M1 | Adapters for git sources (Sapp, KernScores, DCML, Chorale Corpus, music21, Mutopia) with manifests and checksums; pilot set acquired: **20 chorales, 30 inventions/sinfonias, 8 WTC fugues (3–5 voices), 4 AoF contrapuncti, 2 organ pieces, 1 solo-violin movement**; re-run is a no-op (idempotence test) |
| **M4** | Pilot conversion and fidelity benchmark | M3 | Event tables for all pilot transcriptions; per-converter fidelity report on fixtures: pitch-spelling, onset, duration, tie and voice agreement **≥99.9%** for kern and MSCX; LilyPond path measured and a go/no-go decision recorded; ornament and lyric preservation counted |
| **M5** | Pilot validation and cross-verification | M4 | Every pilot movement with ≥2 transcriptions has a discrepancy report; 100% of discrepancies classified; manual corrections stored as patch records; every pilot transcription has quality and voice grades |
| **M6** | Counterpoint readiness check | M5 | For pilot fugues and inventions: voice count per movement matches the catalogue; no voice overlaps; voice continuity report; sample re-rendered (Verovio) and reviewed by Noah |
| — | **Gate: scale-up review** | M6 | Noah approves bulk acquisition |
| **M7** | Priority-1 bulk | gate | All chorales, Inventions/Sinfonias, WTC, AoF, Musical Offering acquired from audited sources; coverage report shows work, movement and content level; open core has ≥1 grade A/B transcription for **≥90%** of Inventions/Sinfonias and Goldberg, with WTC gaps listed |
| **M8** | Priority-2 bulk | M7 | Goldberg, suites, partitas, organ, solo strings ingested; Mutopia fully catalogued (originals vs arrangements separated) |
| **M9** | OMR pilot for gaps | M4 | Audiveris/homr/oemer benchmarked on 10 BGA pages with ground truth (kern); error rates published; OMR candidate list in `reports/missing_works/` |
| **M10** | Priority-3 and first release | M8, M9 | Cantatas and large vocal works catalogued, with symbolic coverage wherever an open source or verified OMR exists; v0.1 release (DOI dropped 2026-12-13): catalogue, open-core canonical data, manifests, reports, data dictionary, limitations |

## Dependencies and risks

| Risk | Effect | Mitigation |
|---|---|---|
| LilyPond conversion fidelity | Open core shrinks | Benchmark in M4. Fall back to CC0 MuseScore and OMR |
| Licence answers negative or slow | A-grade voices stay restricted | Restricted data still used locally for verification. The open core grows via PD-scan-verified corrections |
| Bach Digital / KernScores not reachable from cloud runners | Catalogue IDs incomplete | Run those adapters on a local machine. Manual workflow |
| Cantata coverage | Largest genre has little open data | OMR plus manual review. Report honestly as a gap |
| Editorial differences mistaken for errors | Wrong "corrections" | Edition-aware diff classification. Human review required |

## Effort shape (rough)

M1–M2 are mostly catalogue work. M3–M6 (the pilot) is where most of the technical uncertainty sits and should be done before any estimates for M7+ are trusted.
