# Course Finder — TODO

Tasks are grouped by priority. Update checkboxes as work is completed and keep this list aligned with `PROJECT_STATUS.md`.

## Now — regular/non-Ashram courses

- [x] Implement multi-course selection with checkbox dropdown; combine selected titles using OR logic with City search.
- [ ] Test multi-select behaviour on desktop and mobile staging, including selecting/deselecting multiple courses, Clear and full reset.
- [ ] Test India focus mask on staging: pan into neighbouring countries, zoom in/out, resize, and confirm the national outline includes Ladakh with no blur seams.

- [ ] Re-check current branch head and confirm all work remains on `optimization`.
- [ ] Re-run coordinate validation and confirm the number of unresolved anomalies (the previous handover noted 8).
- [ ] Review each anomaly against the course address, pincode and reliable location evidence before changing coordinates.
- [ ] Add only verified corrections to `manual_location_fixes.csv`; retain notes explaining the evidence.
- [ ] Re-run the location merge and validation pipeline locally or in a controlled staging run.
- [ ] Inspect duplicate/overlapping markers and course records where useful.
- [ ] Validate the new City search and Sahaj Samadhi course dropdown on desktop and mobile staging.
- [ ] Validate marker colours, clustering, popups and registration links.

## Ashram phase — deferred

- [ ] Keep any retained original Ashram source separate from the active Course Finder pipeline.
- [ ] Ensure no Ashram-hosted course records enter any active Course Finder dataset.
- [ ] Later design and implement Ashram display as a distinct feature, after regular-course optimisation is complete.
- [ ] Before that phase, review the Ashram venue-detection rules for false positives and false negatives.

## Data and performance

- [ ] Verify public JSON contains only the fields required by the frontend.
- [ ] Measure generated JSON size and page load/marker rendering performance.
- [ ] Confirm the map does not download or render Ashram courses during the current phase.
- [ ] Confirm source data remains recoverable and complete after every build.

## Release / operations

- [ ] Run the updated fetch/preparation/final/public pipeline on `optimization`.
- [ ] Confirm Ashram courses are absent from raw active output, normalized output, prepared data, final data and public JSON.
- [ ] Verify the course dropdown is populated dynamically and contains no Ashram-only course titles.
- [ ] Verify staging after each meaningful change.
- [ ] Do not merge, deploy or modify production without explicit approval.
- [ ] Record completed work in `CHANGELOG.md` and update `PROJECT_STATUS.md`.

## Backlog

- [ ] Revisit the globe/Earth-style course browsing experience and country filter requirements.
- [ ] Review mobile layout and usability on a real phone.
- [ ] Add automated checks for record counts, required fields, coordinate bounds and Ashram display exclusion.
