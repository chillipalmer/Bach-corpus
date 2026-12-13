# Cutting a release

Everything in a release is generated from the repository by `scripts/release/build_release.py`,
configured by `release/release.yaml`. Only the open tier is ever bundled; the build refuses to run if
any file traces back to a restricted source, has a restricted manifest row, or fails its checksum.

| File | Edited by hand? |
|---|---|
| `release/release.yaml` | Yes: version, date, excluded sources, what goes in the bundle |
| `release/templates/*.md` | Yes: wording of the limitations, release notes and bundle README |
| `docs/DATA_DICTIONARY.md` | Yes (a test fails if a column is missing from it) |
| `CITATION.cff`, `.zenodo.json` | Authors, abstract and keywords by hand; version, title and date are set by the build |
| `release/LIMITATIONS.md`, `RELEASE_NOTES.md`, `work_status.csv`, `omr_review.csv` | No: generated |

## Steps

1. Make sure the pipelines and reports are current (`reports/bulk/*`, `reports/omr/*`, and
   `python scripts/reporting/coverage_vs_bwv.py <bachproject clone>` for `missing_bwv.csv`).
2. Set `version` and `date` in `release/release.yaml`.
3. `python scripts/release/build_release.py` regenerates the release documents and writes
   `dist/bach-corpus-v<version>.zip` (git-ignored). `--check` runs only the guards, `--docs` only the
   documents, `--draft` builds before the citation authors are filled in.
4. Commit the regenerated documents, merge to the default branch, and tag `v<version>`.
5. Publish a GitHub release from the tag and attach the zip. If the repository is switched on in
   Zenodo's GitHub integration, Zenodo archives the tagged snapshot and mints a DOI, using
   `.zenodo.json` for the metadata (it takes precedence over `CITATION.cff`). Add the DOI badge to the
   main README afterwards.

## Re-cutting after the open tier changes

- **A source becomes open** (for example Tobi's Notenarchiv, if its maintainer grants permission):
  switch its tier in the source's config script and in `sources/source_registry.json`, re-run its
  pipeline so its manifest rows say `open_core` and its event tables are committed, remove it from
  `restricted_sources` in `release/release.yaml`, then bump the version and rebuild.
- **A new open source arrives** (for example Craig Sapp's bulk kern files): import it as `open_core`,
  re-run the pipelines and coverage report, bump the version and rebuild.

Zenodo gives each release its own version DOI under one concept DOI, so v0.1.1 or v0.2 can follow
without breaking citations of v0.1.
