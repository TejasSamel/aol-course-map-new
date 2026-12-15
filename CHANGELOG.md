# Course Finder — Changelog

This log records meaningful project changes. Add newest entries first. Keep entries factual and link them to commits when known.

## 15 December 2026

- Added project handover documentation: `PROJECT_STATUS.md`, `CHANGELOG.md`, `TODO.md` and `TECHNICAL_NOTES.md`.
- Confirmed the working branch is `optimization`; production is out of scope.
- Confirmed Ashram-hosted courses must remain in the complete source/master data. They are deferred only from current map display.
- Inspected the Ashram filtering logic in `build_public_map_data.py`: it is a public-data generation filter, not a source-data deletion.
- Inspected the latest known staging website commit: `2ada248a3f6e9b12fae0f036ee0a82422e808deb` (`Sync course-coloured markers to staging website`).
- Observed that the checked-in public JSON still contained 7,277 records, including 319 records matching the current Ashram venue-detection logic. The public JSON therefore needs a controlled refresh after the regular-course optimisation work; no refresh was triggered during this inspection.

## Earlier work (date/commit to be confirmed)

- Added course-type-coloured map markers and a collapsible course-colour legend.
- Added/maintained a minimized public course JSON build step.
- Added manual coordinate correction support.
- Added coordinate and fee/location review scripts.
- Preserved a separate `ashrams.json` source/reference file for later Ashram work.

> When recording future changes, include the date, what changed, why, relevant file paths, validation performed, and commit SHA if available.
