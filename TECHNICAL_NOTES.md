# Course Finder — Technical Notes

## Repository and branch

- Repository: `TejasSamel/aol-course-map-new`
- Active development branch: `optimization`
- Production must remain untouched unless the user explicitly approves a production change.

## Data pipeline

The workflow in `.github/workflows/update-map.yml` currently runs these steps:

1. Checkout repository.
2. Set up Python 3.11 and install `requirements.txt`.
3. Run `fetch_all_india_hp.py`.
4. Run `prepare_map_ready_courses.py`.
5. Run `merge_manual_locations.py`.
6. Run `build_public_map_data.py`.
7. Copy website assets into `website/`.
8. Count public courses and commit updated website data.

The workflow is configured for manual dispatch and has write permission to repository contents. Do not dispatch it casually: it fetches data and can commit changes.

## Important files

| File | Role |
| --- | --- |
| `fetch_all_india_hp.py` | Fetches in-person program/course data. |
| `prepare_map_ready_courses.py` | Cleans source fields, prepares coordinates, labels and intermediate map data. |
| `merge_manual_locations.py` | Applies manual coordinate overrides by `course_id`. |
| `manual_location_fixes.csv` | Human-reviewed coordinate overrides. |
| `build_public_map_data.py` | Selects frontend fields and builds minimized public JSON. |
| `website/courses_for_map_final.json` | Public map data consumed by the website. |
| `index.html` | Main website source in repository root. |
| `website/index.html` | Website copy used for the public/staging folder. |
| `ashrams.json` | Separate Ashram-related source/reference data. |
| `.github/workflows/update-map.yml` | Manual data-refresh/build workflow. |

## Ashram handling — current exclusion policy

- Ashram-hosted courses are excluded from all active Course Finder data for now.
- `ashram_filter.py` is the shared detector used by the fetch, preparation, manual-location merge and public-data build scripts.
- `fetch_all_india_hp.py` excludes Ashram courses before saving either the normalized offline CSV/JSON or the raw downloaded-course CSV. It separately counts all downloaded API rows so completeness checks still compare against the website's reported total.
- `prepare_map_ready_courses.py` and `merge_manual_locations.py` filter again as safeguards against stale or manually supplied intermediate files.
- `build_public_map_data.py` filters again before writing the website JSON.
- Both frontend copies retain a defensive venue check and build the course dropdown dynamically from the filtered course dataset. Do not hardcode course options.
- The detector checks the first address segment, first address-short segment and center name; it recognizes International Centre/Center campuses and Ashram venue names while avoiding proximity/locality wording such as “near an Ashram”, “Ashram Road” and “Ashram Chowk”.
- Any original source retained for future restoration must be kept separately and must not feed the active Course Finder pipeline.
- The checked-in public JSON is still a previously generated snapshot until the updated data workflow is run. Do not claim staging has been cleaned until the regenerated JSON is verified.
- Revisit detector edge cases before the future Ashram phase.
## Coordinate handling

- The preparation script converts API coordinate order into `map_latitude` and `map_longitude`.
- It initializes `final_map_latitude` / `final_map_longitude` from API coordinates.
- Manual overrides are keyed by `course_id` in `merge_manual_locations.py`.
- The pincode review script compares course coordinates with pincode reference coordinates using Haversine distance. Pincode-centre distance is a screening signal, not proof that a course marker is wrong.
- Verify an address and venue before adding a manual coordinate fix.

## Public data minimisation

- `build_public_map_data.py` defines `PUBLIC_FIELDS` for fields needed by the current frontend.
- Email, internal notes, raw metadata and pre-rendered popup HTML are intentionally excluded from the public output.
- Keep this allowlist deliberate: only add fields after confirming the frontend needs them.

## Frontend

### Multi-course selector (17 December 2026)

- The course selector is a custom checkbox dropdown, not a native single-select element.
- `selectedCourseTitles` is a Set of exact course-title strings.
- `renderMarkers()` includes a course when no titles are selected or its title is in the Set (OR semantics across selected titles).
- The City search is applied in addition to the selected-title filter.
- `populateCourseFilter()` builds options dynamically from the active, Ashram-filtered `allCourses` dataset.
- The dropdown exposes a course-only Clear action; the existing full reset clears both City and course filters.
- Root and `website/` HTML copies must remain identical. Verify desktop/mobile browser behaviour before calling this complete.

## Frontend

### India focus mask (17 December 2026)

- `india-boundary-simplified.geojson` is loaded by both website copies. It contains 36 state/UT features; `turf.union(turf.featureCollection(...))` dissolves them into a national outline so state boundaries do not create seams.
- The map initially opens centered on India at zoom 5. Do not add an India-only `maxBounds`: the map must allow panning to neighbouring countries so the outside-India blur is visible. Tile minimum zoom is 3.
- `updateIndiaFocusMask()` projects the dissolved boundary into container pixels and applies an SVG mask to a viewport-sized backdrop-filter overlay. It refreshes on `moveend`, `zoomend` and `resize`; verify alignment during/after pan and zoom in a real browser.
- `indiaBoundaryLayer` draws the national outline above the blurred surroundings. Verify the full northern outline, including Ladakh, on staging.
- Keep root and `website/` HTML and boundary GeoJSON copies synchronized.

- The inspected website uses Leaflet and marker clustering.
- Course marker colours are generated consistently from course type keys.
- A collapsible legend displays the most common course types.
- The website includes search, course popups and action links; verify these after frontend changes.
- Keep the interface practical and readable on mobile. Avoid adding decorative complexity that makes course discovery harder.

## Safe change procedure

1. Confirm the active branch is `optimization`.
2. Read the target file and its current implementation before editing.
3. Make the smallest change that meets the request.
4. Preserve source/master records and manual corrections.
5. Run relevant checks and inspect generated outputs.
6. Verify staging behaviour.
7. Record the change and validation in `CHANGELOG.md`.
8. Update `PROJECT_STATUS.md` and `TODO.md`.
9. Do not merge/deploy to production without explicit user approval.


## Current implementation corrections — 2026-12-17

These notes supersede older conflicting statements in this file:
- Outside-India blur/mask overlay is currently removed. Do not restore it unless requested.
- India national outline remains visible in thin orange: `#f28c28`, weight `1.5`, opacity `0.95`, fill opacity `0`. Ladakh is included in the boundary geometry.
- The Course colours legend has been removed from markup, CSS and JavaScript. Do not assume a legend is present.
- Course category colours are now assigned by the fixed `COURSE_CATEGORY_COLORS` map in `index.html`, shared by root and `website/` copies. The same category colour is used for filter swatches and map markers. There is a hash-based fallback for unclassified course types.
- The City search and Select Courses controls have soft white-blue gradients, rounded corners and subtle shadows.
- Permanent course labels, marker clusters, popups and multi-select filters remain required.
- Latest public data build reported 6,900 records; the UI selectable count is 6,250 because it counts only courses with a recognised presentation. Investigate the difference before changing the counter.
- Latest build reported zero Ashram courses excluded. This is an audit item, not proof that the exclusion requirement is satisfied.
- Workflow schedule is daily at 08:00 IST (`30 2 * * *` UTC), with manual dispatch, concurrency control and rebase-before-push.
- Latest known frontend commit: `c116385e3251982a1d50de835e51a655bd4efb41`. Latest data commit: `146fba9714924738daf05af9ac5580defb73145b`.

## Separate Ashram event index (18 December 2026)

- Official source pages embed `var vvmvp_event_list = {...}` in HTML. The object includes `events`, `ashrams`, `programs` and `languages`; events are joined to Ashrams by `ashram_id`.
- `scrape_ashram_programs.py` parses the JSON-compatible object with balanced-brace scanning (so braces inside quoted descriptions do not terminate extraction).
- Output is `ashram_programs.json`, deliberately separate from all active Course Finder inputs and `website/courses_for_map_final.json`.
- Stable identity is `{ashram_id}:{event_id}`. Do not deduplicate across Ashrams. Within one Ashram, duplicate event IDs are ignored; otherwise separate batches are retained.
- Default pilot scope is Bangalore, Pune and Rishikesh. `--all` selects registry entries whose source URL is on `programs.vvmvp.org`; non-platform registry URLs are explicitly skipped.
- Only future, public, approved/published/active events are indexed by default. `--include-past` is a diagnostic option.
- Each Ashram is fetched and replaced independently. If parsing, network access or Ashram ID matching fails, its previous records remain and status becomes `failed_preserved_previous`.
- Event timestamps from the source are interpreted in Asia/Kolkata. Do not infer registration availability from the `enabled` flag.
- Dedicated manual workflow: `.github/workflows/index-ashram-programs.yml`. It writes only the separate dataset on `optimization`; never run the regular course refresh for this task.
- Current limitation: the live workflow has not yet been executed. Confirm event counts against each Ashram page and investigate any pagination/partial-list behaviour before scaling to all supported Ashrams.



## Map loading performance notes — 19 December 2026
- Current regular course payload is approximately 5.74 MB uncompressed JSON; Ashram programme JSON is approximately 0.49 MB and the simplified India boundary GeoJSON is approximately 0.46 MB. These are observed repository text sizes, not measured wire-transfer sizes (Cloudflare may compress them).
- Course popup HTML is now supplied to Leaflet as a callback, so it is generated only when a marker popup opens instead of during initial marker construction.
- Service-worker install precaches only the app shell and small Ashram registry. Large course, Ashram-event and boundary datasets use stale-while-revalidate. A warm visit can render from the local cache while refreshing data in the background; a cold visit still downloads required data.
- Both frontend copies and both service-worker copies must remain synchronized. Current cache name: `aol-course-map-v25`.
- Remaining major costs are the Turf.js CDN payload, boundary dissolve and point-in-polygon filtering, full-record JSON parse, synchronous search-index preparation and creation of all marker objects/popups. Optimise these in measured, isolated steps; preserve the India boundary rule, complete search coverage, all source records and exact coordinates.
- Do not claim a measured speedup until first-load and repeat-load timings have been captured on the optimization preview across desktop and mobile.


## Kailash Ashram Linktree adapter — 2026-12-19
- `scrape_ashram_programs.py` now has a dedicated Linktree adapter for the `Kailash Ashram` registry entry. It uses BeautifulSoup to associate programme headings with the following `Program Registration` anchor, and deliberately ignores the separate accommodation anchor.
- Yearless Linktree ranges are assigned to the next plausible calendar occurrence; ranges crossing December/January roll the end date into the following year. Past events are omitted.
- Linktree records use `record_id` values prefixed with `linktree:kailashashram:` and are merged into the separate Ashram dataset. A successful run replaces only this adapter's records; failures preserve the prior snapshot.
- The index workflow is scheduled daily at 02:30 UTC (08:00 IST) and manually supports `--all`. It does not run the regular course refresh.
- First live run extracted 20 upcoming programme records. The job had 18 unrelated VVMVP source failures and did not commit the output; the scraper now returns success when at least one source refreshes, allowing valid updates to be committed while preserving failed sources. Verify the rerun output and staging before treating the feed as complete.


## Shared VVMVP feed and Ashram identity — 2026-12-26

This section supersedes the earlier note that treated the embedded feed as potentially partial and fetched/updated each VVMVP Ashram independently.

- Fetch https://programs.vvmvp.org/ashrams/bangalore/ once per scraper run. Its embedded vvmvp_event_list contains the shared portal event collection and the Ashram metadata.
- Normalize events whether the source encodes it as an array or an object keyed by event ID. Reject malformed or duplicate IDs before changing any partition.
- Join each curated VVMVP registry entry to portal metadata by the slug in its official programs_url; partition by the matched portal ashram_id.
- Use the curated ashrams.json name for every VVMVP output record. Do not use source display-name variations as canonical labels.
- Treat public events in approved, published, active or pushed-to-GWS status as eligible, then apply the upcoming-start filter. Do not filter by the portal's enabled field.
- On successful parse, replace that Ashram's VVMVP records from the current snapshot, including replacing with an empty current partition. A failed fetch/parse keeps previous records.
- Vasad's official VVMVP URL is /ashrams/vasad/; it does not use Ekam. Bengal and Amravati are excluded from indexing using active_for_index: false. Existing Linktree, Manonmani and Arunachal adapters remain separate.
- This remains a separate Ashram dataset. It is not yet an input to build_public_map_data.py or the regular course workflow. Confirm live counts and map fields before joining it to the final map payload.

### Source consistency checks — 2026-12-26
- The captured payload has 533 unique event IDs, 30 metadata entries, no missing event identity/title/date/status/visibility fields, and all 533 records carry public visibility.
- The portal has duplicate metadata for slug kollam: ID 16 carries the 6 listed events, while ID 27 carries none. Resolve duplicate slugs by current feed event count first, then previous record count; still fail when both signals tie.
- Skip public eligible events with missing or inverted date ranges and record the count in the Ashram status. Current captured event 5442 at Diphu is malformed (2027-01-29 start; 2027-01-03 end).
- Six Kollam records have an empty source link token. The current numeric event URL fallback remains provisional until checked against the live destination.

### Fail-closed handling of a short VVMVP response — 2026-12-26
- One GitHub Actions run parsed only 5 events from the Bangalore HTML and covered 1/21 active curated VVMVP Ashrams. That response was not a complete shared snapshot; the run replaced prior partitions and produced 27 total records.
- Root and website JSON snapshots were restored from the user's prior 587-record Library copy.
- The scraper now aborts before writes unless the shared feed has at least 20 events and covers at least half of active VVMVP Ashram slugs. This is a safety floor, not proof that the feed is complete.
- Scan every vvmvp_event_list declaration in the fetched HTML and select the largest structurally valid payload. Verify the next Actions run returns the known 533-event payload before treating VVMVP refresh as working.

### Full-feed request still unresolved — 2026-12-26
- The page-plus-advertised-REST fallback still returned only the 5-event subset in GitHub Actions. The completeness gate failed before writing either dataset.
- The 533-record sample was supplied as JSON, without the request code that retrieved it. Reuse that exact URL/method/headers/query from the user's test script when available; avoid further endpoint guessing.
- Current root and website snapshots are both restored to 587 records.

## One-request map data packaging — 26 December 2026

- build_combined_map_data.py reads website/courses_for_map_final.json (regular source, unchanged schema), root ashram_programs.json (Mac snapshot), and curated root ashrams.json. Emits compact website/course_map_data.json atomically with schema_version 1, counts, Ashram source timestamp, courses, ashram_programmes.records, and ashrams. Records remain distinct inside the same HTTP payload, and the frontend retains the existing normalized map/search pipeline. This avoids recreating the course classification and teacher extraction logic server-side.
- Validates nonempty source arrays, counts, identities, registry membership, coordinates, public eligibility and Ashram date order. Regular entries lacking course_id are legitimate when id or sao_id is present (622 current entries). Rejects malformed sources rather than replacing the current combined output with partial content. Only public Ashram fields needed by map are packaged. Curated registry resolves Vasad, Siliguri, Itanagar and Swarg Dham source URLs; retains Ved Niketan Rishikesh as public display identity to preserve search/marker layout. Existing Sri Sri University frontend exclusion remains.
- Workflow push trigger on optimization rebuilds only the bundle for changes to Ashram snapshot, registry, regular snapshot, builder or workflow. Manual regular refresh still fetches, prepares, fixes and minimizes regular courses, then recombines both snapshots. Concurrency + latest-head rebuild/retry avoids stale publication when Mac pushes during a regular refresh. No hosted VVMVP fetch.
- GitHub scheduled events execute on default branch main; optimization's workflow_dispatch and push triggers work independently. Do not claim an independently scheduled daily optimization refresh without addressing this limitation during promotion.
- Website cache v82 caches only combined data + boundary as datasets; no separate registry precache. Existing stale-while-revalidate policy retained. Root UI copy is older and not deployed; only website frontend changed.
- Verified run #22 published 6,715 records; browser verified live new fetch path and counts. Source records are not all visible courses because India filtering, existing course-category filters, and SSU exclusion still apply.

## Manonmani and Arunachal adapter repair — 26 December 2026
- Manonmani source scope is section#programs article.pc, not city course rows. Use explicit data-start/end attributes, follow the exact official art-of-living event detail URL, validate matching Event JSON-LD (offline, scheduled, venue contains Siliguri Ashram/Manonmani), extract performer/offer, and verify matching registration.php event_id from the page. No inferred registration URL or time. Exclude the flexible wellness retreat availability card and non-course conclave. Unknown course destination, broken markup or missing detail validation raises to preserve the previous partition.
- Arunachal source uses the ASP.NET MainContent_rptPrograms_ repeater field IDs: lblProgramName, Label1 actual venue, lblStartDate/lblEndDate, Label3 instructor, lblStartTime/lblEndTime, lblProgramType. Reject online and off-campus venues, not the common organizer address. Valid parsed zero campus courses is success; missing repeater/fields are failure. Published list uses POST registration buttons without static event URL. Preserve already running verified campus programmes until end; successful refresh replaces future/expired prior partition.
- Independent non-VVMVP targeted refresh bypasses shared VVMVP fetch; full Mac refresh retains completeness protection. Real HTTP and downloaded actual HTML tests passed: two Siliguri AMPs, four online and two off-campus Arunachal listings, one existing still-active Itanagar AMP preserved; expiration fixture confirms it is dropped after Dec 27. Combined builder validated new snapshot, 550 other source records unchanged.
- Verified six Kollam numerical event URLs directly against vvmvp_init identities, campus ID 16, dates, titles, public/approved state and login-to-register controls. No change to VVMVP extraction/URLs required.

### Regular daily schedule / combined publication audit — 26 December 2026
- GitHub scheduled workflows run on the repository default branch. Existing optimization cron is 30 2 * * * (08:00 IST), job restricted to optimization. Default main confirmed via GitHub metadata; do not enable a main bridge or edit production. Confirm coursefinder2 Pages deployment dependency and default branch switch, then manually dispatch full workflow from optimization and observe first schedule event; GitHub cron delivery is best effort and may be delayed.
- Source fetch retries individual pages and rejects incomplete totals. Workflow now copies trusted source to RUNNER_TEMP before fetch; compares nonempty arrays after minimized data build; rejects >50% shrink (heuristic, manually inspect legitimate large drops before adjusting). No failed run is allowed to commit a partial snapshot. Existing concurrency group serializes workflow; latest branch reset + three non-force push attempts prevent overwriting concurrent Mac updates. On guard failure use last good committed JSON and inspect Actions logs; manually dispatch again when source is healthy.
- Combined builder filters date ranges against India calendar day; invalid regular dates omitted, duplicate id/sao_id (excluding 0) rejects build. Exact HTTPS artofliving.online/registration.php event_id across sources can be deduped, retaining active Ashram version. Expired Ashram entries excluded only from combined output, validated raw source preserved. Frontend applies independent India-day date filter when loading cached/live combined bundle. A continuously open tab needs reload after midnight.
- Mac refresh remains as installed, only when connected and 72h since successful upload; first unattended execution not yet observed. No change to Mac files or credentials. Failure recovery retains last committed data; future scheduled/manual run retries regular refresh, Mac independently tries when eligible. Browser map always reads one course_map_data.json. No guarantee of successful daily fetch if the upstream service is unavailable or GitHub delays cron.

### Special Ashram titles — 26 December 2026
- Use known title classification first, then source type classification for Ashram rows only, including typed Intuition variants and VTP. For genuinely special types keep a source-derived label and date/teacher-free title stem in the search catalogue; skip ambiguous special alias collisions. Default All includes eligible Ashram specials regardless of whether a location was typed. Focused selection still applies, with existing explicit typed-course priority. No new dropdown categories and no regular classification changes.
- Dates parsed before teacher recognition; day+month prioritized over month-only. Strip title parentheses before splitting inferred teachers, preventing date fragments such as "9th January 2027)" entering teacher index. Literal test title excluded from frontend only; source JSON untouched. Regression tests: `node --test tests/ashram_search.test.cjs`.


### Comprehensive search QA — 26 December 2026 (optimization)
- Run `node --test tests/*test.cjs` from repository root. `node tests/search_inventory_audit.cjs` executes production parser, matcher and nearby selection for each current indexed teacher, city, campus and category; reports missing source-row associations (diagnostic, not an unconditional failure). Regression harness reads the combined JSON and published India boundary, uses independent polygon containment, production frontend classification/date/search code and real course coordinates. It does not run Leaflet DOM rendering or a microphone; browser smoke tests cover visible outcomes separately.
- `.github/workflows/search-regression.yml` runs the assertions on optimization search-code/test pushes; manual dispatch optionally runs the full inventory. No writes or fetching in the test job, no change to regular or Ashram scheduling. Tests derive counts from snapshot, not stale fixed programme counts.
- Deduplication is only for exact numeric VVMVP registration event IDs shared by eligible current Ashram and regular records; keep the Ashram row, do not deduplicate by title or generic registration link. It is presentation-side and does not mutate source JSON. All classified categories retain search visibility under All; focused dropdown behavior and visible list remain unchanged.
- Exact recognized city priority intentionally does not bypass named campus filters (Rishikesh umbrella retained) or existing Pune 25 km rule. Ambiguous bare place/teacher names default to exact place; use explicit teacher wording. Named date ranges use 'to'/'through'; invalid dates reject rather than rolling over. Holi relative rule remains specifically configured for 2027.

- Follow-up: 461 distinctive full Ashram titles (four or more normalized words, excluding general indexed aliases) tested automatically. Fixed exact title recognition including Rishikesh Special Winter Fiesta Youth AMP (event 4562); all 13 regression tests pass. Commits 0fd7860 and fcff5cf. Final deduplicated deployment showed 5,683 programmes; the six targeted browser searches were repeated successfully after deduplication. Initial GitHub regression workflow run 51932878074 succeeded. Combined JSON remained byte-identical.


### Geography validation (26 Dec 2026)
Run python -m unittest discover -s tests -p test_geography.py, python build_combined_map_data.py, then python validate_geography.py --report /tmp/geography-report.json. Diagnostic distances use Haversine against the nearest available coordinate for the exact PIN; the reference contains inaccurate and dispersed locality points. State aliases and legacy Andhra Pradesh/Telangana border are handled conservatively. Existing course-ID overrides are authoritative, last valid CSV row wins; recurring records use only exact normalized full source address + PIN, only when more than 15 km from verified locality, excluding conflicting source addresses. Combined builder writes the corrected regular snapshot and combined JSON using atomic file replacements; workflow runs tests and validation before committing both files. Ambiguous anomalies are advisory; invalid manual coordinates, missing Ashram registry, or inconsistent combined coordinates block publication. Evidence is locality-level unless explicitly venue-mapped. The original address/title/registration details remain unchanged.


The deployed browser initially displayed a stale Tamil Nadu marker after the corrected JSON was live. Service worker v83 uses network-first (HTTP revalidation) for course_map_data.json, falling back to the cached feed only if the online request fails. Other assets retain their previous strategy. Three Node regressions cover fresh data, offline/server fallback and cache-write failure.

### Responsive control dock (26 Dec 2026)
Presentation rules live at the end of website/index.html to supersede prior layout variants. Control IDs and handlers are preserved, including goToMyLocation and showAshramCourses; stats has a polite live-region. On <=600px use overview zoom 4; mobile result fit reserves bottom dock padding. Service worker v84 changes only cache version; course data remains network-first. The static layout contract is tested by tests/layout.test.cjs. No fetch, dataset, search parser, or Mac refresh changes.


### Voice listening sunrise (26 Dec 2026)
The absolutely positioned, pointer-events-none #voiceSun is independent of the search capsule and hidden by default. Seven rotated axes each contain a fixed 3×10px ray; voiceSunRise translates the rays 58px from within the stationary semicircle over 3s with opacity fading, no scaling. The visible transcript uses textContent and combines final hypotheses with current interim words; it never submits interim speech. Existing en-IN recognition, scoring, aliases, 2500ms silence and complete-query logic remain. The overlay hides on end, errors and stop, and reappears on successful engine restart. Reduced motion disables movement. Run node --test tests/*test.cjs; optional Playwright check tests/voice-sun.browser.cjs runs against a local website server using fake SpeechRecognition at 1440×900, 390×844, 320×568 and 844×390. Search CI only; no data or Mac schedule changes.

Browser CI uses ubuntu-24.04 for Playwright 1.56.1 compatibility (ubuntu-latest moved to 26.04). Run 51984274874 passed all 23 Node tests and all four viewport checks. Test recognition is simulated, so the checks do not claim physical microphone accuracy.


### 26 Dec 2026 — Orange clusters, programme detail card and Kailash source consistency
Restored the original #ffd54f → #ff9f43 orange gradient on all cluster sizes; regular popup uses a clear date/time panel, aligned details, highlighted contribution and preserved rounded registration/contact/share actions. Empty-result recommendations now stay local or nearby; no country-wide or clear-all buttons, and no suggestion heading when there is no suitable alternative. Kailash remains Linktree-only: audited 23 regular entries at the verified VVKI venue, including 17 exact cross-feed event IDs and six not on Linktree. All 19 approved Linktree programmes retained; regular entries at that campus removed from presentation only, including the six unlisted batches. Exact ID match preserves full teacher names from the corresponding regular event. Genuine nearby town programmes are not suppressed. Snapshot public count 5,660 (previously 5,683); Bawa March programme appears once at the campus. Local 22 regression tests pass; browser CI extends existing viewport checks. No changes to fetch, Mac refresh, combined JSON, or original production.

Live verification: coursefinder2.pages.dev displayed 5,660 programmes and Bawa search returned 8, with exactly one Dharamshala campus item (11–14 March, event 1070078). Randeep Wala opened the exact Rajkot K87865 card; all three buttons visible and content fit without scrolling on desktop. Unknown query showed no nationwide alternatives. Fixed a missing empty-results hint element caught during deployment and increased responsive regular popup height with a sticky action row. App shell cache v88; no data pipeline changes.


### Kailash Ashram supplemental batches — 26 Dec 2026
User approved including regular-feed programmes at the exact verified VVKI campus venue that are not yet listed on Linktree. Exact matching event IDs still prefer the Linktree record; regular teacher names enrich matches. Verified unmatched regular event IDs/HTTPS registration URLs are grouped at the registry campus coordinates and retain their own registration links. Accommodation links not independently verified point to the official Linktree rather than inventing direct links. Future Linktree matching automatically suppresses the supplemental copy. Snapshot: 19 Linktree + 6 additional May 2027 courses = 25 Kailash programmes; total 5,666; Bawa still 8 nationwide and one campus event. Tests cover replacement by a later Linktree entry, same-event deduplication, correct direct registration, no mutation and nearby local courses. 22 local Node tests passed. No fetch or data pipeline changes, original production untouched.
