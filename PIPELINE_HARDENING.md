# Pipeline hardening candidate — 26 December 2026

**Branch:** pipeline-hardening  
**Baseline and verified rollback:** backup/pre-pipeline-hardening-2026-12-26 (5c621c974af0748dbf2ed200376200472962f0af)

## Scope and safety

- No frontend, map, published JSON, registration URLs shown by the current frontend, service worker, Cloudflare configuration or existing publishing workflows are changed.
- The new audit is read-only. It inspects structure, dates, primary identities, possible duplicate fingerprints, registration URL format, coordinate validity, source status, and changes in campus totals (20% review threshold; zero losses flagged).
- A syntactically valid registration URL is not evidence that the destination is correct or currently open. Possible duplicate fingerprints are only review signals.
- The candidate workflow is restricted to the pipeline-hardening branch with read-only repository permission. It writes a separate temporary candidate dataset and uploads only audit reports. It never commits data or publishes it.
- Existing data anomalies are reported, not silently repaired. Existing live deployment must not be merged or triggered until the candidate is reviewed and the owner approves.

## Confirmed code defects

1. The indexer previously fetched the Bangalore VVMVP page once and reused its embedded event list for every campus. The most recent baseline run reported only Bangalore as successful. The candidate fetches each campus's own configured VVMVP page independently and retains saved events when a page fails or contains no valid new events. A campus response is not assumed complete. Explicit cancellation reconciliation remains a future requirement.
2. The Itanagar parser used literal backslash-n strings and doubly escaped regex expressions. The candidate parses real numbered text blocks, excludes online courses, and requires the actual venue (rather than the repeated administrative address) to identify Itanagar Ashram. General form-listing URLs are not claimed to be direct registrations. A no-results parse preserves the previous snapshot.
3. Vasad's registry points at the alternate Ekam booking portal. The candidate tries its previously known VVMVP campus-page source instead, without altering the user-facing registry. Whether this returns a complete live feed still requires a real run.
4. VVMVP event filtering now checks actual start/end timestamps and includes an ongoing event until its end. Minute- and second-precision stored timestamps are accepted. Invalid event dates are not imported.
5. The earlier Siliguri erroneous navigation-link incident is represented by a synthetic regression test. Its source remains unverified live; no additional records are fabricated.
6. Sri Sri University and Amravati remain outside active refresh scope; historical records are retained for review, not reintroduced into the map.

## Run and review

Offline tests (Python 3.11, requests and beautifulsoup4):
```bash
python -m unittest -v test_pipeline_hardening
python audit_course_data.py
```
Isolated live candidate (does not overwrite the checked-in datasets):
```bash
python scrape_ashram_programs.py --all --output /tmp/coursefinder-candidate.json
python audit_course_data.py --ashram /tmp/coursefinder-candidate.json --baseline-ashram website/ashram_programs.json
```

The new workflow performs the same work with repository read-only permissions. Reports are review artifacts, not deploy approvals. The strict optional audit mode is not wired to an existing publishing job yet.

## Remaining before any release

- Inspect actual per-campus counts and compare source listings, including complete pagination or a supported upstream feed.
- Resolve Linktree's previous 406 response using a supported access method, and verify programme registration/accommodation links. Do not bypass a source restriction.
- Verify Itanagar/Siliguri through actual current source output, including programme venue and direct registration destination.
- Establish independent last-success timestamps, source-specific freshness and reliable cancellation/expiry reconciliation.
- Review existing baseline quality errors and classify suspected duplicates without deleting genuine batches.
- Add and validate the publish gate and regression checks for both datasets, then obtain explicit approval before merging to optimization. Production stays untouched.
