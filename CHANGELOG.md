# 17 December 2026 — Ashram map landmarks

- Added permanent circular Ashram landmarks using the supplied Vishalakshi Mantap photograph, cropped as a compact shared image asset.
- Ashram landmarks render in their own Leaflet pane/layer, separate from course-marker clustering and course search/filter updates. Clicking a landmark opens that Ashram's configured programs URL in a new tab; hovering shows its name.
- Kept existing orange course markers and their popup/search behaviour unchanged.
- Updated existing Ashram registry names/URLs where the user supplied replacements. Amravati and Farrukhabad are not yet in the registry because verified map coordinates are still needed.
- Added the Ashram registry and landmark image to the PWA core cache and bumped the cache version to v4.
- Root and website HTML copies are byte-identical. Static source checks passed; visual browser/staging verification remains pending. No data refresh, deployment or production change was made.

# 17 December 2026 — India focus map

- Removed the map's India-only `maxBounds`, which prevented users from seeing neighbouring countries and made the outside-India blur effect ineffective beyond the initial view.
- Kept India as the initial map centre and lowered minimum zoom to 3 so users can pan out; the existing national-boundary mask continues to blur map content outside India.
- Kept the national outline sourced from `india-boundary-simplified.geojson` and dissolved state/UT features through Turf to avoid internal seams. The boundary data contains 36 features and spans 68.186–97.415°E / 6.754–37.078°N, including the northern Ladakh extent.
- Synchronized `index.html` and `website/index.html`; both were identical before the edit and received the same implementation.
- Static validation only; interactive browser testing of pan, zoom, blur alignment and Ladakh outline remains pending. No data workflow or production repository was touched.

# 17 December 2026

- Replaced the single-choice course selector with a checkbox-based multi-select dropdown in both `index.html` and `website/index.html`.
- Multiple course titles can be selected together; the map displays courses matching any selected title while retaining the City search.
- Added selected-course count, a course-only Clear action, outside-click dismissal and reset behaviour.
- Validation: both HTML copies are byte-identical; old single-select element is absent; multi-select state, union matching, checkbox population and reset wiring are present. Browser/staging interaction testing remains pending.
- Work confined to `optimization`; production and data-refresh workflow untouched.

# 15 December 2026

- Changed Ashram handling: Ashram-hosted courses are now excluded at fetch time from normalized and raw fetched course outputs, filtered again during map preparation and manual-location merge, and excluded from public JSON generation using one shared `ashram_filter.py` detector.
- Updated both frontend copies to apply the same venue check defensively and populate the course dropdown dynamically from the filtered dataset, so Ashram-only titles no longer appear as stale hardcoded options.
- Updated the active data policy: no Ashram-hosted course records in the Course Finder's active datasets for now; retain any original source separately only for possible future restoration. Existing checked-in public JSON still needs a fresh data build to apply the filter to the live course list.
- Validation to complete after a controlled data refresh: compare source download totals against downloaded row totals, report excluded Ashram count, verify zero Ashram venue records in prepared/final/public datasets, and check dropdown titles on staging.

## 15 December 2026

- Added a City search field and a matching Select Course dropdown beside it on the map. Selecting Sahaj Samadhi filters markers by course title; the city search and course filter work together. Updated both root and website HTML copies. Validation: confirmed the two HTML files are identical and the controls are wired to the existing incremental marker renderer.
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

## 2026-12-17 — Course selector usability
- Changed the multi-select course menu to open upwards from the bottom map controls so it remains visible on screen.
- Added an in-menu course search to quickly find any course title.
- Kept checkbox-based selection for arbitrary course combinations and the Clear all action.
- Kept the root and website frontend copies synchronized.


## 2026-12-17 — Latest UI, palette and data refresh
- Replaced hash-derived category hues with a fixed distinct colour palette for the 14 course filter categories; filter swatches and course markers use the same category colour.
- Removed the Course colours legend panel, its CSS and its generation function. This is temporary; do not re-add unless requested.
- Restyled the City search and Select Courses controls with larger rounded corners, a soft white-blue gradient, gentle shadows and a clearer dropdown chevron.
- Kept permanent course labels, marker clusters, search and multi-select filter behaviour.
- Kept the India outline thin orange; outside-India blur remains removed.
- Updated and verified root `index.html` and `website/index.html` are identical.
- Updated the refresh workflow to run daily at 08:00 IST, serialize refreshes and rebase before pushing.
- GitHub Actions run #8 succeeded. Fetch/preparation/public-build logs reported 6,900 records; public JSON commit: `146fba9714924738daf05af9ac5580defb73145b`.
- Frontend selectable counter reports 6,250, because it counts only records with a recognised presentation; investigate the 650-record difference.
- Build reported zero Ashram records excluded. Audit this carefully against the requirement that Ashram-hosted courses remain excluded from active map data.
- Production repository and production website were not modified.


## 17 December 2026 — Smart course search improvements
- Extended natural-language course search to extract duration independently, so queries such as `7 day AMP` and `AMP 7 days in Pune` filter by both course category and duration.
- Added Pune metropolitan-area matching by course coordinates (25 km from central Pune), covering suburb-labelled records such as Kothrud that do not contain `Pune` in their city/address text.
- Kept existing category aliases, title classification, source coordinates and course records unchanged. Root and website frontend copies remain synchronized.
- Static code checks only; staging/browser verification remains required.

- Refined Pune matching to avoid treating a district-only reference (for example `Indapur, Dist Pune`) as a Pune-city match; suburb matching still uses the 25 km coordinate radius.

- Pune city matching now prioritizes coordinates when available, preventing out-of-city records (such as Lonavala labelled under Pune) from matching Pune-city searches.

- Added `advance course`, `advanced course`, `advance meditation`, and `advanced meditation` as natural-language aliases for the existing Advance Meditation Program category; AMP behavior and source data remain unchanged.

- Smart course search now parses `with`, `by`, and `teacher` clauses as instructor filters, separately from course and location filters. Combined course + teacher + location + duration filters are supported.

- Smart search now handles incomplete teacher connectors such as `DSN with` or `DSN by` without misreading them as location filters; course results remain visible while the teacher name is being typed.

- Improved phone layout: bottom search/filter panel now uses the available screen width, search input can shrink correctly inside its flex row, and the Course Type label stays on one line.

- Fixed smart-search regular expressions so incomplete `with`/`by` connectors and teacher names are actually parsed; included teacher and duration filters in the marker-render cache key.

- Expanded smart search with teacher-only queries, language filters, date phrases (today, tomorrow, this weekend, next week/month, month names and explicit day/month), and conservative one-character typo tolerance for general searches. No autocomplete or proximity search added.


## 17 December 2026 — Smart-search parsing fixes
- Expanded AMP title classification to recognize `Advance Meditation Program`, `Advanced Meditation Program` and `Advance Course` title variants, in addition to AMP abbreviations. This lets the existing natural-language aliases resolve to actual map records.
- Fixed teacher-clause extraction to remove only the matched `with`/`by`/`teacher` phrase while preserving trailing location, language and date terms. Combined searches such as `AMP with Amol Wagle in Pune` can now retain both teacher and location filters.
- Kept root `index.html` and `website/index.html` synchronized. Static source validation only; browser/staging checks remain pending. No data-refresh workflow or production repository was touched.


## 17 December 2026 — Direct teacher-name search
- Added a teacher-name index from the loaded course data and taught smart search to recognize a known instructor typed directly after a course alias, without requiring `with` or `by` (for example, `DSN Anand Rajendran`).
- Teacher extraction removes only the matched instructor phrase, preserving any remaining location, language or date filters. Root and website HTML copies synchronized. Static validation only; staging/browser regression tests remain pending.


## 17 December 2026 — Partial direct teacher-name matching
- Extended direct teacher search to recognise a distinctive first-name or other name token found in the loaded teacher-name index, while preferring an exact full-name match when present. Queries such as `DSN Amol` can therefore filter course teacher fields without requiring `with` or `by`.
- The unmatched query terms remain available for location/language/date parsing. Root and website HTML copies are synchronized. Static source validation only; staging verification remains pending.


## 17 December 2026 — Teacher honorific normalization
- Search input now ignores common Art of Living forms of address `ji`, `didi`, and `bhaiya` before parsing teacher names and other filters. For example, `Amol bhaiya`, `Amol ji`, and `Amol` resolve to the same teacher-name query. This affects query normalization only; source teacher names are not changed.
- Root and website HTML copies synchronized. Static source validation only; staging/browser tests remain pending.


## 17 December 2026 — Course label collision layout
- Replaced group-centred grid placement with per-label candidate positioning around each label's own marker. Labels prefer the natural position and move only as far as needed to avoid other labels, avoid covering nearby pins, and remain within the map viewport. Connector lines point from shifted labels to their own pins; marker coordinates remain unchanged.
- Root and website HTML copies synchronized. Browser/staging verification remains pending.

- Optimized collision checks with a screen-space spatial grid so each candidate position checks only nearby labels and pins rather than scanning the full marker set. This avoids multiplying the existing layout cost on large maps.


## 17 December 2026 — Cluster zoom connector fix
- Individual course-label collision layout now runs only at zoom 9 and above. At country/region zoom, the connector layer is cleared so clustered courses do not produce long cross-map lines. At closer zoom, only markers currently visible as individual markers are included; clustered child markers are excluded.
- Root and website HTML copies synchronized. Browser/staging verification remains pending.


## 17 December 2026 — Unified teacher query parsing
- Removed the separate `with/by` teacher-capture path. Connector words are now stripped, then the same indexed full-name/partial-name matching is applied for every query. This makes `Alka didi in Gujarat` and `with Alka didi in Gujarat` use the same teacher and location filters.
- Dataset inspection confirms one matching Gujarat course for teacher `Alka Patel` (Sahaj Samadhi Dhyana Yoga, Vadodara, 18 Dec 2026). Root and website HTML copies synchronized. Browser verification remains pending.


## 17 December 2026 — Gujarat spelling normalization
- Corrected location search to normalize common variants `gujrat` and `gujarath` to the canonical `gujarat` before matching course city/address fields. Thus `... in Gujarat` and `... in Gujrat` use the same location filter.
- Root and website HTML copies synchronized. Browser verification remains pending.


## 17 December 2026 — IP teacher search alias
- Added the standalone `IP` search alias for the existing `Kids Programs` category. Queries such as `IP with Shreya`, `IP Shreya`, and `IP with Shreya in Mumbai` can now combine the IP course filter with teacher and location matching. This uses the existing Kids Programs classification for IP Junior, IP Kids, IP Teens and IP2; no source course data changed.


## 17 December 2026 — Mobile usability pass
- Added safe-area-aware bottom controls and dynamic viewport sizing for modern mobile browsers, plus keyboard-aware repositioning of the floating search/filter panel.
- Increased mobile touch targets for zoom, clear-search, course filters, filter options and popup close controls; set the search inputs to 16px to avoid iOS automatic focus zoom.
- Added visible top-right Leaflet zoom controls sized for touch, and invalidate map sizing on viewport/orientation changes. Added compact small-screen and landscape layouts. Root and website HTML copies synchronized; physical-device browser testing remains pending.


## 17 December 2026 — Intuition Process search and course-title audit
- Promoted Intuition Process to its own first-class category, separate from Kids Programs, with a distinct marker/filter colour.
- All seven live source title variants are classified: IP Junior, IP Junior Vacation Program, IP Kids, IP Kids Vacation Program, IP Teens, IP Teens Vacation Program and IP2. These account for 2,370 records in the current 6,900-record dataset.
- Smart-search aliases now include IP, IP2, IP 2, Intuition Process, Intuition, Intuition Program, common misspelling Intution Process, and explicit IP Junior/Kids/Teens variants. Generic IP returns the full Intuition Process family; subtype phrases narrow to the selected age group.
- Teacher, city, language and date clauses continue to be parsed after the Intuition Process alias. Added subtype to marker-render cache identity to avoid stale results.
- Audited all 81 distinct source titles. The remaining 13 titles/650 records are still intentionally unclassified by the existing presentation rules (Follow Up, Satsang, agriculture, Knowledge Session, Meditation, Puja, YPDS, retreats, Beyond Breath, Others and unknown titles); this change does not silently add them to the map.
- Root and website HTML copies synchronized; PWA cache bumped to v4. Static source/data audit complete; live browser/staging verification remains required. Production untouched.

- Added explicit vacation-only matching for searches such as `IP Junior Vacation Program` and `IP Kids Vacation`, so the remaining word is not misread as a city. Generic `IP` still returns all seven variants.


## 17 December 2026 — AOL teacher community-name aliases
- Added teacher query aliases: Bawa → Khurshed Batliwala; Bawa Dinesh → Khurshed Batliwala AND Dinesh Ghodke; Kashi / Kashi Bhaiya / Dinesh Kashikar → Swami Kaushik.
- The Bawa Dinesh pair requires both canonical teacher names to be present in the course's teacher field, preventing a broad false match. Alias matching runs before generic honorific stripping so Kashi Bhaiya remains searchable.
- Verified against current source data: Khurshed Batliwala and Dinesh Ghodke appear together in the same four course records; Swami Kaushik appears in two records. These are query aliases only; source records remain unchanged.
- Root and website HTML copies synchronized. Static code/data checks passed; browser regression testing remains outstanding. Production untouched.


## 17 December 2026 — Yogi Umesh teacher alias
- Added `Yogi Umesh` as a search alias for the canonical teacher record `Umesh Pradhan`. Also accept the canonical name directly. This is query-only mapping; source course records are unchanged. Browser verification pending.

## 17 December 2026 — Farrukhabad and Amravati Ashram landmarks
- Added Farrukhabad Gurukul Ashram and Amravati Ashram to `ashrams.json` using the exact place coordinates supplied through Google Maps.
- Configured each landmark to open its own official campus page: Farrukhabad campus `0123`; Amaravati Ashram campus `0128`.
- Registry now contains 26 Ashram landmarks. No course data, course markers, search/filter logic, data-refresh workflow, production repository or deployment was changed.
- Verified the two official campus destinations from the Art of Living campus directory. Browser/staging marker-click verification remains pending.

## 17 December 2026 — Fix Ashram landmark assets in Pages output
- Root cause: Cloudflare Pages serves the `website/` output directory, but the new `ashrams.json` and `ashram-landmark.jpg` had only been added at the repository root. The deployed site therefore could not fetch the registry or marker image.
- Copied both assets into `website/`, preserving the root copies as well.
- No course data, map search, course markers, production repository or production deployment was changed.

## 17 December 2026 — Ashram landmark image rendering fix
- Replaced the relative image URL inside Leaflet div icons with an embedded JPEG data URI. This removes path and stale-asset-cache dependency for the shared Vishalakshi Mantap marker image.
- Synchronized root and `website/index.html`; both contain the same embedded image.
- Bumped the PWA cache to v5 and synchronized service-worker copies so clients discard the previous cache.
- Confirmed the embedded source image is a valid JPEG thumbnail. Await staging browser verification of the rendered circular photo markers.

## 18 December 2026 — Ashram marker image URL correction
- Replaced the embedded JPEG data URI in the Leaflet marker HTML with the deployed root-relative asset URL `/ashram-landmark.jpg`.
- Confirmed the image file exists in the Cloudflare Pages `website/` output directory.
- Bumped the service-worker cache to v6 and synchronized both service-worker copies.
- Root and website HTML copies remain identical. Await staging visual confirmation.

## 18 December 2026 — Multi-city OR search
- Smart course search now parses alternative city names joined by `or`, e.g. `DSN in Pune or Nagpur`.
- A course is included when it matches the selected category/teacher/date/language criteria and is located in any one of the listed cities.
- Existing single-city location matching (including Pune's coordinate-based metro radius) is preserved.
- Updated both root and `website/index.html`; bumped synchronized service-worker cache to v7.

## 18 December 2026 — Nearby course fallback for empty city searches
- When a requested city has no matching courses, smart search now checks approximate city-centre coordinates and offers up to the 10 closest matching courses within 50 km.
- Exact matches always take priority. For OR searches, each requested city is evaluated independently; a city with exact results uses those, while a city without exact results can contribute nearby alternatives.
- Course category, teacher, language, date and selected course-type filters remain applied before nearby results are selected.
- Added approximate coordinates for common Indian cities. Search stats explicitly identify nearby fallback results.
- Updated both frontend copies and bumped the synchronized PWA cache to v8.

## 18 December 2026 — Conditional Ashram landmark visibility
- Ashram landmarks are now hidden by default and appear only when the search field explicitly contains the word `ashram`.
- Any ordinary course search (e.g. `Bawa Dinesh`, `DSN in Pune or Nagpur`) removes the Ashram layer from the map so only matching course markers remain.
- The Ashram layer remains separate from course clustering and retains its existing click-through behaviour.
- Updated both frontend copies and bumped synchronized service-worker cache to v9.

## 18 December 2026 — Corrected course-linked Ashram landmarks
- Corrected the visibility rule: Ashram landmarks are not controlled by an explicit `ashram` search term.
- The map now shows only the Ashram landmark(s) whose exact venue name appears in the currently matching course's title, centre name, address, short address, street fields or city field.
- A course elsewhere in the same city will not trigger an Ashram marker based on proximity alone.
- Matching Ashram markers include a permanent name label. All unrelated Ashram markers remain hidden.
- Landmark data loads independently; once loaded, the current course result set is recalculated so asynchronous load order does not suppress relevant markers.
- Root and website HTML copies synchronized; PWA cache bumped to v10.

## 18 December 2026 — Ashram landmarks included for city-scoped course searches
- Refined Ashram visibility for searches with an explicit city. When a user searches a course/teacher plus a city (e.g. `DSN in Pune`), show the Ashram landmark(s) located in that city as well as regular matching course pins.
- This allows users to discover Ashram-run courses such as DSN that are listed on the Ashram's own programs page and intentionally excluded from the regular course dataset.
- For searches without a city constraint, Ashram markers remain limited to Ashrams explicitly identified as the venue of a matching course.
- Multi-city OR queries include Ashram landmarks in each requested city. Added common city-name aliases (e.g. Bangalore/Bengaluru).
- Cache bumped to v11.

## 18 December 2026 — Search-aware Ashram labels and markers
- Changed Ashram landmark visibility from always-on/city-plus-course to search-intent rules: a city-only search shows registered Ashram landmark(s) in that city; a course/teacher/filter search shows an Ashram only when a matching result explicitly identifies that Ashram as the venue.
- Course + city searches no longer show an Ashram marker merely because the Ashram is in the searched city. No proximity-based inference is used.
- Kept the existing Ashram marker design, permanent tooltip labels, click-through program URLs, regular course pins, and course label rendering unchanged.
- Synchronized root and website HTML copies and bumped both service-worker caches to v12.
- Important data limitation: individual Ashram programs are not yet indexed in the active map. Since Ashram-hosted records are excluded from the regular course dataset, course + city searches will show an Ashram marker only when a matching Ashram venue record is present; the separate Ashram programs feed is still required to surface Ashram-only DSN/AMP batches reliably.
- Static source checks and root/website parity verification performed. No data refresh, deployment, or production change made.

## 18 December 2026 — Separate Ashram programs index

- Identified the official page's embedded `vvmvp_event_list` data object, including the Ashram registry and event records.
- Added `scrape_ashram_programs.py`, separate `ashram_programs.json`, and a dedicated manual GitHub Actions workflow for the pilot or all supported official-platform Ashrams.
- Record identity includes both Ashram ID and event ID; cross-Ashram duplicates are intentionally preserved.
- Fetch failures retain last-known-good records per Ashram and are recorded in the dataset status map.
- No live scrape has run yet; event counts and completeness/pagination still require workflow verification. No regular course data, production repository, or deployment was changed.



## 18 December 2026 — Switch Ashram master-data source to Nagpur page
- Changed the separate Ashram scraper's shared-payload source from the Bangalore page to the Nagpur page. The uploaded Nagpur HTML snapshot contains 588 event records across 22 Ashram IDs, confirming that the page embeds a cross-Ashram dataset and the visible page filter is applied afterward.
- Retained the minimum 100-event fail-closed check and added a minimum five-distinct-Ashram-ID check, so a page-local or truncated response cannot replace the last-known-good dataset.
- The scraper still splits the shared records by official Ashram ID and curated registry slug, writing only to `ashram_programs.json`.
- No workflow was dispatched; live response consistency and the Bangalore/Nagpur snapshot difference (590 vs 588) still need validation. No production, regular Course Finder data, or deployment was touched.


## 18 December 2026 — Ashram programme map integration

- Replaced the five-record Ashram pilot feed with the approved-only snapshot of 426 public programme records.
- Kept Ashram programme data separate from regular Course Finder records, markers, filters and totals.
- Connected programme records to the 26 curated Ashram pins, including explicit source-name aliases for Pune/Triveni, Nagpur/Vidarbha, Bodhgaya/Bodh Gaya, Farrukhabad and Sri Sri University/SSU Gurukul.
- Ashram marker popups now list programme names, types, dates and registration links, with the Ashram page as a fallback.
- Added the programme JSON to the service-worker cache and bumped the cache version to v13.
- Teacher names and comments remain blank where the source snapshot provides no values. Registration links are generated from Event IDs and still require live-page validation.


## 2026-12-18 — Ashram programmes integrated into normal course search and map
- Removed the separate Ashram landmark marker layer and its dedicated popup flow.
- Approved, public Ashram snapshot records are converted into normal searchable course records and plotted at their Ashram coordinates.
- Ashram records retain their own source data and are loaded separately from `ashram_programs.json`; they are combined with regular records only for the map/search pipeline.
- Normal course search, category filtering, marker clustering, labels, and popup actions now apply to Ashram programmes too.
- Ashram programme popups identify the programme as an Ashram programme and show the Ashram address, dates, contact when available, and registration link.
- Added a generic Ashram Programmes category fallback for approved records that do not match an existing course family.
- Service-worker cache bumped to v14.
- Production repository and live site were not modified.


## 2026-12-19 — All-Ashram feed compatibility
- Updated the official VVMVP shared-event scraper to emit map-compatible course title, type, date, approval/visibility and registration-link fields, while preserving original source audit fields.
- Updated the all-Ashram workflow to publish the refreshed Ashram JSON to both repository root and the Cloudflare Pages `website/` output folder.
- The workflow refreshes all curated Ashrams hosted on the VVMVP programme portal; other source types remain explicitly outstanding.
- Workflow execution and browser verification are pending.


## 19 December 2026 — Ashram Excel master correction
- Generated a complete 564-record Ashram programme JSON from the re-uploaded workbook, including all 138 public `pushed_to_gws` records previously filtered out.
- Confirmed the workbook contains nine Bodh Gaya records (four approved and five pushed_to_gws).
- Expanded the frontend's allowed public status filter to include `pushed_to_gws`.
- Bumped service-worker cache to v15.
- Replacement JSON still needs to be copied to both repository paths and browser-tested.


## 2026-12-19 — Verify Ashram Excel-master snapshot in optimization
- Confirmed the root and `website/` Ashram JSON files are identical and contain all 564 public workbook rows (426 approved + 138 pushed_to_gws).
- Confirmed Bodh Gaya has all nine records (four approved and five pushed_to_gws), all 564 records map to curated Ashram coordinates through the frontend aliases, and event IDs are unique.
- Confirmed root/website HTML and service-worker copies are identical, the frontend accepts public `pushed_to_gws` records, and cache v15 precaches the Ashram JSON.
- Live registration URL validation and browser testing on the optimization preview remain pending. No production repository or deployment was touched.


## 2026-12-19 — Compact permanent map date labels
- Changed course marker date labels from ISO `YYYY-MM-DD` to compact `D Mon` (for example, `26 Dec`) to reduce label width and collisions in dense areas.
- Full date values in course popups and share details remain unchanged. Bumped both synchronized service-worker caches to v16 so installed PWAs fetch the updated frontend.
- Root and `website/index.html` are identical. Browser verification on the optimization preview remains pending. Production untouched.


## 2026-12-19 — Improve dense-city course label arrangement
- Expanded permanent label placement to search up to 240px around each pin in 16 directions, prioritising locally dense clusters and penalising label collisions and pin coverage more strongly.
- Pins remain at their true coordinates; connector lines continue to identify each label's pin. No courses are intentionally hidden.
- Root and website HTML copies are synchronized and both service-worker caches are bumped to v17. Browser testing on the optimization preview remains pending. No calendar UI was added; production untouched.


## 2026-12-19 — City overview readability correction
- The 582-result Bengaluru view showed that hundreds of permanent text labels cannot fit legibly at city scale. Individual labels are now hidden below zoom 15; all underlying course pins remain in the marker cluster layer, so counts and zoom-to-expand behaviour remain available. Individual labels and their connector layout appear at zoom 15+.
- Root/website HTML copies are identical; both service-worker copies are identical and cache v18. Browser verification remains pending. Production untouched.


## 2026-12-19 — Keep small cross-country search results visible
- Verified the optimization course dataset contains four Sanyam records: Shoranur-I (Kerala), Sonarpur (West Bengal), Ludhiana (East), and Gopalpur/Palampur (Himachal Pradesh).
- Adjusted label visibility: searches returning 1–10 programmes show labels from zoom 5+, while larger result sets still require zoom 15+ to protect city readability.
- Root/website HTML and service workers are synchronized; PWA cache v19. Browser verification pending; production untouched.


## 2026-12-19 — Fix Sanyam search parsing
- Root cause: the smart search parser treated the unrecognised token `Sanyam` as a location, so the location matcher rejected the programmes. Ashram Sanyam records were in the combined data but did not pass the search.
- Added explicit Sanyam course-term parsing, including optional Level 1/2 matching, with support for additional location terms. Search matches both regular and Ashram programme titles.
- Raised small-result label visibility threshold to 25. Root/website HTML and service-worker files synchronized; cache v20. Browser verification pending; production untouched.


## 2026-12-19 — Catalogue-wide smart course search audit
- Replaced reliance on a small hand-maintained alias list alone with a search-term index built at load time from every course's existing `classifyCourseTitle()` presentation label. The map's grouping taxonomy is now also the source of searchable course names.
- Longest phrase wins across the existing aliases and dynamic catalogue labels, so a specific name such as `HP Youth` is not reduced to `HP`; remaining words continue through location/teacher/date parsing. Matched labels are filtered exactly.
- Snapshot audit: 6,900 regular + 564 Ashram source records; 6,814 classified for display. 650 remain unclassified under the current intentional exclusions/unknown-title policy (594 Follow Up, 25 Satsang Weekly, and other excluded/unknown types). Source data unchanged.
- Root and website HTML copies are identical; service-worker copies are identical at cache v21. Browser testing remains pending. Production untouched.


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
- Added a source-specific adapter for `https://linktr.ee/KailashAshram`; it extracts programme headings and their `Program Registration` links, parses date ranges (including year-crossing ranges), and indexes upcoming AMP, Happiness Program and Sanyam listings.
- Registration URLs are taken directly from Linktree; accommodation links are intentionally excluded. Records use the existing separate `ashram_programs.json` schema and map coordinates from `ashrams.json`.
- Refresh is fail-safe: if Linktree fetch/parsing fails or no dated registration links are found, the prior Kailash Ashram records are retained and the Ashram status records the failure.
- Added a daily GitHub Actions schedule, which exceeds the requested three-day refresh interval. The workflow still writes only the separate Ashram dataset on `optimization`; production is untouched.
- The first GitHub Actions run successfully extracted 20 upcoming Kailash Ashram programmes. The overall run failed because 18 other VVMVP Ashram sources returned empty/ambiguous payloads; this prevented the workflow commit step from running. A follow-up fix now permits successful source updates to commit when other sources fail. Browser/map verification remains pending.

## 20 December 2026 — Fit India in the initial mobile map view
- The portrait mobile screenshot showed the initial zoom-5 map framing cropped the west/east edges of India. Added a responsive default zoom: zoom 4 at viewport widths up to 700px, zoom 5 otherwise; the map centre remains focused on India.
- Reset Filters now uses the same responsive zoom so it does not restore the cropped mobile framing.
- Synchronized root and website HTML copies and bumped both service-worker copies from v25 to v26. Browser verification on a real phone remains pending. Production repository and deployment untouched.

## 20 December 2026 — Keep course popups visible on mobile
- Enabled Leaflet popup auto-pan and keep-in-view to prevent course cards opening partly outside the map viewport.
- Added a mobile bottom safe area for the floating Search/Course/Dates controls (390px); desktop retains normal padding. Popup max height remains 360px.
- Synchronized root/website HTML and service-worker copies; cache v27. Real-device validation pending. Production untouched.

## 20 December 2026 — Compact phone search controls
- Removed the Dates trigger row from the phone layout while retaining it on larger screens.
- Reduced mobile Search and Course Type rows from 56px to 44px and tightened the panel gap to 6px.
- Reduced the mobile popup bottom auto-pan safe area to 250px to match the shorter controls. Root/website copies synchronized; service-worker cache v28. Real-device check pending; production untouched.

## 20 December 2026 — Narrower centered mobile controls
- Centered the compact phone search panel and constrained it to `min(420px, calc(100vw - 56px))`; on screens 380px and narrower it uses 20px side margins. This avoids full-width edge-to-edge controls.
- Preserved 44px control height and the mobile-hidden Dates row. Synchronized root/website HTML and service workers; cache v29. Production untouched.

## 20 December 2026 — Simplified course filter groups
- Reduced selector to the 14 requested groups and applied compact labels (Happiness, AMP, Sahaj, Kids Courses, SSY, Sanskar Kendra, etc.).
- Grouped IP Junior, IP Kids, IP Teens and IP2 under Kids Courses. Existing source records and search matching are retained. HTML copies synchronized; service-worker cache v31.

## 20 December 2026 — Revised course filter to 11 groups
- Replaced the previous 14-group selector with Happiness, AMP, Sanyam 1, Sanyam 2, VTP, DSN, Blessings, Yoga, Intuition, Shakti Kriya and Wellness.
- Restored Intuition Process as its own filter category (including IP Junior/Kids/Teens/IP2). Omitted categories remain in source data/search; no records deleted. HTML copies synchronized; cache v32.
- Temporarily grouped Medha and Utkarsh under the Intuition filter category; cache v33.
- Compact mobile course filter: 38px control height (36px on very narrow screens), smaller icon/text/chevron; desktop unchanged. Cache v34.
- Fixed mobile course-filter opening: removed automatic focus from its search input so the keyboard does not pop up and push/obscure the options. Manual search-field tap still works. Cache v37.
- Simplified and restyled course filter: list only, no heading/clear-all/search controls; compact floating panel with category swatches and selected-state styling. Cache v37.
- Added rotating typewriter-style search examples to guide city + course queries; pauses while the user interacts and respects reduced-motion settings. Cache v38.

- Fixed smart course searches for Wakad, including the `Waked` spelling variant. Wakad searches now include nearby geocoded Pune/PCMC venues within a 15 km radius.

- Hid the Course Type button and made smart search the primary discovery path. Added typo-tolerant matching for known city names and Wakad/Waked aliases; bumped service-worker cache.

- Fixed generic course-family searches (notably AMP) being over-filtered by an equally specific catalogue label. `AMP` now includes variants such as `AMP BusyBee`.

- Hardened `this week` / `next week` natural-language parsing so week phrases are extracted before other date tokens and applied as explicit local-calendar ranges.

- Fixed week/date searches for Ashram programmes by supporting their ISO `YYYY-MM-DD` date format alongside regular course date strings.

- Added geographic PIN-code search: entering a six-digit Indian PIN includes mapped programmes within 8 km of the median coordinate of that PIN's current course records, including nearby PIN codes without relying on numeric sequence.

- Combined the search field and Choose Course control into one unified pill-shaped search bar with a separated right-side course chooser.
