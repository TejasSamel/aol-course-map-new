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
- [ ] Browser-test smart searches: `AMP in Pune`, `7 day AMP`, `AMP 7 days in Pune`, and `Blessings in Pune`.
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


## Latest follow-ups — 2026-12-17
- [ ] Verify staging serves the latest 6,900-record public JSON committed in run #8.
- [ ] Explain the difference between 6,900 public records and 6,250 selectable courses; inspect presentation classification for the 650 records not counted.
- [ ] Audit Ashram exclusion across every active data stage. The latest run reported zero excluded at build time; verify this is correct and that no Ashram courses appear in active map data.
- [ ] Browser-test the distinct category palette and matching map markers.
- [ ] Browser-test the newly styled City and Select Courses controls on desktop and mobile.
- [ ] Confirm the Course colours legend remains removed.
- [ ] Keep root and website frontend copies synchronized after every edit.
- [ ] Keep production repository and production deployment untouched unless the user explicitly approves.

- [ ] Browser-test `advance course in Pune` and `advanced course in Pune` against `AMP in Pune`.

- [ ] Browser-test `DSN with Amol Wagle`, `AMP by Amol Wagle`, and `AMP in Pune with Amol Wagle`.

- [ ] Browser-test partial teacher queries (`DSN with`, `DSN by`) while typing, then complete teacher-name filtering.

- [ ] Verify search placeholder and single-line Course Type control on narrow Android/iOS screens.

- [ ] Browser-test `DSN`, `DSN with`, and `DSN with Amol Wagle` after regex correction.

- [ ] Browser-test teacher-only, language, date-range, and typo-tolerant searches across representative courses.


## Smart-search parser correction — 2026-12-17
- [ ] Browser-test `advance course in Pune` and `advanced course in Pune` against `AMP in Pune`.
- [ ] Browser-test `AMP with Amol Wagle`, `AMP with Amol Wagle in Pune`, and `AMP by Amol Wagle` to verify teacher and trailing location filters.
- [ ] Confirm searches with teacher + language/date retain every requested filter.


## Direct teacher-name search — 2026-12-17
- [ ] Browser-test `DSN Anand Rajendran` and `Anand Rajendran` without a `with`/`by` connector.
- [ ] Compare with `DSN with Anand Rajendran` and test direct teacher + city combinations.


## Partial direct teacher-name matching — 2026-12-17
- [ ] Browser-test `DSN Amol`, `DSN Amol Wagle`, `DSN with Amol`, and `Amol Pune`.
- [ ] Check whether common first names produce multiple relevant results without harming city parsing.


## Teacher honorific normalization — 2026-12-17
- [ ] Browser-test `DSN Amol`, `DSN Amol bhaiya`, `DSN Amol ji`, and `DSN Amol didi` where the matching teacher exists.
- [ ] Confirm honorific removal does not interfere with city, language or date terms.


## Course label collision layout — 2026-12-17
- [ ] Test dense clusters at multiple zoom levels and confirm labels remain close to their own pins.
- [ ] Verify labels do not cover nearby pins and connectors point to the correct marker.
- [ ] Check map edges and mobile viewport for label clipping.
- [ ] Investigate any marker without a visible course/date label in the supplied screenshot.


## Cluster zoom connector fix — 2026-12-17
- [ ] Clear search at country zoom and confirm no connector lines remain.
- [ ] Zoom into a city and confirm only individual visible markers receive collision labels/connectors.
- [ ] Check transition around zoom 8–10 and mobile map behaviour.


## Unified teacher query parsing — 2026-12-17
- [ ] Browser-test `alka didi in gujarat`, `with alka didi in gujarat`, `alka in gujarat`, and `with Alka Patel in Gujarat`; all should return the same Vadodara course.


## Gujarat spelling normalization — 2026-12-17
- [ ] Browser-test `with Alka didi in Gujarat`, `with Alka didi in Gujrat`, and `Alka in Gujrat`; verify identical Vadodara match counts.


## IP teacher search alias — 2026-12-17
- [ ] Browser-test `IP with Shreya`, `IP Shreya`, and `IP with Shreya in Mumbai`.
- [ ] Confirm IP matches IP Junior, IP Kids, IP Teens and IP2, without matching unrelated courses.


## Mobile readiness — 2026-12-17
- [ ] Test Android Chrome portrait/landscape: keyboard opens/closes, search, course dropdown, Near Me, zoom and popups.
- [ ] Test iPhone Safari portrait/landscape: safe-area spacing, no input auto-zoom, keyboard-aware panel, map gestures and zoom controls.
- [ ] Test narrow 320px viewport and short landscape viewport; check no clipping or overlapping controls.
- [ ] Confirm PWA install/standalone display and service-worker update behaviour on both platforms.


## Intuition Process search verification — 2026-12-17
- [ ] Browser-test generic searches: `IP`, `Intuition Process`, `Intuition`, and `Intution Process`.
- [ ] Browser-test vacation-only searches such as `IP Junior Vacation Program` and `IP Kids Vacation`.
- [ ] Browser-test all subtypes: `IP Junior`, `IP Kids`, `IP Teens`, and `IP2`; confirm vacation-program variants are included in each matching subtype.
- [ ] Browser-test combined filters: `IP in Pune`, `Intuition Process in Mumbai`, `IP with [teacher]`, and `IP Junior with [teacher] in [city]`.
- [ ] Confirm Intuition Process appears as its own Course Type selection and distinct marker colour, separately from Kids Programs.
- [ ] Confirm clearing search and changing filters do not retain stale subtype results; verify PWA cache refresh on Android/iOS.
- [ ] Decide separately whether the 13 currently unclassified source titles (650 records) should become selectable categories; do not add them without reviewing their intended map relevance.


## Teacher alias search regression tests — 2026-12-17
- [ ] Search `Bawa` and confirm Khurshed Batliwala courses appear.
- [ ] Search `Bawa Dinesh` and confirm only courses listing both Khurshed Batliwala and Dinesh Ghodke appear.
- [ ] Search `Khurshed Batliwala` and `Dinesh Ghodke` independently.
- [ ] Search `Kashi`, `Kashi Bhaiya`, `Dinesh Kashikar`, and `Swami Kaushik`; confirm they resolve to Swami Kaushik's courses.
- [ ] Combine aliases with city and course terms, e.g. `Bawa Dinesh in Pune` and `IP with Kashi Bhaiya`.

- [ ] Browser-test `Yogi Umesh` and `Umesh Pradhan`, including combinations with course and city filters.

## Ashram search visibility — 2026-12-18
- [x] Hide Ashram landmarks on the initial map; show them only in response to search intent.
- [x] City-only search shows registered Ashram landmark(s) in that city.
- [x] Course/teacher/filter + city search requires an actual matching program venue at that Ashram; city coincidence alone is insufficient.
- [x] Keep matching Ashram marker labels and click-through program links in the separate landmark layer.
- [ ] Build and validate the separate Ashram programs dataset so Ashram-only programs (for example DSN at Pune Ashram) can trigger the correct marker on course + city searches.
- [ ] Browser-test city-only, course + city, teacher-only, course-only, multi-city OR, and clear-search behaviour on staging.

## Separate Ashram program index — 2026-12-18
- [x] Identify official embedded `vvmvp_event_list` object and event/Ashram ID relationship.
- [x] Add independent scraper and empty `ashram_programs.json` without connecting it to the regular course pipeline.
- [x] Add a manual-only workflow scoped to the `optimization` branch.
- [ ] Run the three-Ashram pilot (Bangalore, Pune, Rishikesh) using the Nagpur shared-payload source and inspect per-Ashram success/failure status.
- [ ] Verify live Nagpur shared-feed count against the uploaded 588-event snapshot and earlier Bangalore 590-event snapshot; explain the two-record difference and confirm whether the embedded event array is complete or paginated.
- [ ] Check event dates, status, registration links, language names and Ashram IDs against official event detail pages.
- [ ] Confirm same course/date at different Ashrams remains as separate records.
- [ ] After pilot validation, run the all-supported-official-platform scope; keep unsupported external Ashram sources clearly marked.
- [ ] Keep this dataset separate from the regular Course Finder map until the user explicitly asks to integrate it.



## Ashram programme integration — remaining verification

- [x] Replace the stale five-record pilot feed with 426 approved public snapshot records.
- [x] Keep Ashram programme feed separate from regular Course Finder data and totals.
- [x] Connect records to curated Ashram pins, including verified source-name aliases.
- [x] Add programme details and registration links to Ashram marker popups.
- [x] Add the new JSON to the service-worker cache and bump cache version.
- [x] Keep root and website HTML copies identical; validate inline JavaScript syntax.
- [ ] Browser-test Ashram pin visibility, city/course/date searches, popup layout and registration links on the optimization preview.
- [ ] Validate generated registration URLs against live event pages before treating them as confirmed working links.


## Ashram integration verification
- [ ] Browser-test `AMP in Bodhgaya` and verify the Ashram programme pins appear at Bodh Gaya Ashram.
- [ ] Verify popup dates and registration links for multiple Ashram programmes.
- [ ] Verify Ashram markers no longer appear as separate landmark icons.
- [ ] Verify regular course search/counts still work and Ashram programmes are included in the combined programme count.
- [ ] Verify non-approved/private Ashram records remain excluded.


## All-Ashram programme feed — 2026-12-19
- [x] Make official portal scraper output directly compatible with the map's Ashram programme adapter.
- [x] Ensure the Ashram workflow refreshes both root and website JSON snapshots.
- [ ] Run the all-Ashram workflow and inspect per-Ashram success/failure status.
- [ ] Verify that every supported portal Ashram has its current public, approved upcoming programmes indexed.
- [ ] Investigate non-VVMVP curated Ashram sources individually; do not claim complete coverage for those without a working source integration.
- [ ] Confirm Bodh Gaya's missing programme cards now appear with official event URLs.
- [ ] Browser-test all-Ashram search and map pins on the optimization preview.


## Ashram Excel-master correction — 19 December 2026
- [x] Read the re-uploaded workbook and confirm 564 public rows.
- [x] Confirm 426 approved + 138 pushed_to_gws; Bodh Gaya has all 9 rows.
- [x] Generate a complete replacement JSON from the workbook.
- [x] Update frontend to include public pushed_to_gws records.
- [x] Replace root and website Ashram JSON with the generated 564-record workbook snapshot; verified both files are identical and contain 564 records.
- [ ] Validate event registration URL pattern against live official event pages; web access to the sample event pages was unavailable during the 19 Dec check.
- [ ] Browser-test Bodh Gaya search and confirm all 9 programme markers/cards appear on the optimization preview.


## Ashram Excel-master repository verification — 2026-12-19
- [x] Confirm root and website `ashram_programs.json` are byte-identical (same Git blob SHA), with 564 records: 426 approved and 138 pushed_to_gws.
- [x] Confirm all 9 Bodh Gaya records are present (4 approved + 5 pushed_to_gws).
- [x] Confirm all 564 records resolve to a curated Ashram coordinate through the frontend alias map; 21 Ashram locations are represented.
- [x] Confirm event IDs are unique across the 564-record snapshot.
- [x] Confirm root and website HTML copies are identical and the frontend includes public `pushed_to_gws` records.
- [x] Confirm root and website service workers are identical, cache version is v15, and `ashram_programs.json` is precached.
- [ ] Validate generated registration URLs against live official event pages; the two sample URLs could not be opened with available web access.
- [ ] Browser-test Bodh Gaya and other Ashram searches, map markers, popups and registration links on the optimization preview.


## Compact map date labels — 2026-12-19
- [x] Change permanent course marker dates from ISO `YYYY-MM-DD` to compact `D Mon` (for example, `26 Dec`).
- [x] Keep full dates in course popups and share details unchanged.
- [x] Bump both service-worker caches to v16 so installed PWAs fetch the updated map labels.
- [ ] Browser-test dense Ashram marker labels at multiple zoom levels on the optimization preview.


## Dense-city course label layout — 2026-12-19
- [x] Expand label placement search from a 90px/eight-direction search to a 240px/sixteen-direction orbit around each true pin.
- [x] Prioritise dense local clusters so their labels are arranged first; keep all course pins at their source coordinates.
- [x] Increase collision penalties and retain connector lines from displaced labels to their exact pins.
- [x] Keep root and website HTML copies synchronized.
- [x] Bump both PWA caches to v17 so installed PWAs fetch the improved layout.
- [ ] Browser-test dense Bengaluru and Bodh Gaya areas at multiple zoom levels; adjust spacing based on the actual preview.


## Dense-city readability correction — 2026-12-19
- [x] Keep individual course labels hidden at city-wide zoom levels below 15 while retaining all course pins and marker-cluster counts.
- [x] Reveal individual labels and connector layout at zoom 15 and closer.
- [x] Keep root/website HTML and service-worker copies synchronized; PWA cache v18.
- [ ] Browser-test city overview, cluster click/zoom, and close-up label spacing on Bengaluru and Bodh Gaya.


## Small cross-country search visibility — 2026-12-19
- [x] Keep individual labels visible for small result sets of 1–10 programmes from zoom 5+, even when results span multiple states (e.g. Sanyam).
- [x] Retain zoom-15 threshold for larger city result sets to avoid hundreds of overlapping labels.
- [x] Synchronize root/website frontend and service-worker files; cache v19.
- [ ] Browser-test Sanyam global search and dense Bengaluru city search on the optimization preview.


## Sanyam search correction — 2026-12-19
- [x] Parse `Sanyam`, `Sanyam 1` and `Sanyam Level 1` as course terms, not locations.
- [x] Match both regular-course and Ashram-programme records by course title; support optional Sanyam level and remaining location constraints.
- [x] Keep small-result labels visible up to 25 matches; retain zoom-15 rule for larger city-wide result sets.
- [x] Synchronize root/website frontend and service-worker copies; cache v20.
- [ ] Browser-test Sanyam (all levels), Sanyam 1, Sanyam 2, and Sanyam in Pune on optimization preview.


## Catalogue-wide course search audit — 2026-12-19
- [x] Build searchable terms dynamically from the same `classifyCourseTitle()` presentation taxonomy used by the map, across regular and Ashram records.
- [x] Resolve the longest course phrase before interpreting remaining words as city/location (prevents short aliases such as HP from swallowing HP Youth).
- [x] Apply the matched presentation label as an exact subtype filter; retain existing Sanyam level parsing and teacher/location/date filters.
- [x] Audit snapshot: 7,464 source records (6,900 regular + 564 Ashram); 6,814 classified for the map. Remaining 650 are the existing intentionally excluded/unknown titles (mainly Follow Up and Satsang); no data rows changed.
- [x] Synchronize root/website HTML and service-worker files; PWA cache v21.
- [ ] Browser-test representative terms from every mapped category, with and without a city/teacher modifier; verify excluded titles stay excluded by existing policy.


## Course-label visibility adjustment — 2026-12-19
- [x] Raised the exact-search individual-label threshold from 25 to 40 results, so searches such as Sanyam (21) and Blessings (29) both retain their individual labels at India-wide zoom.
- [x] Root/website HTML and service-worker copies synchronized; PWA cache v22.
- [ ] Verify Blessings labels in browser; watch for overlap with other 26–40 result searches.


## Blessing marker label — 2026-12-19
- [x] Changed the displayed course label from `Blessings Program` to `Blessing` while retaining the existing `Blessings Program` category/grouping and search aliases.
- [x] Root/website HTML and service-worker copies synchronized; PWA cache v23.


## Per-marker label visibility — 2026-12-19
- [x] Removed the global result-count threshold. At zoom 5+, every course marker that is individually visible (not represented by a cluster) displays its own course/date label, regardless of whether the search returns 21, 29, 130 or more results.
- [x] Markers still represented by a cluster retain the cluster count; their individual labels appear automatically once zooming separates them from the cluster.
- [x] Root/website HTML and service-worker copies synchronized; PWA cache v24.
- [ ] Browser-test Yoga (130 results), Blessing (29), Sanyam (21), and dense Bengaluru at multiple zoom levels.


## Map loading performance — 2026-12-19
- [x] Defer course popup HTML generation until a marker is opened; avoids eagerly constructing thousands of unused popup strings/DOM contents.
- [x] Keep large course/Ashram/boundary JSON files out of the service-worker install precache so app-shell installation is not held up by multi-megabyte data downloads.
- [x] Use stale-while-revalidate for large same-origin datasets: cached data is returned immediately on repeat visits while the network refreshes the cache for the next visit; first visits still fetch normally.
- [x] Root/website HTML and service-worker copies synchronized; PWA cache v25.
- [ ] Measure first-visit and repeat-visit load times on desktop/mobile; inspect network transfer size and CPU profile.
- [ ] Next high-impact work: reduce the 5.74 MB course JSON payload, replace expensive runtime Turf boundary processing with a precomputed India-membership field/index without changing plotted records, and build markers in responsive batches.


## Kailash Ashram Linktree integration — 19 December 2026
- [x] Add Linktree-specific parser for Kailash Ashram programme and registration links.
- [x] Exclude accommodation links from map programme records.
- [x] Preserve previous Dharamshala records if Linktree fetch or parsing fails.
- [x] Schedule the separate Ashram index refresh daily (08:00 IST).
- [x] First Linktree run extracted 20 upcoming programme records; verify persisted dataset after partial-failure commit rerun.
- [ ] Verify Kailash Ashram markers and popup registration links on the optimization preview.

## Mobile initial map framing — 2026-12-20
- [x] Use a wider initial map zoom on mobile-sized viewports so India fits west-to-east on portrait screens.
- [x] Preserve the existing desktop/tablet zoom level.
- [x] Make Reset Filters use the responsive default zoom as well.
- [x] Synchronize root/website HTML and service-worker copies; cache v26.
- [ ] Verify on a real mobile device and adjust only if the full India extent still does not fit comfortably.

## Mobile popup visibility — 2026-12-20
- [x] Enable automatic popup panning when a course card would open partly outside the map viewport.
- [x] Reserve mobile bottom space for floating Search/Course/Dates controls; keep desktop padding unchanged.
- [x] Synchronize HTML and service-worker copies; cache v27.
- [ ] Verify popup visibility at top, bottom and side edges on a real mobile device; tune the 390px bottom inset if needed.

## Compact mobile controls — 2026-12-20
- [x] Hide the Dates row on phone-sized layouts; retain date filter on larger screens.
- [x] Reduce Search and Course Type mobile controls to 44px and tighten spacing.
- [x] Adjust mobile popup auto-pan safe area to 250px.
- [x] Synchronize root/website HTML and service-worker copies; cache v28.
- [ ] Verify mobile spacing and popup visibility on the phone preview.

## Narrow centered mobile panel — 2026-12-20
- [x] Center mobile Search/Course panel and constrain width with comfortable side margins.
- [x] Preserve compact controls and mobile Dates-row removal.
- [x] Synchronize HTML/service-worker copies; cache v29.
- [ ] Check the actual phone preview and tune panel width if needed.

## Course filter simplification — 2026-12-20
- [x] Limit selector to the 14 requested course groups.
- [x] Use compact display names and group IP variants under Kids Courses.
- [x] Synchronize HTML copies and service-worker cache v31.
- [ ] Verify visible filter list and filtering behaviour in mobile preview.

## Revised course filter groups — 2026-12-20
- [x] Show exactly the 11 requested filter groups in the requested order.
- [x] Keep IP variants grouped under Intuition.
- [x] Preserve omitted course records and search behaviour; sync HTML copies and cache v32.
- [ ] Verify the 11 visible options and their filters in mobile preview.
- [x] Temporarily group Medha and Utkarsh under Intuition.
- [x] Reduce mobile course-filter control height and icon sizing while preserving desktop dimensions.
- [x] Prevent mobile keyboard from opening automatically when the course filter is opened; retain manual access to filter search.
- [x] Remove course-filter heading, Clear all and search controls; show only the category list in a redesigned compact panel.
- [x] Add dynamic course-and-city examples to the search placeholder, pausing during user input.
- [ ] Verify placeholder animation on mobile preview.

- [ ] Verify `AMP in Wakad` against the live optimisation preview and review whether the 15 km locality radius gives the desired nearby results.

- [ ] Build a representative search test matrix covering course aliases, teacher aliases, city spelling variants, course + city + teacher combinations, duration, language, dates, and no-result/nearby fallback cases; verify on the live optimisation preview.

- [ ] Verify `AMP in Pune next week` on the deployed preview after the latest commit; expected at least the AMP BusyBee programme on 25–27 Dec 2026, subject to the live dataset being current.

- [ ] Verify `AMP in Pune next week` on the preview; confirm it returns only AMP programmes overlapping the next Monday–Sunday window.

- [ ] Verify `AMP next week` and `AMP in Pune next week` against Ashram and regular programme records in the live preview; confirm Ashram programmes dated 26–29 Dec 2026 are included when location criteria match.

- [ ] Review the 8 km nearby-PIN radius on the preview for dense urban, suburban and rural PIN-code clusters; adjust only if real examples show it is too broad or too narrow.

- [ ] Review the unified search/course chooser capsule on mobile and desktop preview, including dropdown placement and narrow-screen fit.


## Partial multi-word teacher search — 21 December 2026
- [ ] Verify `ladoo`, `ladoo kum`, `ladoo kumawat`, `kumawat`, and `kum` against the live optimization preview.
- [ ] Verify teacher + course and teacher + city combinations still retain all requested filters.
- [ ] Confirm root and website copies remain identical and the preview serves service-worker cache v70.


## Lonavala autocomplete — 21 December 2026
- [ ] Verify typing `lona` shows Lonavala alongside Lonand and Lonar.
- [ ] Select Lonavala and confirm nearby results are real course records and map to their actual course locations.
- [ ] Confirm root/website HTML and service-worker copies are identical and preview serves cache v71.


## Focused-search labels at low zoom — 21 December 2026
- [ ] Verify a single Lonavala search result displays its course/date label at the current India-wide zoom.
- [ ] Verify a focused search with 2–20 results displays labels without obscuring the markers.
- [ ] Verify the unfiltered India overview still hides labels at low zoom and displays them at closer zoom.


## Ashram teacher indexing — 21 December 2026
- [ ] Verify `rishi vidhyadhar` now returns all four Triveni Ashram Pune programmes.
- [ ] Verify `rishi vidhyadhar` still returns other regular and Ashram programmes across India.
- [ ] Verify searches for other teachers in Ashram titles continue to work and are not overmatched.


## Multi-teacher Ashram title indexing — 21 December 2026
- [ ] Verify `Tafti` returns all four Ashram events 5092, 5293, 4799, and 5301.
- [ ] Verify `Hassan Tafti` returns the same Tafti events.
- [ ] Verify `Swami Kaushik` still returns the co-taught event 4799 and other matching programmes.
- [ ] Verify `Yogi Umesh` and `Rishi Vidhyadhar` searches remain correct.


## Ashram audit follow-ups — 21 December 2026
- [ ] Verify source dates for event 5442 (start 29 Jan 2027; currently stored end 3 Jan 2027) before correcting.
- [ ] Review 224 public Ashram records with blank teacher fields and no explicit "with" title pattern; infer only when a teacher can be matched unambiguously against known teacher names/aliases.
- [ ] Confirm 12 Rishikesh Swarg Dham events now appear in the optimization preview.
- [ ] Decide whether contact-less Kailash Ashram listings should show the existing Linktree/details action only.


## Conservative teacher extraction — 21 December 2026
- [ ] Verify searches for Supriya Khule, Manoj Rao, Sunil Gambhir, and Prashant Rajore return the matching Ashram events.
- [ ] Continue reviewing the remaining Ashram titles with blank teacher fields; only add inference where a full canonical teacher match is unambiguous.


## Ashram shared-feed integration — 26 December 2026
- [ ] Run the Ashram-only index workflow on optimization and inspect per-Ashram status/counts from the one-feed VVMVP refresh.
- [ ] Compare the updated upcoming records with the live Ashram pages, especially Bangalore's full feed and Vasad's VVMVP source.
- [ ] Confirm canonical Ashram names, dates, public visibility, status handling and registration destinations for all retained records.
- [ ] Review Dharamshala Linktree, Siliguri Manonmani and Itanagar adapter results; keep Bengal and Amravati excluded.
- [ ] Only after the source audit, plan the separate Ashram dataset merge into the final map pipeline. Do not merge during this validation stage.

### VVMVP source audit items — 26 December 2026
- [ ] Verify the generated registration destination for the six Kollam events with blank source link tokens: 5345, 4862, 5437, 5107, 4890, and 5020.
- [ ] Recheck event 5442 at Diphu after the source owner corrects its inverted date range; until then it is skipped from valid map output.
- [ ] Inspect Kollam ID 16/27 disambiguation in the live index status and confirm six ID 16 records are retained.

### Restore complete live VVMVP ingestion — 26 December 2026
- [ ] Verify the latest scraper run selects the 533-event embedded payload, rather than the 5-event page subset.
- [ ] If it still sees 5, inspect the user-captured page's loaded data request and reproduce that exact request in the one-fetch scraper.
- [ ] Confirm the 587-record snapshot remains intact after any failed/incomplete fetch.
- [ ] Only after a complete run, audit each VVMVP partition and the source-specific adapter statuses before final-pipeline merge.

### Request method follow-up — 26 December 2026
- [ ] Obtain the exact Python request code that produced the user's 533-record JSON and port its URL/method/headers/query into the scraper.
- [ ] Confirm a GitHub Actions run reports all 533 source events and broad Ashram coverage before updating any partitions.

## Unified pipeline follow-ups — 26 December 2026 (latest)
- [x] Retrieve the full VVMVP payload from India (533 source events) and push 553-record Ashram snapshot from Mac.
- [x] Keep Vasad on VVMVP, Dharamshala on Linktree, Siliguri on Manonmani; Bengal and Amravati excluded.
- [x] Build one combined map payload from separate regular and Ashram sources; verify CI output and deployed frontend on optimization. Live Bangalore 184, Rishikesh umbrella 35, Vasad 39 verified.
- [ ] Observe first unattended Mac refresh after the 72-hour interval and successful push-trigger bundle rebuild.
- [ ] Fix Siliguri and Itanagar adapters, validate preserved programmes and missing registration URLs; check six Kollam numeric fallback destinations. Malformed event 5442 belongs to Moodadi.
- [ ] Before go-live, reconcile existing Sri Sri University exclusion with desired public scope, and resolve daily regular refresh scheduling (GitHub schedules only on default branch main). Production remains untouched.
- [ ] Run broader mobile/desktop search regression checks and test warm-cache refresh/offline behavior before go-live.

### Adapter validation follow-up — 26 December 2026 (latest)
- [x] Fix Siliguri Manonmani adapter (2 live confirmed courses with registration URLs).
- [x] Fix Itanagar structured parser and actual venue matching (0 new on-campus courses; 1 ongoing retained until 27 Dec).
- [x] Verify all six Kollam numeric event/registration destinations; all correct, public and approved.
- [x] Run targeted adapter refresh, validate combined data and GitHub workflow #23.
- [ ] Confirm first unattended Mac refresh after 72 hours, including expiration of Itanagar ongoing AMP.
- [ ] Decide whether separately scheduled 5/7/10-day Winter Wellness Retreat batches at Siliguri belong in the course map; do not treat the full availability window as one course.
- [ ] Resolve regular-course daily scheduling on optimization/default branch and confirm desired SSU display scope before go-live.
- [ ] Complete broader search/mobile and warm-cache regression checks.

### Daily scheduling readiness — 26 December 2026
- [x] Audit expiry, inverted dates and registration identities; implement combined-feed date filtering, exact dedup and regular count guard. Test real and synthetic records and browser-side date logic.
- [x] Verify optimization push-trigger combined publication (#24 success; 6,706 valid records).
- [ ] In signed-in Cloudflare dashboard verify coursefinder2 Git repository, production branch and output directory; independently confirm original production project/repo untouched. Then change new repo default from main to optimization (if safe); verify via GitHub metadata. Do not modify main.
- [ ] Run full regular workflow via workflow_dispatch on optimization, confirm source guard, build, push and deployed combined JSON; observe first scheduled 08:00 IST run after switch. Cron may be delayed.
- [ ] Observe first unattended Mac 72h refresh and combined data push; retain source-specific failure handling. Confirm stale cached/map load and midnight reload behavior in actual browser.

### Special Ashram programme search — 26 December 2026
- [x] Trace Experiential Wisdom to raw and combined feed, diagnose frontend and fix generalized source-type/search visibility. Audit 45 unclassified Ashram title rows; verify real source data and add three regression tests.
- [ ] Include special programme, teacher/date searches and focused filters in next broader mobile/warm-cache deployment regression. Retain existing pending scheduling and Mac unattended verification tasks.


### Comprehensive search QA — 26 December 2026 (optimization)
- [x] Inventory audit of every indexed teacher, city, populated campus, classified category and indexed special/alias term; fix verified search defects and exact cross-feed duplicates. Added 12 passing automated tests and separate optimization search CI.
- [ ] Review the five Pune source-label/coordinate discrepancies separately if the user wants to change the existing 25 km city policy; do not silently expand Pune.
- [ ] On-device real microphone recognition, mobile viewport and warm-cache verification; cloud tests cover normalization strings and search logic, not speech engines. Existing Mac unattended checks and pending source-specific integrations remain unchanged.

- [x] Exact full title regression for 461 distinctive Ashram programme titles; 13 automated tests pass. Initial GitHub Actions regression job successful.


### Geographical follow-up (26 Dec 2026)
- [ ] Independently verify remaining 339 >50 km PIN-reference discrepancies and 35 possible state mismatches (9 overlap); prioritize wrong-state and missing/invalid coordinates.
- [ ] Investigate 179 no-reference and 6 invalid regular coordinates, and address/PIN conflicts. Do not guess or snap to unreliable PIN centroids; resolve the Sonarpur source venue conflict with organizer.
- [ ] Improve postal reference accuracy and replace outdated state polygons (Telangana split); 15–50 km cases require locality corroboration before correction.


### UI follow-up
- [ ] Review physical Android/iOS keyboard, location permission and installed-PWA behaviour for the refined control dock; desktop browser and automated layout contract are separate from real-device testing.


### Voice sunrise follow-up
- [x] Implement approved half-sun and isolated interim transcript; run local regression suite (20 passed).
- [ ] Confirm real speech with microphone permission on physical Android/iOS and desktop, including PWA and recognition interruption. Automated recognition simulation does not exercise speech-engine accuracy.

- [x] Browser verification at desktop, two narrow phones and landscape via Chromium simulated speech; 23 Node tests and four viewport checks passed (run 51984274874). Live preview idle state verified.


### 26 Dec 2026 — Orange clusters, programme detail card and Kailash source consistency
Restored the original #ffd54f → #ff9f43 orange gradient on all cluster sizes; regular popup uses a clear date/time panel, aligned details, highlighted contribution and preserved rounded registration/contact/share actions. Empty-result recommendations now stay local or nearby; no country-wide or clear-all buttons, and no suggestion heading when there is no suitable alternative. Kailash remains Linktree-only: audited 23 regular entries at the verified VVKI venue, including 17 exact cross-feed event IDs and six not on Linktree. All 19 approved Linktree programmes retained; regular entries at that campus removed from presentation only, including the six unlisted batches. Exact ID match preserves full teacher names from the corresponding regular event. Genuine nearby town programmes are not suppressed. Snapshot public count 5,660 (previously 5,683); Bawa March programme appears once at the campus. Local 22 regression tests pass; browser CI extends existing viewport checks. No changes to fetch, Mac refresh, combined JSON, or original production.

Live verification: coursefinder2.pages.dev displayed 5,660 programmes and Bawa search returned 8, with exactly one Dharamshala campus item (11–14 March, event 1070078). Randeep Wala opened the exact Rajkot K87865 card; all three buttons visible and content fit without scrolling on desktop. Unknown query showed no nationwide alternatives. Fixed a missing empty-results hint element caught during deployment and increased responsive regular popup height with a sticky action row. App shell cache v88; no data pipeline changes.


### Kailash Ashram supplemental batches — 26 Dec 2026
User approved including regular-feed programmes at the exact verified VVKI campus venue that are not yet listed on Linktree. Exact matching event IDs still prefer the Linktree record; regular teacher names enrich matches. Verified unmatched regular event IDs/HTTPS registration URLs are grouped at the registry campus coordinates and retain their own registration links. Accommodation links not independently verified point to the official Linktree rather than inventing direct links. Future Linktree matching automatically suppresses the supplemental copy. Snapshot: 19 Linktree + 6 additional May 2027 courses = 25 Kailash programmes; total 5,666; Bawa still 8 nationwide and one campus event. Tests cover replacement by a later Linktree entry, same-event deduplication, correct direct registration, no mutation and nearby local courses. 22 local Node tests passed. No fetch or data pipeline changes, original production untouched.
