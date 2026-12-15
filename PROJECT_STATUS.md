# Course Finder — Project Status

Last updated: 15 December 2026  
Working repository: `TejasSamel/aol-course-map-new`  
Working branch: `optimization`

## Project goal

Maintain the Art of Living Course Finder map: a simple, attractive way to explore upcoming courses by location, search/filter courses, and open useful course details and registration links.

## Working rules

- Work on the `optimization` branch only unless the user explicitly approves another branch.
- Do not modify or deploy production as part of this work.
- Preserve the complete source/master course dataset.
- Ashram-hosted courses must remain in the source data. For the current phase, exclude them only from the map's public/display dataset. Revisit Ashram display as a later phase.
- Prefer small, reviewable changes. Verify generated data and staging before considering a task complete.
- Do not trigger the data-refresh workflow unless the user asks or approves.

## Current known implementation

- The repository contains a Python data-preparation pipeline and a static Leaflet website.
- `fetch_all_india_hp.py` fetches in-person program data.
- `prepare_map_ready_courses.py` normalizes source records and prepares map coordinates and fields.
- `merge_manual_locations.py` applies approved manual coordinate corrections.
- `build_public_map_data.py` creates a minimized public JSON file for the website.
- `website/index.html` is the website copy used for the public/staging folder.
- `website/courses_for_map_final.json` is the map's public course data.
- `.github/workflows/update-map.yml` runs the fetch, prepare, merge, public-data build and website-copy steps when manually dispatched.

## Last verified repository snapshot

At the last inspection on 15 December 2026:
- Branch: `optimization`
- Branch head inspected: `2ada248a3f6e9b12fae0f036ee0a82422e808deb`
- Last commit message: `Sync course-coloured markers to staging website`
- Public JSON contained 7,277 records.
- Applying the current Ashram venue-detection logic to that JSON identified 319 Ashram-hosted records.
- The public JSON had not yet been regenerated after the Ashram exclusion logic was added. This is a known stale-output condition, not a reason to delete or alter source records.

These are snapshot observations, not guaranteed live counts. Re-check branch head and generated data before relying on them.

## Current design / product decisions

- Keep the map easy to use as a course viewer, not a cinematic experience.
- Retain the Earth/globe-style direction discussed for the course viewer, with country filtering where applicable.
- Keep the interface clear, vibrant and usable; avoid an overly dark or cluttered presentation.
- Ashram-hosted courses are deferred from map display, not removed from the master dataset.

## Immediate work queue

1. Continue optimising regular/non-Ashram courses.
2. Review the coordinate anomalies identified in the previous working session (the earlier handover recorded 8; re-run checks to confirm the current count).
3. Check that the Ashram filter is applied only in public/display data generation and that source/master data remains complete.
4. Regenerate the public data on the optimization branch only when ready and approved.
5. Verify counts, map behaviour, filters, markers, popups and registration links on staging.
6. Revisit Ashram courses as a separate later phase.

## How to resume in a new chat

Start with: **"Continue Course Finder. Read PROJECT_STATUS.md, TODO.md, CHANGELOG.md and TECHNICAL_NOTES.md first. Work on optimization only; do not touch production."**

Then inspect the current GitHub branch and relevant files before editing. Treat these documents as a handover, but treat the current repository contents as the source of truth for code and data.
