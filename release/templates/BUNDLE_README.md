# Bach corpus v{{version}}: catalogue and open-core data

{{title}}. Released {{date}} from commit {{commit}} of https://github.com/chillipalmer/bach-corpus.

A machine-readable corpus of J. S. Bach's works with a scholarly catalogue, full provenance for every
file, and validation focused on keeping each contrapuntal voice identifiable. This bundle holds only
material that may be redistributed (public domain, CC0, CC BY, CC BY-SA, or released by its encoder).

| Path | Contents |
|---|---|
| `catalogue/` | Works, versions and movements (JSON Lines), chorale numbering crosswalk, JSON Schema |
| `data/raw/` | Original source files, unchanged, checksummed in `sources/manifests/` |
| `data/canonical/events/` | One event table (TSV) per transcription: one row per note or rest |
| `data/derived/` | Automatic voice separation (TSV) and MusicXML renderings |
| `data/harmony/` | Roman-numeral analyses placed on the score timeline, one table per analysis (`index.csv` names each analyst and licence) |
| `sources/` | Source registry, per-file manifests (URL, commit, licence, SHA-256), permissions |
| `reports/` | Coverage against the BWV list, per-movement and per-transcription grades, OMR report |
| `release/` | Work status table, known limitations, OMR review list, release notes |
| `docs/DATA_DICTIONARY.md` | Every file and column explained |
| `SHA256SUMS`, `release_manifest.json` | Integrity and build metadata |

Works: {{works_total}} catalogued, {{works_open}} with open data, {{works_restricted_only}} held only
under non-commercial licences (not included), {{missing_main}} listed works with no known source.
Read `release/LIMITATIONS.md` before relying on the data.

To cite it, give the repository URL and version {{version}}.

Licences: code MIT; catalogue and data CC BY-SA 4.0, with per-file upstream licences in
`sources/manifests/`.
