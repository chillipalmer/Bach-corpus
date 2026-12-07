# Bach corpus

A trustworthy, machine-readable corpus of Johann Sebastian Bach's surviving works, with a scholarly catalogue, full provenance, licence tiers, and validation focused on preserving contrapuntal voice identity.

**Status: Phase 1 design. Awaiting architecture review before any pilot or bulk acquisition.**

| Document | Contents |
|---|---|
| [01 Source and tool audit](docs/phase1/01-source-audit.md) | Verified sources (commits, counts, licences, voice grades) and existing tools to reuse, build on, or replace |
| [02 Coverage and gaps](docs/phase1/02-coverage-and-gaps.md) | Coverage by collection, open versus restricted, gap-filling strategy |
| [03 Catalogue architecture](docs/phase1/03-catalogue-architecture.md) | Work / version / movement / edition / transcription / file model, identifier crosswalk |
| [04 Pipeline, schema, validation](docs/phase1/04-pipeline-schema-validation.md) | Repository layout, pipeline stages, canonical event schema, validation and cross-verification |
| [05 Roadmap](docs/phase1/05-roadmap.md) | Milestones with measurable exit criteria |
| [Source registry](sources/source_registry.json) | Machine-readable audit |
| [Catalogue schema (draft)](catalogue/schema/catalogue.schema.json) | JSON Schema for catalogue entities |

## Licensing (planned)

Code: MIT. Catalogue and open-tier data: CC BY-SA 4.0, with per-file upstream attribution. Material under non-commercial or unclear licences is used only locally for verification and is never committed.
