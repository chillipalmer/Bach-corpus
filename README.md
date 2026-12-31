# Bach corpus

A trustworthy, machine-readable corpus of Johann Sebastian Bach's surviving works, with a scholarly catalogue, full provenance, licence tiers, and validation focused on preserving contrapuntal voice identity.

**Status: Phase 1 bulk acquisition and OMR done; preparing the first public release (v0.1). See [release/](release/README.md).**

| Document | Contents |
|---|---|
| [01 Source and tool audit](docs/phase1/01-source-audit.md) | Verified sources (commits, counts, licences, voice grades) and existing tools to reuse, build on, or replace |
| [02 Coverage and gaps](docs/phase1/02-coverage-and-gaps.md) | Coverage by collection, open versus restricted, gap-filling strategy |
| [03 Catalogue architecture](docs/phase1/03-catalogue-architecture.md) | Work / version / movement / edition / transcription / file model, identifier crosswalk |
| [04 Pipeline, schema, validation](docs/phase1/04-pipeline-schema-validation.md) | Repository layout, pipeline stages, canonical event schema, validation and cross-verification |
| [05 Roadmap](docs/phase1/05-roadmap.md) | Milestones with measurable exit criteria |
| [06 Pilot report](docs/phase1/06-pilot-report.md) | Pilot results: note and voice preservation across sources, discrepancies, decisions needed |
| [Harmony layer](docs/phase1/11-harmony-layer.md) | Roman-numeral analyses from When in Rome on our score timeline |
| [Data dictionary](docs/DATA_DICTIONARY.md) | Every released file and column explained |
| [Known limitations](release/LIMITATIONS.md) | What the open release leaves out or has not verified (generated) |
| [Cutting a release](release/README.md) | How a release is built and re-cut when the open tier changes |
| [Source registry](sources/source_registry.json) | Machine-readable audit |
| [Catalogue schema (draft)](catalogue/schema/catalogue.schema.json) | JSON Schema for catalogue entities |

## Licensing

Code: MIT. Catalogue and open-tier data: CC BY-SA 4.0, with per-file upstream attribution. Material under non-commercial or unclear licences is used only locally for verification and is never committed.

## Running the pilot

```bash
pip install -e ".[convert,dev]"     # LilyPond >= 2.24 must be on PATH for Mutopia files
bachcorpus acquire pilot/pilot.yaml  # pinned, checksummed, idempotent; restricted files go to data/restricted (git-ignored)
bachcorpus pilot pilot/pilot.yaml    # convert -> validate -> cross-verify -> grade -> reports/pilot/
python scripts/reporting/summarise_pilot.py
pytest -q
```

## Building a release

```bash
python scripts/release/build_release.py --check   # tier guards only
python scripts/release/build_release.py           # regenerate release/ docs and build dist/bach-corpus-v<version>.zip
```
