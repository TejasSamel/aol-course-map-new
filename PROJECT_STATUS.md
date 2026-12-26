# Course Finder — Project Status

Last updated: 17 December 2026  
Working repository: `TejasSamel/aol-course-map-new`  
Working branch: `optimization`

## Project goal

Maintain the Art of Living Course Finder map: a simple, attractive way to explore upcoming courses by location, search/filter courses, and open useful course details and registration links.

## Working rules

- Work on the `optimization` branch only unless the user explicitly approves another branch.
- Do not modify or deploy production as part of this work.
- Exclude Ashram-hosted course records from all active Course Finder datasets for now, including fetched normalized/raw outputs, prepared/final data, public JSON, markers and dropdown options.
- Keep any original source/archive separate and out of the active pipeline so Ashram courses can be reconsidered in a later phase.
- Prefer small, reviewable changes. Verify generated data and staging before considering a task complete.
- Do not trigger the data-refresh workflow unless the user asks or approves.

## Current known implementation

- The repository contains a Python data-preparation pipeline and a static Leaflet website.
- `fetch_all_india_hp.py` fetches in-person program data.
- `prepare_map_ready_courses.py` normalizes source records and prepares map coordinates and fields.
- `merge_manual_locations.py` applies approved manual coordinate corrections.
- `ashram_filter.py` provides the shared Ashram venue detector used throughout the pipeline.
- `build_public_map_data.py` creates a minimized public JSON file for the website and enforces Ashram exclusion.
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

## Latest implementation update — 17 December 2026

- India-focus mask uses the simplified national boundary GeoJSON (36 state/UT features; coordinate extent 68.186–97.415°E, 6.754–37.078°N), dissolved with Turf so internal state borders do not create mask seams.
- The map starts centered on India, but navigation is no longer geographically clamped to India; users can pan to neighbouring countries and see them blurred outside the national outline. Minimum zoom lowered to 3 for wider context.
- Root and `website/` HTML copies were synchronized and verified identical before the change. Browser verification is still required, especially pan/zoom mask alignment and the Ladakh outline.

- Course selector is now a checkbox-based multi-select dropdown in both frontend copies.
- Users can select multiple exact course titles; map filtering uses OR/union behaviour (a course is shown when its title matches any selected title).
- City search continues to combine with course selection.
- Selected count, course-only Clear control, outside-click close and full reset are implemented.
- Both HTML copies were verified identical. Browser/staging testing is still pending.

## Current design / product decisions

- Keep the map easy to use as a course viewer, not a cinematic experience.
- Retain the Earth/globe-style direction discussed for the course viewer, with country filtering where applicable.
- Keep the interface clear, vibrant and usable; avoid an overly dark or cluttered presentation.
- Ashram-hosted courses are excluded from all active Course Finder data for now; original records, if retained separately, are not consumed by the active pipeline.

## Immediate work queue

1. Continue optimising regular/non-Ashram courses.
2. Review the coordinate anomalies identified in the previous working session (the earlier handover recorded 8; re-run checks to confirm the current count).
3. Run the updated fetch/preparation/final/public pipeline and confirm Ashram records are absent at every active stage.
4. Verify counts, map behaviour, dynamic dropdown options, markers, popups and registration links on staging.
5. Revisit Ashram courses as a separate later phase.

## How to resume in a new chat

Start with: **"Continue Course Finder. Read PROJECT_STATUS.md, TODO.md, CHANGELOG.md and TECHNICAL_NOTES.md first. Work on optimization only; do not touch production."**

Then inspect the current GitHub branch and relevant files before editing. Treat these documents as a handover, but treat the current repository contents as the source of truth for code and data.


## Latest verified handover — 2026-12-17

This section supersedes any older conflicting UI, map-mask, data-count or workflow notes above.

### Repository and safety
- Active work remains on `optimization` in `TejasSamel/aol-course-map-new`.
- Production repository `TejasSamel/aol-course-map` and production site `https://coursefinder.pages.dev` have not been modified.
- Root `index.html` and `website/index.html` were verified identical after the latest UI changes.
- Latest verified frontend commit: `c116385e3251982a1d50de835e51a655bd4efb41`.

### Current map and UI
- India boundary is a thin orange outline (`#f28c28`, weight 1.5); outside-India blur has been removed. Neighbouring countries remain normally visible and map panning is allowed.
- Ashram-hosted courses remain excluded by the active frontend safety filter and should remain excluded during this phase.
- Permanent course labels, marker clusters, course popups, city search and multi-select course filtering remain.
- Course filter categories now use a fixed, distinct colour palette shared by filter swatches and map markers.
- The Course colours legend has been removed completely for now.
- City search and Select Courses controls have softer rounded styling, subtle blue-white gradients and shadows.
- Keep the UI clear and practical; preserve all course labels and existing filter behaviour.

### Latest data refresh
- GitHub Actions run #8 completed successfully on 2026-12-17.
- Fetch pipeline reported 6,900 unique offline courses; preparation and public-data build each reported 6,900 records.
- Refreshed public JSON was committed at `146fba9714924738daf05af9ac5580defb73145b`.
- The map UI currently reports 6,250 selectable courses because its counter counts records with a recognised course presentation; this is not the raw JSON record count.
- The run reported 0 Ashram-hosted courses excluded by the build-stage detector. This needs investigation against the explicit requirement to exclude Ashram courses; do not assume the detector is correct just because the run succeeded.
- The daily workflow is configured for 08:00 IST (`30 2 * * *`) and manual dispatch remains available. It serializes refresh runs and rebases before pushing.

### Validation still required
- Confirm Cloudflare staging has deployed the 6,900-record JSON from the latest commit.
- Investigate why the frontend selectable count is 6,250 and explain the 650-record difference by checking presentation classification.
- Audit Ashram exclusion across all active pipeline stages; the latest build-stage exclusion count of zero needs explanation.
- Browser-test the latest button styling, distinct colours, markers, filters and permanent labels on staging.
- Do not deploy, merge or modify production without explicit user approval.

### New-chat handover
Use the user's exact instruction:
**"Continue Course Finder. Read PROJECT_STATUS.md, CHANGELOG.md, TODO.md and TECHNICAL_NOTES.md from the optimization branch and resume from the latest status. Do not touch production."**


## Latest smart-search update — 17 December 2026
- Natural-language search now extracts course duration separately from course aliases and applies it to course titles.
- Pune location matching includes a 25 km coordinate radius around central Pune, in addition to literal city/address matching, so suburb-labelled courses can be found.
- No source course coordinates or records are changed. Browser/staging verification is still pending.

- Smart-search alias coverage now includes `advance course` / `advanced course` as well as AMP and full program names.

- Combined smart search supports teacher-name clauses (`with`, `by`, `teacher`) alongside course category, location, and duration.

- Partial teacher queries such as `DSN with` retain the course-category results until a teacher name is entered.

- Mobile search/filter controls adjusted to use available viewport width; search placeholder and Course Type label should no longer be unnecessarily clipped/wrapped.

- Corrected escaped regular-expression patterns in smart-search parsing; teacher and duration filters are now included in render-cache identity.

- Smart search now supports course/teacher/location/language/date combinations, teacher-only matching, and conservative typo tolerance. Autocomplete and proximity-based searches remain intentionally out of scope.


## Smart-search parser correction — 17 December 2026
- Expanded course-title classification so `Advance Course` and both `Advance/Advanced Meditation Program` title variants map to the Advance Meditation Program category.
- Corrected teacher-clause extraction so trailing location, language and date filters are preserved instead of being discarded.
- Root and website HTML copies are synchronized. Static validation is complete; browser/staging verification remains outstanding. No refresh workflow or production files were touched.


## Direct teacher-name search — 17 December 2026
- Smart search now indexes instructor names from loaded course records and recognizes direct-name queries after a course alias, without requiring `with` or `by`.
- The parser preserves trailing location, language and date filters after extracting a known instructor. Browser/staging verification remains pending.


## Partial direct teacher-name matching — 17 December 2026
- Direct teacher searches now support a teacher-name token (such as a first name) when the full name is not typed, preferring exact full-name matches first. Remaining query terms continue through location/language/date parsing. Browser/staging verification remains pending.


## Teacher honorific normalization — 17 December 2026
- Smart search strips common address terms `ji`, `didi`, and `bhaiya` from the query before identifying teacher names or parsing remaining filters. Course source records remain unchanged. Browser/staging verification pending.


## Course label collision layout — 17 December 2026
- Replaced group-centred grid positioning with least-displacement candidate placement around each marker. Labels avoid overlapping other labels and covering nearby pins where possible; shifted labels receive connectors to their own markers. Browser/staging verification pending.

- Collision detection uses spatial buckets to limit checks to nearby labels and pins; full-dataset scans are avoided for each candidate position. Browser/staging performance verification remains pending.


## Cluster zoom connector fix — 17 December 2026
- Individual label layout is suppressed below zoom 9 and connector lines are cleared at those zoom levels. At closer zoom, clustered child markers are excluded using the cluster group's visible-parent check. Browser/staging verification pending.


## Unified teacher query parsing — 17 December 2026
- Teacher names are now identified through one indexed full/partial-name path after optional connector words (`with`, `by`, `teacher`, `instructor`) are removed. Honorific and connector variants should therefore behave consistently. Data inspection found one Gujarat match for Alka Patel in Vadodara. Browser verification pending.


## Gujarat spelling normalization — 17 December 2026
- Smart-search location parsing now maps `gujrat` and `gujarath` to `gujarat`, matching canonical state names in course addresses. Browser verification pending.


## IP teacher search alias — 17 December 2026
- Added standalone `IP` as a smart-search alias for the existing `Kids Programs` category so it can be combined with teacher and city filters. Browser verification pending.


## Mobile usability pass — 17 December 2026
- Added safe-area and dynamic viewport support, keyboard-aware floating controls, larger touch targets, visible touch-friendly zoom controls, map resize/orientation handling, and compact portrait/landscape rules. Root and website HTML copies synchronized. Must still verify on real Android and iPhone devices; production untouched.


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


## 17 December 2026 — Ashram map landmarks
- Implemented a permanent circular landmark at every Ashram location currently present in `ashrams.json`, using the user's supplied Vishalakshi Mantap photograph with a blue circular ring.
- Landmarks use a dedicated Leaflet pane/layer and do not enter the course marker cluster. Clicking opens the corresponding `programs_url` in a new tab; hover tooltip displays the Ashram name.
- Existing orange course pins, course search, and course filters are unchanged.
- Updated the existing registry entries with the user's replacement names and URLs. Amravati and Farrukhabad remain pending verified coordinates before they can be plotted.
- PWA cache bumped to v4 and now includes `ashrams.json` and `ashram-landmark.jpg`.
- Static checks: root and website HTML copies match; landmark layer, click-through, separate pane, registry updates and cache entries verified. Browser/staging visual test remains pending.
- No production repository, deployment, or data-refresh workflow touched.

## Ashram landmark registry update — 17 December 2026
- `ashrams.json` now contains 26 entries, including the two newly added locations:
  - Farrukhabad Gurukul Ashram — 27.3937886, 79.6288678 — official campus page: `https://register.vvmvp.org/ekam/index.php/public/campus/index/0123`
  - Amravati Ashram — 20.8524481, 77.811942 — official campus page: `https://register.vvmvp.org/ekam/index.php/public/campus/index/0128`
- Coordinates came from the Google Maps place coordinates supplied by the user. Campus destinations were verified from the official Art of Living campus directory.
- The existing landmark renderer reads `ashrams.json`, so these entries use the same circular landmark style and separate non-clustered layer as the existing Ashrams.
- Pending: verify both markers and their click-through destinations on staging/browser. No production change, deployment, course-data refresh or course-search modification was made.

## Ashram landmark deployment fix — 17 December 2026
- Root cause of missing landmarks: Cloudflare Pages publishes the `website/` directory, while the registry and image had initially been added only to the repository root.
- Added matching copies at `website/ashrams.json` and `website/ashram-landmark.jpg`. Root copies remain in place.
- The staging build should now be able to fetch the 26-entry registry and the shared landmark image. Await the optimization branch deployment, then browser-test markers and click-throughs.
- No course data or course-search code changed. Production remains untouched.

## Ashram landmark image rendering follow-up — 17 December 2026
- Staging confirmed the 26 Ashram marker positions and tooltips render, but the photo inside each circle was blank.
- Updated both frontend copies to embed the shared Vishalakshi Mantap JPEG directly in the marker HTML as a data URI, avoiding relative-path and stale-file caching issues.
- Bumped service-worker cache to v5 and synchronized root/website service-worker files.
- Pending: hard-refresh staging and visually confirm photo rendering and click-through destinations. Production remains untouched.

## Ashram marker image URL follow-up — 18 December 2026
- The staging screenshot still showed blank white circles after the embedded-image approach.
- Switched the marker image to the root-relative deployed file `/ashram-landmark.jpg`; verified that the JPEG exists in `website/`.
- Bumped PWA cache to v6. Root and website HTML/service-worker copies are synchronized.
- Pending: staging screenshot confirmation that the photo is visible. Production remains untouched.

## Multi-city OR search — 18 December 2026
- Added OR-based location alternatives to smart search. Example: `DSN in Pune or Nagpur` matches DSN courses in either city.
- Location alternatives are evaluated independently; other parsed constraints continue to apply to every result.
- Existing single-city matching and Pune coordinate-based radius behaviour are preserved.
- Root and website HTML copies are synchronized. Service-worker cache is v7 in both copies.
- Pending browser verification after the optimization branch deployment.

## Nearby course fallback — 18 December 2026
- Added a 50 km nearby fallback for city searches with no exact matching courses. The map displays up to 10 closest eligible courses within that radius.
- Exact city results are preferred. In multi-city OR searches, fallback is evaluated separately for each city with no exact match.
- Existing course/teacher/language/date and selected course-type filters are retained. Stats indicate when nearby results are being shown.
- Added a static coordinate index for common Indian cities; less-common city names without a coordinate entry will not yet trigger nearby fallback.
- Root and website HTML copies are synchronized; service-worker cache is v8.
- Pending browser verification on the optimization preview. Production remains untouched.

## Conditional Ashram landmark visibility — 18 December 2026
- Ashram markers no longer clutter the map by default. They are shown only when the user explicitly searches for `ashram`.
- Searching for courses or teachers (e.g. Bawa Dinesh) hides the entire Ashram layer; clearing the search hides it again unless the query explicitly contains `ashram`.
- Course pins, course filters, and the separate Ashram click-through layer are otherwise unchanged.
- Root and website HTML/service-worker copies are synchronized; cache version is v9.
- Pending staging browser verification. Production remains untouched.

## Corrected course-linked Ashram landmark behaviour — 18 December 2026
- User clarified that Ashram landmarks should appear only when a currently matching course is actually hosted at that Ashram.
- Removed explicit-search-word gating. For each current course result, the frontend checks the course title/centre/address/street/city text for the exact Ashram venue name (or Sri Sri University).
- Only matching Ashram landmark(s) are displayed, with a permanent name label; all unrelated Ashram markers stay hidden. Mere proximity to an Ashram is not sufficient, preventing false positives for other venues in the same city.
- Async landmark loading triggers a fresh render after the registry is ready.
- Root and website HTML copies are synchronized; service-worker cache is v10.
- Pending staging verification. Production remains untouched.

## City-scoped Ashram landmark discovery — 18 December 2026
- User clarified that searches such as `DSN in Pune` must also surface the Pune Ashram landmark, because Ashram-run programs may be listed separately on the Ashram's own programs page and are excluded from the regular course dataset.
- With one or more explicit city constraints, show the registered Ashram landmark(s) in each requested city alongside regular matching course pins. This also applies to OR city searches.
- Without a city constraint, continue showing only Ashrams explicitly identified as venues in matching course records.
- Added city canonicalization for common aliases (Bangalore/Bengaluru, Mysore/Mysuru, Trivandrum/Thiruvananthapuram, Baroda/Vadodara, Cuttack/Kataka).
- Root and website HTML copies are synchronized; service-worker cache is v11. Pending staging browser verification. Production remains untouched.

## Latest Ashram marker behaviour — 18 December 2026
- Ashram landmarks are no longer intended to be visible on the initial map.
- A city-only search (for example, `Pune`) shows registered Ashram landmark(s) in that city.
- A course/teacher/filter + city search (for example, `DSN in Pune`) shows an Ashram marker only when a matching program is actually identified as being held at that Ashram. City match alone is not enough.
- Course/teacher searches without a city use the same actual-venue requirement.
- Marker labels remain attached to the visible Ashram markers; marker clicks continue to open the configured Ashram programs URL.
- Limitation: individual Ashram programs are not yet indexed. A separate Ashram programs feed is needed for Ashram-only batches to trigger markers reliably. Do not infer their existence from city proximity.
- Latest change was made only on `optimization` in the optimization repository. Production remains untouched; no data refresh or deployment was run.

## Separate Ashram programs index — 18 December 2026

- Confirmed the official Ashram pages embed a JSON-compatible `vvmvp_event_list` object in their HTML. It includes an Ashram registry, program catalogue, language lookup and event records with `ashram_id`, event IDs, names, dates, venue/mode and registration metadata.
- Added `scrape_ashram_programs.py` to extract that embedded object and write only to the separate `ashram_programs.json`; it does not feed the regular course pipeline or public map JSON.
- Event identity is `ashram_id:event_id`; same-named courses at different Ashrams remain distinct. Failed fetches retain that Ashram's previous records and expose a per-Ashram status.
- Added a dedicated manual workflow `.github/workflows/index-ashram-programs.yml`, with pilot (Bangalore, Pune, Rishikesh) and all-official-platform scopes. It checks out and pushes only to `optimization`.
- The initial dataset is empty. The workflow has not yet been run, so no live program count or pagination completeness is claimed.
- Registry entries outside `programs.vvmvp.org` are marked unsupported/skipped rather than guessed or scraped from unrelated sites.
- Production, regular course data, regular refresh workflow and deployment remain untouched.



## Separate Ashram source update — 18 December 2026
- Updated `scrape_ashram_programs.py` to fetch the Nagpur Ashram page as the shared event-payload source. The uploaded Nagpur source snapshot contained 588 events across 22 Ashram IDs; its page initialization applies a local filter for Nagpur after loading the shared payload.
- Added a second fail-closed guard requiring at least five distinct Ashram IDs in addition to the existing 100-event minimum.
- The scraper continues to resolve curated Ashrams by official slug/ID and updates only the separate `ashram_programs.json` dataset.
- Not yet live-validated: Bangalore and Nagpur uploaded snapshots differed by two records (590 vs 588). Do not treat the new source as proven stable until a manual pilot run and per-Ashram count checks succeed.
- No GitHub Actions workflow was dispatched, no regular Course Finder data was changed, and production remains untouched.


## Ashram programme integration — 18 December 2026

- `ashram_programs.json` now contains 426 public records with workflow status `approved` only, imported from the December 2026 Excel snapshot.
- The Ashram feed is loaded independently from `courses_for_map_final.json`; it is not inserted into `allCourses`, regular course markers, category dropdowns or regular course totals.
- Programme records are associated with the existing 26 curated Ashram pins. Explicit source-name aliases cover Triveni/Pune, Vidarbha/Nagpur, Bodh Gaya/Bodhgaya, Farrukhabad and SSU Gurukul/Sri Sri University. Current source records map to 21 of the 26 pins; the remaining five stay in the curated registry without programme rows.
- Clicking a relevant Ashram pin opens a popup with approved programmes, dates, course type and registration link; the Ashram page is retained as a fallback.
- Registration URLs are generated using the event-ID URL pattern. They are not individually verified as working. Teacher names and comments are blank because they are absent from the current source.
- Root `index.html` and `website/index.html` are byte-identical. Service worker cache is v13 and includes `ashram_programs.json`.
- All inline scripts pass JavaScript syntax compilation. Browser interaction testing remains outstanding. No production repository or deployment was touched.


## Ashram programme map integration update — 2026-12-18
- Separate Ashram landmark markers and their dedicated popup layer have been removed.
- Approved/public records from `ashram_programs.json` are converted into standard map/search records at the coordinates in `ashrams.json`.
- Ashram records remain separately sourced and are combined with regular course records only after loading for shared search, filters, clustering, labels, and popups.
- Ashram popups use the standard course popup and include Ashram identification plus the registration link.
- Browser interaction testing is still pending; verify searches such as `AMP in Bodhgaya`, `Hatha Yoga in Bodhgaya`, and `Happiness in Pune`.
- Production remains untouched.


## Ashram all-centre event feed — 2026-12-19
- User confirmed the map must show programmes from all curated Ashrams, not only the four Bodh Gaya records or the initial pilot.
- The official shared VVMVP event feed is indexed across every curated Ashram whose programme page is hosted on `programs.vvmvp.org` (workflow uses `--all`).
- Scraper output now includes the exact fields consumed by the map adapter: `course_name`, `course_type`, `course_dates`, `workflow_status`, `visibility`, and `registration_link`, while retaining source audit fields.
- The Ashram workflow copies the refreshed JSON into `website/ashram_programs.json` so Cloudflare Pages receives the same all-Ashram snapshot.
- Curated Ashram sources outside the VVMVP portal are not silently treated as scraped; they require source-specific integrations.
- Workflow execution and final record counts are pending after this change. Production remains untouched.


## Excel-master Ashram programme snapshot correction — 19 December 2026
- User re-uploaded `Ashram_Programme_List_Dec_2026(2).xlsx`.
- Its `Public Programme Events` sheet contains 564 rows: all 564 are public; 426 are `approved` and 138 are `pushed_to_gws`.
- Bodh Gaya has 9 rows (4 approved + 5 pushed_to_gws). The previous 426-record JSON wrongly dropped the 138 pushed_to_gws records.
- Generated a replacement JSON from the workbook with all 564 records and retained the workbook's event IDs, Ashram names, programme titles/types, dates, categories, mode, age, contacts and source keys.
- Frontend status filter now accepts `pushed_to_gws` as well as approved/published/active.
- Registration URL is still derived from Event ID using the VVMVP URL pattern; the workbook has no separate registration URL column and individual URLs have not been independently validated.
- The replacement JSON must be installed as both root and `website/` `ashram_programs.json`; browser verification remains pending. Production untouched.


## Latest verified handover — 2026-12-19 (Ashram Excel master)
- The replacement workbook snapshot is already installed at both `ashram_programs.json` and `website/ashram_programs.json`; both files have the same Git blob SHA.
- Verified 564 records: 426 `approved` and 138 `pushed_to_gws`; Bodh Gaya has all nine records (4 + 5).
- All 564 records resolve to one of the 26 curated Ashram pins through the frontend alias map; 21 Ashram locations currently have programme records. Event IDs are unique.
- Root and website HTML copies and service-worker copies are identical. Frontend accepts public `pushed_to_gws` and service-worker cache v15 includes the Ashram JSON.
- Remaining work: validate generated event URLs against live official event pages, then browser-test Bodh Gaya's nine programme markers/cards and broader Ashram search/popup behaviour on the optimization preview.
- The workbook snapshot contains 10 records starting on 18 Dec 2026, one starting on 19 Dec, and 553 with later start dates. Do not silently discard past-starting records; confirm the intended display policy separately.
- Production repository and production site remain untouched.


## Latest frontend adjustment — compact date labels (19 December 2026)
- Permanent map labels now format ISO start dates as `D Mon` (example: `2026-12-26` → `26 Dec`).
- Full dates in popups and share details are unchanged; only the small permanent marker label is shortened.
- Root and website HTML copies are identical; both service-worker copies are identical and bumped to cache v16. Dense-area browser verification remains pending on the optimization preview. Production remains untouched.


## Latest map layout work — dense city labels (19 December 2026)
- The permanent label layout now searches a wider 240px orbit in 16 directions and places the most locally crowded areas first.
- Collision and pin-cover penalties are stronger; displaced labels retain connector lines to their actual pins. Course coordinates and course data are unchanged.
- Root and website HTML copies are synchronized; both service-worker copies are synchronized at cache v17. Dense-city browser verification remains pending on the optimization preview. Calendar proposal deferred; production untouched.


## Latest correction — city-scale course label density (19 December 2026)
- Bengaluru search returned 582 programmes in the visible city extent. Individual labels cannot all be legible at that scale; therefore labels are hidden below zoom 15 while every course remains represented by its pin/marker-cluster count. Individual labels return at zoom 15+.
- Root and website HTML are identical; root and website service workers are identical at cache v18. Verify city overview, cluster expansion and close-up labels on the optimization preview. Production untouched.


## Search visibility correction — Sanyam (19 December 2026)
- The optimization dataset has four Sanyam records, distributed across Shoranur-I (Kerala), Sonarpur (West Bengal), Ludhiana (East), and Gopalpur/Palampur (Himachal Pradesh). A global Sanyam search therefore spans multiple states rather than one city.
- Small result sets (1–10 programmes) now show labels from zoom 5+, even across state-wide bounds. Larger sets retain the zoom-15 label threshold to avoid dense-city clutter.
- Root/website HTML and service workers are synchronized at cache v19. Verify Sanyam and Bengaluru on preview. Production untouched.


## Sanyam search parser fix — 19 December 2026
- Root cause confirmed: `Sanyam` was parsed as a location because it was missing from smart course-term parsing. This prevented matching both regular and Ashram records.
- `Sanyam`, `Sanyam 1` / `Sanyam Level 1`, and `Sanyam 2` / `Sanyam Level 2` now parse as course terms; additional city/location terms can still be applied.
- Small-result label threshold is now 25. Root and website HTML copies are identical; both service-worker copies are identical at cache v20. Browser testing on optimization preview remains pending. Production untouched.


## Latest search work — catalogue-wide course parsing (19 December 2026)
- Search terms are now generated dynamically from the same `classifyCourseTitle()` labels used to group map markers, across regular and Ashram programmes. The parser chooses the longest matching phrase before interpreting remaining tokens as location/teacher/date modifiers; exact presentation-label filtering is applied.
- This addresses the general class of bug where an unrecognised course name was mistaken for a city, including labels such as KYC/KYT, Medha/Utkarsha Yoga, Yoga subtypes and Sanyam. Existing explicit aliases (AMP, HP, Sahaj, IP, etc.) remain, with longest-match precedence. Sanyam level parsing retained.
- Audit snapshot: 7,464 source records total (6,900 regular + 564 Ashram); 6,814 classified for map display. 650 remain excluded/unclassified under the existing map policy, primarily Follow Up and Satsang. No source rows altered.
- Root/website HTML copies match; both service-worker copies match at cache v21. Browser verification across all categories is still pending. Production untouched.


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


## Kailash Ashram Linktree feed — 19 December 2026
- Added a Linktree-specific scraper for Kailash Ashram, Dharamshala. It associates each programme heading with its `Program Registration` URL, ignores accommodation links, interprets yearless date ranges, and keeps only upcoming entries.
- Successful refresh replaces only records with the `linktree:kailashashram:` identity prefix. On fetch or parse failure, previous records are preserved.
- Ashram index workflow now runs daily at 08:00 IST and installs BeautifulSoup for parsing. Manual `--all` also includes the Linktree adapter.
- First GitHub Actions run extracted 20 upcoming Kailash Ashram programmes, but 18 unrelated VVMVP source failures caused the job to stop before committing the dataset. Scraper exit handling has been corrected so successful sources can still be committed on a partial run. Await rerun and verify markers/registration buttons on optimization preview. No production changes.

## Latest mobile map framing — 20 December 2026
- The initial map view now uses zoom 4 on screens at or below 700px wide, so the full west-to-east extent of India fits better on portrait phones. Desktop/tablet keeps zoom 5.
- The Reset Filters action uses the same responsive zoom, preventing reset from returning mobile users to the overly tight opening crop.
- Root and website HTML copies are synchronized. Both service workers are synchronized at cache v26 so installed PWAs reload the updated map framing.
- Browser verification on a real mobile viewport is still pending. Production repository and deployment were not touched.

## Mobile course-popup visibility — 20 December 2026
- Course marker popups now use Leaflet auto-pan and keep-in-view so a popup opened near the top/edge of the map is moved into view instead of remaining clipped.
- On mobile-sized screens, popup auto-pan reserves 390px at the bottom for the floating Search, Course and Dates controls; desktop retains a small 24px bottom inset.
- Root/website HTML copies are synchronized; both service workers are synchronized at cache v27. Real-device testing remains pending; production untouched.

## Compact mobile controls — 20 December 2026
- On phone-sized layouts, the large Dates row is hidden; date filtering remains available on larger screens. Search and Course Type controls are reduced from 56px to 44px high, and vertical gaps are tightened.
- The mobile popup auto-pan bottom safe area is reduced from 390px to 250px to reflect the shorter two-control panel while leaving room for count/credit.
- Root/website HTML copies and both service-worker copies are synchronized; cache v28. Mobile browser verification pending. Production untouched.

## Narrow centered mobile panel — 20 December 2026
- The phone Search/Course panel is now centered and narrower: max width 420px, with 28px minimum side margins on ordinary phone widths; very narrow screens use 20px margins. It no longer stretches almost edge-to-edge.
- Existing compact 44px controls and hidden mobile Dates row are preserved. Root/website HTML and service-worker copies synchronized; cache v29. Production untouched; phone preview verification pending.

## Course filter simplification — 20 December 2026
- Filter selector reduced to exactly 14 groups in requested order: Happiness, AMP, Sahaj, VTP, Sanyam 1, Sanyam 2, DSN, Blessings, Kids Courses, SSY, Sanskar Kendra, Wellness, Eternity, Shakti Kriya.
- Display labels are shortened without changing underlying course search terms. Intuition Process variants (IP Junior/Kids/Teens/IP2) are grouped under Kids Courses. Root and website HTML copies synchronized; service-worker cache v31.

## Revised course filter groups — 20 December 2026
- Filter now shows exactly 11 groups in requested order: Happiness, AMP, Sanyam 1, Sanyam 2, VTP, DSN, Blessings, Yoga, Intuition, Shakti Kriya, Wellness.
- Intuition Process variants (IP Junior/Kids/Teens/IP2) remain classified as Intuition. Other course families omitted from the selector remain available through search and map data; no source records were deleted. Root/website HTML copies synchronized; service-worker cache v32.
- Medha and Utkarsh course titles are temporarily classified under Intuition, as requested; service-worker cache v33.
- Mobile course filter control reduced to 38px height (36px on very narrow phones), with smaller icon, text and chevron; desktop sizing unchanged. Cache v34.
- Opening the course filter no longer auto-focuses its search input, preventing the Android keyboard from covering the filter list. Users can tap the search field manually. Cache v37.
- Course filter menu simplified to the category list only; removed “Select course types”, “Clear all”, and the filter-search field. Redesigned as a compact rounded floating list with clearer spacing, category colour dots and selected-state styling. Cache v37.
- Added animated search-box placeholder examples (AMP in Pune, DSN in Bengaluru, Sahaj in Hyderabad, Happiness in Mumbai, VTP in Delhi, Intuition in Chennai). Animation pauses on focus/typing and resumes on blur; respects reduced-motion preference. Cache v38.

### Wakad locality search fix (20 Dec 2026)
- `AMP in Wakad` now treats Wakad as a locality around Pune and includes geocoded course venues within 15 km of Wakad, rather than requiring the literal word Wakad in the source address. The common misspelling `Waked` is normalised to Wakad.
- Pune city search retains its existing 25 km coordinate-based matching. Production remains untouched.

### Search-first discovery update (20 Dec 2026)
- Hid the legacy Course Type selector; the main search box is now the primary course discovery control. Existing internal category classification and matching remain available to smart search.
- Smart search now resolves minor spelling mistakes in known city names against the supported city index, and recognises `Waked` as Wakad. Added Wakad's locality centre for nearby-result fallback. Search still supports course family, teacher aliases, duration, language, dates, and city combinations.
- This is an incremental improvement, not a guarantee that every natural-language phrasing is supported. Live-preview testing remains pending.

### AMP family-search correction (20 Dec 2026)
- Fixed smart-search precedence so a generic family alias such as `AMP` is not narrowed to a same-length individual catalogue label. This preserves variants such as `AMP BusyBee` when searching `AMP in Pune next week`.
- Verified against the current 6,900-row course JSON: the next-week window (21–27 Dec 2026) contains one AMP within 25 km of Pune, `AMP BusyBee` on 25–27 Dec, approximately 16.3 km from Pune centre. The previous exact-label refinement incorrectly excluded this record.

### Week-range parsing hardening (20 Dec 2026)
- Moved `next week` and `this week` parsing ahead of weekday/date token parsing and remove the full phrase immediately after creating the local-calendar date range. `next week` means the next Monday–Sunday window.
- This addresses the reported case where `AMP in Pune next week` retained broad AMP/Pune matches instead of applying the week window. Preview verification is still required.

### Ashram ISO-date search fix (20 Dec 2026)
- `parseSearchDate()` now accepts both regular-course dates (`25 Dec 2026`) and Ashram ISO dates (`2026-12-26`), with calendar-date validation. This fixes week/date searches silently excluding Ashram programme records.
- Verified the Ashram dataset includes an approved public `4 Days AMP with Pragya-ji` programme dated 26–29 Dec 2026, which overlaps the next-week window of 21–27 Dec 2026. Live preview verification remains pending.

### Geographic nearby PIN-code search (20 Dec 2026)
- Smart search now recognises six-digit Indian PIN codes. It builds a robust median coordinate for each PIN from mapped course records and includes all course/Ashram records within 8 km of that centre, regardless of their own PIN. This avoids assuming sequential PIN numbers are geographically adjacent and naturally excludes distant mis-geocoded records.
- `421201` was checked against the current regular-course JSON: its 16 seed records produce an 8 km geographic cluster of 51 records across PINs including 421201 and 421204 (plus nearby Kalyan/Ulhasnagar-area PINs). This is based on current mapped data; verify the user-facing result on the preview.

### Unified search and course chooser control (20 Dec 2026)
- Combined the search input and `Choose Course` trigger into one continuous rounded capsule, with the course chooser as a distinct right-hand segment. The existing course-selection menu and search behaviour are retained.
- Updated desktop/mobile grid placement and service-worker cache. Visual confirmation on the deployed preview is pending.


## Partial teacher-name search — 21 December 2026
- Added prefix matching for consecutive partial teacher-name words. For example, `ladoo kum` resolves to the complete indexed teacher name `ladoo kumawat`; a single token such as `kum` also resolves when it prefixes a known teacher-name word.
- Matching assigns the canonical full teacher name before course filtering, so the course's teacher field is checked consistently.
- Root and `website/` HTML files are synchronized; service-worker cache is v70.
- Still required: verify live preview searches `ladoo`, `ladoo kum`, `ladoo kumawat`, `kumawat`, and `kum`, plus a teacher + city/course combination. Production remains untouched.


## Lonavala autocomplete — 21 December 2026
- Lonavala is now explicitly included in the city suggestion index (Maharashtra) even if no current course record uses Lonavala as its exact city field.
- Added a Lonavala geographic centre for the existing nearby-course fallback. This does not create synthetic course records; nearby results still come from real course data.
- HTML copies are synchronized; service-worker cache v71. Verify on the optimization preview. Production untouched.


## Focused-search labels at low zoom — 21 December 2026
- Root cause of the missing Lonavala result label: individual labels were globally hidden below map zoom level 5, even when the search returned just one marker.
- Updated visibility so a focused search with 1–20 active markers displays its labels at low zoom. The unfiltered overview remains uncluttered.
- HTML copies synchronized; service-worker cache v72. Live preview verification pending. Production untouched.


## Ashram teacher indexing — 21 December 2026
- Root cause confirmed: Triveni Ashram's four Pune events (event IDs 3144, 4859, 3145, 4319) contain "Rishi Vidhyadhar" in `course_name` / `title`, but their `teacher_name` field is empty.
- Ashram map records previously copied only `record.teacher_name` into `course.teachers`, so the teacher parser correctly excluded those records.
- Now extract the trailing instructor name from Ashram programme titles when the structured teacher field is blank. Trailing "Ji" and joined "Vidhyadharji" forms are normalised.
- HTML copies synchronized; service-worker cache v73. Preview verification pending. Production untouched.


## Yogi Umesh / Moodadi event 3703 — root cause clarified
- Source record is approved and public, with dates 24–27 Dec 2026 and valid Moodadi Ashram coordinates.
- Its `teacher_name` is blank; "Yogi Umesh ji" exists only in `course_name`.
- Correct mapping must extract the title-only instructor AND canonicalize Yogi Umesh to Umesh Pradhan, because the existing search alias resolves to Umesh Pradhan. Both steps are now present in the v74 code.


## Multi-teacher Ashram title indexing — 21 December 2026
- Root cause of Tafti undercount: title-derived instructor text was extracted as one string, so co-teacher titles such as "Swami Kaushik Ji (Kashi Bhaiya) & Hassan Tafti Ji" were indexed as one combined teacher instead of two.
- Extractor now splits "&" and "and", removes parenthetical aliases and honorifics per name, and canonicalizes Hasan Tafti → Hassan Tafti. Yogi Umesh → Umesh Pradhan remains.
- Ashram event IDs 5092, 5293, 4799, and 5301 contain Tafti in their titles. Preview should now return all four for "Tafti".
- HTML copies synchronized; cache v75. Live preview verification pending. Production untouched.


## Ashram data audit — 21 December 2026
- Fixed 12 public Rishikesh Swarg Dham records not appearing because their source venue label was not mapped to the existing Rishikesh location. They now resolve to "Ved Niketan Rishikesh".
- Validation: all 586 public approved/pushed Ashram records now map to a registered location; no duplicate Ashram event IDs; no duplicate regular course IDs; root/website HTML and service-worker copies identical.
- Data exception requiring source verification: event 5442 has start `2027-01-29 06:00` and end `2027-01-03 17:00` (end precedes start). Not changed because intended end date cannot be safely inferred.
- 224 records have no structured teacher and no "with" phrase in the title; these require cautious name extraction or source data, not blind inference. 18 records lack contact details (mostly Kailash Ashram listings); registration links are present.


## Conservative teacher inference — 21 December 2026
- Added exact full-name matching against the regular-course teacher catalogue for Ashram titles that omit "with" and have blank structured teacher fields.
- Verified four previously missed title-only cases: Supriya Khule (4085), Manoj Rao (4086; title typo "Wirth"), Sunil Gambhir (4849), and Prashant Rajore (3775; title typo "ith").
- This is deliberately conservative: requires an exact multi-word canonical teacher name and does not infer from a common single surname.
- HTML copies synchronized; cache v77. Production untouched.


## Ashram feed consolidation update — 26 December 2026

This section supersedes older Ashram-exclusion and multi-request VVMVP notes above for the separate Ashram dataset work. The regular course pipeline and production remain untouched.

- A single fetch of the Bangalore VVMVP page supplies the shared embedded feed. The standalone validation received 533 event records across 30 portal Ashram entries; those counts include past/closed-date records and are not the map's upcoming-course count.
- The scraper now accepts the feed's event collection as either an array or keyed object, checks event IDs, and partitions events by VVMVP Ashram ID.
- Public records with statuses approved, published, active, and pushed_to_gws are eligible, subject to the existing upcoming-start-date rule. The VVMVP enabled field is not used as a filter.
- Output Ashram names come from the curated registry, so metadata naming differences do not create inconsistent labels. Vasad now uses its VVMVP Ashram URL.
- Bengal and Amravati remain in the registry for reference but are marked inactive for indexing. Dharamshala, Siliguri and Itanagar continue using their source-specific adapters.
- A successful VVMVP refresh replaces each curated VVMVP Ashram partition from the validated shared snapshot. This prevents old events absent from the current feed from lingering. Non-VVMVP adapter records remain independently managed.
- The workflow still writes only the separate Ashram dataset and its website copy. Do not merge this dataset into the regular course feed until every curated Ashram source and the output have been reviewed.
- A live workflow refresh and staging verification are still pending; no production files were changed.

### Ashram source audit findings — 26 December 2026
- The captured VVMVP payload is structurally valid: 533 events, 30 Ashram metadata entries, 533 unique IDs, every event has an ID/Ashram ID/name/start/end/status/visibility, and every event is public.
- The source has duplicate metadata for the Kollam slug (IDs 16 and 27). The event-bearing partition is ID 16 with 6 events; the scraper now chooses a duplicate by feed event count before using retained records as a tie-breaker.
- Event 5442 at Diphu has start 29 January 2027 and end 3 January 2027. The scraper now skips invalid ranges and exposes the skipped count in per-Ashram status.
- Six Kollam events have no source link token. The generated numeric /events/{id}/ route is not yet independently checked; confirm those links during the Ashram-only run.

### Fail-closed live feed check — 26 December 2026
- The first automatic Ashram workflow run on the edited scraper received only 5 VVMVP events, covering Bangalore alone (1 of 21 active VVMVP Ashrams). It incorrectly reported empty partitions as success and reduced the separate snapshot from 587 to 27 records.
- Restored both root and website Ashram snapshots to the prior 587-record copy supplied in Library.
- Added a fail-closed completeness gate: a 5-event/1-Ashram response now stops before any dataset write. The subsequent workflow failed at this gate, so it did not commit data.
- The page can contain more than one embedded event-list object; the scraper now scans all of them and chooses the largest valid one. This newest extraction path still needs a live workflow result proving it sees the 533-record feed.
- Do not merge the Ashram snapshot into the regular map until the live fetch returns the complete shared feed and adapter/link audits pass.

### REST fallback did not retrieve the full feed — 26 December 2026
- The newest Actions attempt also received 5 events covering only Bangalore after trying the page's advertised REST URL with its nonce. The fail-closed gate stopped the run; the restored 587-record root and website snapshots were unchanged.
- The local test's 533-record JSON remains the authoritative comparison sample, but its request method is still unknown. Do not call the scraper integration complete until that exact request is available and reproduced in Actions.

## Unified map feed and India-side Ashram refresh — 26 December 2026 (latest handover)

Supersedes the earlier unresolved VVMVP/587-record notes. Only the optimization branch of TejasSamel/aol-course-map-new was changed. Production was not touched.

- Tejas's Mac on an Indian connection fetched the full 533-event/30-entry VVMVP shared payload; the hosted Actions runner had received just five international-facing records with the same extraction approach. This is consistent with geographic programme visibility, not a Python parsing defect. The Mac's actual `scrape_ashram_programs.py --all` output refreshed 22 Ashrams and retained previous data for 2 failed adapters: Siliguri (Manonmani) and Itanagar (Arunachal). Total: 553 Ashram records, of which 184 Bangalore, 143 Pune, 39 Vasad, 23 Rishikesh, 12 Ved Niketan, and 19 Kailash. Bengal/Amravati remain excluded. Invalid VVMVP event 5442 belongs to Moodadi (ID 18), not Diphu; six Kollam fallback URLs still need verification. The three preserved Siliguri/Itanagar records lack verified registration URLs.
- Mac refresh setup is already installed at ~/Desktop/VVMVP-Test: refresh_ashrams.sh, compiled network_monitor, user LaunchAgent com.coursefinder.ashramrefresh, 72-hour interval since last successful upload, network-aware, no forced wake. The monitor was observed running; manual Mac push 7fe4017 successfully uploaded both 553-record snapshots with registration_count removed. First unattended refresh is not yet observed. Old GitHub Ashram indexing workflow was disabled; do not re-enable it.
- Two independent sources now merge with build_combined_map_data.py into website/course_map_data.json. Regular snapshot stays at website/courses_for_map_final.json; root ashram_programs.json and curated root ashrams.json are the Ashram inputs. Validated public records use canonical campus labels (existing Ved Niketan Rishikesh UI identity retained, with Swarg Dham's correct VVMVP URL). Inactive campuses are excluded. Public Ashram fields are whitelisted; registration_count is not included.
- Update AOL Course Map workflow on optimization builds the unified feed after regular manual refresh or a push of Ashram/registry/input files. On Mac push it only merges current snapshots, does not run regular collection or VVMVP collection. It rebuilds against latest branch state before publishing, retries non-fast-forward races, and commits regular + combined data together. First push-trigger run #22 (51921351666) succeeded. Default branch is main; GitHub schedule runs on the default branch only, so this branch's regular scheduled automation must be revisited at promotion. Main was left unchanged.
- Published combined bundle: 6,162 regular + 553 Ashram = 6,715 input records. All 6,162 regular rows preserved exactly, 553 unique Ashram identities retained. Existing deployed UI's Sri Sri University exclusion remains (552 Ashram records eligible for map); India and category filters remain in place. No data or search logic was intentionally broadened.
- Deployed website/index.html and website/service-worker.js now use one course-data request, course_map_data.json. The independent India boundary GeoJSON, map tiles and app shell assets still load separately. Cache v82. The older root frontend is not the deployed website copy and was not changed.
- Live optimization preview coursefinder2.pages.dev verified: served HTML has exactly one course-data fetch, console retained 6,149 regular and 552 Ashram records after India filtering, Bangalore Ashram 184 courses, Rishikesh Ashram 23 + Ved Niketan 12 = 35, Vasad Ashram 39. Existing category filtering explains why the visible map count is lower than 6,715 raw input records.

## Siliguri, Itanagar and Kollam validation — 26 December 2026 (latest)
- Manonmani changed its campus programme cards: section#programs article.pc has explicit data-start/data-end fields and links to official art-of-living event pages on another domain. The old same-host restriction rejected valid CTAs. The new adapter reads only campus cards, verifies official detail-page JSON-LD event dates, offline attendance, scheduled status and Siliguri Ashram venue, and uses the page's exact registration URL. Live two courses: AMP 7–10 Jan 2027 (event 1084241) and AMP 11–14 Feb 2027 (1085576), both Amit Dhanuka, English/Hindi, INR 3500 on official details. Both registration pages returned HTTP 200. Replaced the earlier Jan manual duplicate, added Feb course; retained exact source dates with no invented course times.
- Excluded the separate city listing, yoga conclave and flexible Winter Wellness Retreat availability card (5/7/10-day stays with different arrival batches, not one 47-day course). If the user wants wellness batches individually, model them separately after confirming scope and dates.
- Arunachal's ASP.NET repeater exposes separate title, actual venue, dates, instructor, time and organizer address fields. The old text-block parser failed; the repeated Jollang office address must not assign off-campus programmes to the Ashram. Live listing has six cards: four online and two non-campus (Tezu and Naharlagun). Itanagar has zero new scheduled on-campus programmes; preserved the previously verified Dec 24–27 AMP while ongoing, which expires on the next successful refresh. Removed the Jan 3–6 Naharlagun HP from the Ashram feed because it is not located on campus. No static per-event register URL is advertised for the ASP.NET POST button; use official campus listing details rather than inventing links.
- Independent `--ashram "Siliguri Ashram" --ashram "Itanagar Ashram"` refresh no longer contacts VVMVP. Full Mac refresh still runs the VVMVP completeness gate. Real live targeted run: 2 successful adapters, 0 failures, 553 total records. All 550 other records unchanged; counts Siliguri 2, Itanagar 1 ongoing, Bangalore 184, Pune 143, Kollam 6. Successful 22 Mac-partition statuses plus 2 targeted successes = 24 active statuses successful.
- Verified all six previously provisional Kollam numeric URLs: /events/{id}/ returned HTTP 200, embedded vvmvp_init event matched IDs 5345, 4862, 5437, 5107, 4890, 5020, ashram ID 16, approved/public, title and dates; registration shortcut and rates were present. No booking attempted. Existing URLs were already correct, so no data changes to Kollam.
- Commit b6aa005 repaired adapters; root and website Ashram snapshots updated; combined workflow #23 (51922640615) passed and GitHub bundle was verified: 6,162 regular + 553 Ashram = 6,715 input records. Only optimization modified; production/main untouched.

### Daily schedule readiness and data safeguards — 26 December 2026
- Branch scope: only optimization in TejasSamel/aol-course-map-new. Original production repo/deployment and main branch untouched. GitHub repository default still main; daily cron 02:30 UTC / 08:00 IST on optimization is NOT active until default branch is safely switched. Verify Cloudflare Pages coursefinder2 repository and configured deployment branch (not coursefinder production) before changing GitHub default; authenticated settings access pending.
- Regular fetch remains on GitHub scheduled/manual operation; Mac 72-hour network-aware refresh remains unchanged and uploads Ashram source; push-triggered workflow only combines snapshots. One website/course_map_data.json remains the frontend map-data input.
- 6,162 regular and 553 Ashram raw source rows audited. Of regular rows, 6 had inverted dates (one also ended before today), 3 other expired; no matching cross-source official registration event IDs. Combined publication 6,153 regular + 553 Ashram = 6,706 current valid records on Dec 26. Retain raw snapshots. Frontend also filters dates at load using India calendar day, including cached data; ongoing end day inclusive. Reload after midnight.
- Regular refresh now refuses empty or >50% shrinkage versus previous trusted public regular snapshot. Duplicate nonzero regular id/sao_id aborts publication. Exact matching official registration event ID across sources favors the Ashram row; no fuzzy dedup, course_id=0 is not a unique identity. Existing retry/page completeness checks, concurrency, non-force publication retries and atomic combined write retained.
- Local checks: real snapshot, future/ongoing/expired, inverted dates, Itanagar expiry, synthetic exact cross-source duplicate, duplicate regular identity rejection, frontend script parse/date tests, 100->100/50/49/0 shrink guard. Workflow #24 (51923584736) passed on push, published combined counts above; full regular-fetch manual/scheduled test still pending.

### Ashram special programme search — 26 December 2026
- Investigated Experiential Wisdom With Gurudev (Bangalore, 30 Jan–1 Feb 2027). Already present in raw Ashram source and combined JSON: approved/public VVMVP event 5370; official event link https://programs.vvmvp.org/events/5370/. Gurudev's official announcement also advertises https://aolic.org/EW. No manual data insertion, link override, or source refresh needed.
- Root cause: generic "Ashram Programme" fallback label discarded source programme identity; search catalogue explicitly skipped Ashram specials; default All selection accepted them only with campus/location qualifiers. Fixed frontend source-type fallback, unique special title/type terms and All/teacher search visibility, while preserving focused filter selection and regular-course whitelist.
- Audit of 553 Ashram rows: 45 titles previously unclassified; 38 real rows now mapped to existing categories (26 Intuition children/teens/junior/II, 9 VTP, 2 AMP, 1 HP), 6 real special programmes searchable under source-derived names (Experiential Wisdom, Guru Puja, Home Grown Home Cooked, Know your Teens type); one literal test placeholder (ID 2778) suppressed on frontend only, source retained. Existing SSU exclusion unchanged. 551 frontend Ashram rows before geo/date filters, 553 source rows unchanged. Regular classification unchanged.
- Parse explicit dates before teacher matching; full month date (30 January) now wins over month-only parser. Strip parenthetical title metadata before splitting inferred teacher names. Tested real combined snapshot and three regression suites `node --test tests/ashram_search.test.cjs`; all passed. Commit 7414f14 (frontend), 95d9d09 (regression tests). Mac 72h / daily regular schedule / combined JSON architecture untouched. Optimization only.


### Comprehensive search QA — 26 December 2026 (optimization)
- Snapshot: combined JSON contained 6,326 records (5,773 regular + 553 Ashram); actual frontend boundary, venue, expiry and presentation checks yielded 5,686 searchable programmes before cross-source deduplication. Exact VVMVP event IDs 4260, 4562 and 5032 occurred in both feeds; prefer the eligible Ashram record, leaving 5,683 searchable programmes on this snapshot. JSON and fetching pipelines unchanged.
- Full inventory (before removing those three copies): 3,504 indexed teacher names (zero omissions), 1,269 indexed cities (two raw-label discrepancies), 23 populated campuses and all 15 classified regular categories (zero omissions). Five Pune-labelled records are outside the intentional 25 km radius; the sixth, Rishikesh, was duplicate event 4260. No radius or coordinates changed. After deduplication the catalogue has 1,267 city labels; all 12 regression tests passed with the final HTML, including all 55 data-indexed course terms and special labels in this snapshot.
- Search fixes: exact city takes precedence over fuzzy prefixes and teacher surnames, canonical city aliases, exact full teacher names before course keywords, normalized teacher spacing/honorifics and aliases, All includes all classified courses without adding dropdown choices, invalid calendar dates return no results, specific named date ranges supported, India calendar day, fixed Holi and voice regex escaping. Voice text normalization tested but actual microphone/audio recognition not exercised.
- Browser verified Experiential Wisdom 30 Jan–1 Feb 2027 (VVMVP 5370), Raipur 28, Baroda/Vadodara 90 each, Utkarsh Gupta 2, impossible date 0, Rishikesh umbrella 35 (23 + 12) on deployed optimization HTML before duplicate suppression. Dataset/date-dependent counts are diagnostics.
- Only TejasSamel/aol-course-map-new optimization; original production, single combined JSON, regular fetch schedule, Mac 72-hour process and visible UI layout unchanged. Search changes 532c65f, 69416a8; test files added/updated; isolated search-regression GitHub Actions workflow a4c35ad.

- Follow-up: 461 distinctive full Ashram titles (four or more normalized words, excluding general indexed aliases) tested automatically. Fixed exact title recognition including Rishikesh Special Winter Fiesta Youth AMP (event 4562); all 13 regression tests pass. Commits 0fd7860 and fcff5cf. Final deduplicated deployment showed 5,683 programmes; the six targeted browser searches were repeated successfully after deduplication. Initial GitHub regression workflow run 51932878074 succeeded. Combined JSON remained byte-identical.


### 26 Dec 2026 — Nationwide geographical audit
Screened all 5,780 regular source records (5,773 public) and 553 Ashram programmes. The public combined total remains 6,326. 58 regular courses had independently corroborated severe/location discrepancies and were corrected, with evidence in location_audit_verified.json. Includes 0HL21645 (Sonarpur, West Bengal; conflicting Musiri address text retained) and IP23798 (Dahisar East, Mumbai). No Ashram coordinate changes. The initial 396 >50 km PIN-reference discrepancies reduced to 339; 35 possible wrong-state, 179 missing PIN reference, 6 invalid coordinates remain diagnostic, not verified errors. PIN centroid quality and historical state boundary limitations prevent blanket relocation.


### 26 Dec 2026 — Visual map interface refinement
Optimization preview now uses one floating control dock with title, live count, unified search/filter, full-width Near Me and Ashram toggle buttons, and consistent accessible focus states. The map remains the dominant visual, with quieter tiles, category colours preserved and refined cluster/regular popup styling. Narrow screens start at zoom 4 for national framing; searches reserve room for the bottom dock. The data, search logic and automation are unchanged. Existing 13 search tests and two layout-contract tests pass locally.


### 26 Dec 2026 — Voice listening sunrise
Approved compact half-sun implemented above the independent floating capsules: stationary 38×19px golden semicircle, seven 10px rays travelling radially outward with a three-second opacity cycle, raw interim speech displayed separately. Only visible during recognition; stop, timeout, errors and engine end hide it. Reduced motion supported. Twenty local search/layout/voice regression tests passed. Browser viewport regression added to the isolated search workflow; real microphone and physical-device verification remain distinct from simulated recognition.

GitHub CI: all 23 Node tests (including the three service-worker tests) passed; browser installation on Ubuntu 26.04 was unsupported by the pinned Playwright version. Search CI now pins Ubuntu 24.04 for browser compatibility.

Verification: GitHub Actions run 51984274874 passed all 23 Node regressions and real Chromium viewport checks at 1440×900, 390×844, 320×568 and 844×390 with simulated speech. Published coursefinder2.pages.dev browser inspection confirmed the overlay is hidden by default, seven rays, 3s animation duration and 5,683 visible programmes at 1363×936. Real microphone/physical-device verification remains pending. Original production was not modified.


### 26 Dec 2026 — Orange clusters, programme detail card and Kailash source consistency
Restored the original #ffd54f → #ff9f43 orange gradient on all cluster sizes; regular popup uses a clear date/time panel, aligned details, highlighted contribution and preserved rounded registration/contact/share actions. Empty-result recommendations now stay local or nearby; no country-wide or clear-all buttons, and no suggestion heading when there is no suitable alternative. Kailash remains Linktree-only: audited 23 regular entries at the verified VVKI venue, including 17 exact cross-feed event IDs and six not on Linktree. All 19 approved Linktree programmes retained; regular entries at that campus removed from presentation only, including the six unlisted batches. Exact ID match preserves full teacher names from the corresponding regular event. Genuine nearby town programmes are not suppressed. Snapshot public count 5,660 (previously 5,683); Bawa March programme appears once at the campus. Local 22 regression tests pass; browser CI extends existing viewport checks. No changes to fetch, Mac refresh, combined JSON, or original production.

Live verification: coursefinder2.pages.dev displayed 5,660 programmes and Bawa search returned 8, with exactly one Dharamshala campus item (11–14 March, event 1070078). Randeep Wala opened the exact Rajkot K87865 card; all three buttons visible and content fit without scrolling on desktop. Unknown query showed no nationwide alternatives. Fixed a missing empty-results hint element caught during deployment and increased responsive regular popup height with a sticky action row. App shell cache v88; no data pipeline changes.

Final GitHub Actions run 51985686420: 25/25 Node regressions passed, plus real Chromium viewport checks at 1440×900, 390×844, 320×568 and 844×390 (regular popup, actions, empty results, voice feedback and Kailash source consistency). Deployed HTML matched the verified frontend exactly. Original production untouched.


### Kailash Ashram supplemental batches — 26 Dec 2026
User approved including regular-feed programmes at the exact verified VVKI campus venue that are not yet listed on Linktree. Exact matching event IDs still prefer the Linktree record; regular teacher names enrich matches. Verified unmatched regular event IDs/HTTPS registration URLs are grouped at the registry campus coordinates and retain their own registration links. Accommodation links not independently verified point to the official Linktree rather than inventing direct links. Future Linktree matching automatically suppresses the supplemental copy. Snapshot: 19 Linktree + 6 additional May 2027 courses = 25 Kailash programmes; total 5,666; Bawa still 8 nationwide and one campus event. Tests cover replacement by a later Linktree entry, same-event deduplication, correct direct registration, no mutation and nearby local courses. 22 local Node tests passed. No fetch or data pipeline changes, original production untouched.

### Kailash accommodation links — 26 Dec 2026
All six supplemental campus event IDs (1083235, 1085305, 1085307, 1083238, 1086435, 1086398) were checked against their VVKI accommodation endpoints: HTTP 200 with distinct event-specific redirects to the VVKI Zoho form. Direct links now replace the Linktree fallback for these IDs only. Unverified IDs retain the fallback. No booking or payment submitted. App shell cache v91. GitHub Actions run 51986306328 passed all 25 Node tests and the first three browser viewports, but timed out waiting for speech recognition initialization on the fourth viewport; browser-test reliability remains a separate issue.

### Shared Ashram popup styling — 26 Dec 2026
Refined the shared programme-panel CSS with a lighter ivory header, existing campus photography faded into the header, a saffron count capsule, teal dates and register actions, white outlined accommodation capsules, and compact course-colour side accents. Retained mobile single-column cards and 44px actions, course grouping, search, all dates and source links. App shell cache v92. No pipeline, map marker or production changes.

### Regular course invitation design — 26 Dec 2026
Regular map popups now feature a lightweight CSS sunrise illustration (no downloaded assets), warm cream header with city/PIN and code, soft teal date panel, readable venue block, full-width registration capsule and paired call/WhatsApp capsules. All underlying course information, links, map logic and data pipelines retained; app shell cache v93. JavaScript syntax checked. Visual review pending.

### Compact Ashram popup header — 26 Dec 2026
All Ashram programme panels now use a centered name-only header, approximately 52–54px high for a single-line title. Removed location, count and cover photo from the popup header; count remains on campus markers. Course cards, month groups and actions unchanged. App shell v94; syntax checked.

### Popup typography refinement — 26 Dec 2026
Kept the approved regular-course sunrise header and refined regular/Ashram popup typography using platform-native system UI fonts and lighter weights. Regular popup now uses a compact date range with raw dates retained in the tooltip, clearer teacher-first details, subtler time and venue styling, balanced capsule actions. No new assets or font requests, app shell v95; limited syntax and sample checks only.
