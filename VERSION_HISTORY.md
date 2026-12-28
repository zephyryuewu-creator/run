# Version history

## V1.1 → V1.2 — 2026-11-15

- **Previous baseline:** `b54a9a3ba20b3fadf1f57faad3c566441ed14970`.
  The previous workflow and Tracks component are preserved at
  `versions/V1.1/.github/workflows/gh-pages.yml` and
  `versions/V1.1/src/components/TracksPage.tsx.snapshot`.
- **Changed:** `scripts/import_fit.py` scans `FIT_OUT/` and merges validated
  runs into the Pages build data. Repeated FIT files count once, ambiguous
  overlaps are reported, and a confirmed match can add a missing route.
  `.github/workflows/gh-pages.yml` imports FIT on publication and triggers on
  uploads to `master`; manual reruns remain available.
  `src/components/TracksPage.tsx` no longer rejects valid short routes solely
  because of their encoded length. `FIT_OUT/README.md` explains the upload
  and publishing steps; `scripts/tests/test_import_fit.py` tests the importer.
- **Preserved:** original FIT files, the Excel workbook, Nike data and sync
  workflow, output units, existing map layout, language setting, and
  the original Excel importer. No sample activity was committed.
- **Verified locally:** 14 Python import tests, 4 units tests, and all 8
  map/build tests passed; the production build completed. Black and Ruff
  checked the two new Python files. The two-stage import left the empty-FIT
  build unchanged and imported one short route from two identical FIT copies.
  On Windows, the initial Prettier run reported checkout CRLF differences;
  `pnpm run check --end-of-line auto` passed.
- **Limitations:** FIT tests use synthetic outdoor and indoor files; no user
  FIT was published for testing. Historical FITs remain inputs for every build.

## V1.2 → V1.3 — 2026-12-27 (US Eastern)

- **Previous baseline:** `47cab498b49a3dfd82363dc38dfa9afa3bc31092`.
  The original `scripts/import_fit.py` is preserved byte for byte at
  `versions/V1.2/scripts/import_fit.py.snapshot`.
- **Changed:** `scripts/import_fit.py` now reads the optional catalog
  `src/static/gpx-runs.json` during the existing Pages merge step.
  The single entry pairs `GPX_OUT/Morning_Run.gpx` with the Strava summary
  because the track has no timestamps. The build verifies the file digest,
  encodes its coordinates, counts the run once and updates totals.
  `scripts/tests/test_import_gpx.py` covers repeated imports without FIT,
  a changed file, and unlisted tracks.
- **Preserved:** the raw GPX, workbook, Nike and FIT inputs, existing FIT
  matching, site layout, units, workflows and legacy GPX sync are unchanged.
- **Verified locally:** all 17 Python import tests, 4 unit tests and 8 map
  and build tests passed. The production build, Prettier, and Black and
  Ruff on the two changed Python files passed. All 23 prior activities
  matched the baseline exactly. The build has 24 activities and 3 routes.
  Mapbox polyline decoding matched all 2,607 original points at five-decimal
  precision. Chromium showed the run once in the log and in Tracks, with
  the San Diego route on the map and one activity in California.
- **Limitations:** the activity summary uses 07:08 San Diego local time
  on Dec 13, 2026, 5.01 mi and an approximate 44 min. The displayed average
  pace is an estimate. No point times or splits were inferred. Only listed
  single-segment tracks are included. Uploading a GPX alone does not trigger
  Pages. A separate export of the same activity can have a different digest.
  The pre-existing repository-wide Ruff failures are outside this change.
