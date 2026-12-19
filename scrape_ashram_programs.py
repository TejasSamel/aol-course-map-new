#!/usr/bin/env python3
"""Index official Ashram events from one shared VVMVP payload, separately from Course Finder."""
from __future__ import annotations
import argparse, json, re, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import Any
import requests

ROOT = Path(__file__).resolve().parent
REGISTRY_PATH = ROOT / "ashrams.json"
OUTPUT_PATH = ROOT / "ashram_programs.json"
BASE_URL = "https://programs.vvmvp.org"
SHARED_SOURCE_URL = f"{BASE_URL}/ashrams/nagpur/"
MIN_SHARED_EVENTS = 100  # Fail closed if the server returns a page-local/truncated event list.
MIN_SHARED_ASHRAMS = 5  # Require a genuinely shared, multi-Ashram event payload.
PILOT_NAMES = ["Bangalore Ashram", "Pune Ashram", "Rishikesh Ashram", "Rishikesh Swarg Dham (Ved Nikethan)"]
IST = ZoneInfo("Asia/Kolkata")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; AOLCourseFinder/1.0)", "Accept": "text/html,application/xhtml+xml"}
TIMEOUT = (15, 45)


def extract_event_list(html: str) -> dict[str, Any]:
    marker = re.search(r"\bvar\s+vvmvp_event_list\s*=\s*", html)
    if not marker:
        raise ValueError("Embedded vvmvp_event_list object not found")
    start = html.find("{", marker.end())
    if start < 0:
        raise ValueError("Event-list object opening brace not found")
    depth, in_string, escaped, end = 0, False, False, None
    for pos in range(start, len(html)):
        char = html[pos]
        if in_string:
            if escaped: escaped = False
            elif char == "\\": escaped = True
            elif char == '"': in_string = False
            continue
        if char == '"': in_string = True
        elif char == "{": depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                end = pos + 1
                break
    if end is None:
        raise ValueError("Embedded event-list object is incomplete")
    payload = json.loads(html[start:end])
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list) or not isinstance(payload.get("ashrams"), list):
        raise ValueError("Event-list payload missing events or Ashram registry")
    return payload


def parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
    except ValueError:
        return None


def slug_from_url(url: str) -> str:
    parts = [p for p in url.rstrip("/").split("/") if p]
    if len(parts) < 2 or parts[-2] != "ashrams":
        raise ValueError(f"Cannot derive official Ashram slug from {url}")
    return parts[-1]


def clean_record(event, ashram, programs, languages, source_url, page_url):
    event_id = str(event.get("id") or "").strip()
    ashram_id = str(event.get("ashram_id") or "").strip()
    if not event_id or not ashram_id:
        raise ValueError("Event missing id or ashram_id")
    lang_ids = event.get("languages") or []
    if isinstance(lang_ids, str):
        lang_ids = [lang_ids]
    program = programs.get(str(event.get("program_id")), {})
    event_start = event.get("event_start") or ""
    event_end = event.get("event_end") or ""
    start_dt = parse_dt(event_start)
    end_dt = parse_dt(event_end)
    course_start = start_dt.strftime("%Y-%m-%d %H:%M") if start_dt else ""
    course_end = end_dt.strftime("%Y-%m-%d %H:%M") if end_dt else ""
    title = event.get("name") or ""
    program_name = event.get("program") or program.get("program") or ""
    visibility = str(event.get("visibility_mode") or "").strip().casefold()
    status = str(event.get("last_status") or "").strip().casefold()
    registration_url = f"{BASE_URL}/events/{event_id}/"
    return {
        "record_id": f"{ashram_id}:{event_id}", "event_id": event_id, "ashram_id": ashram_id,
        "ashram_name": ashram.get("ashram") or event.get("ashramName") or "",
        "ashram_slug": ashram.get("slug") or "",
        "city": ashram.get("city") or "", "state": ashram.get("state") or "",
        "address": ashram.get("address") or "",
        "course_name": title, "title": title, "course_type": program_name, "program": program_name,
        "course_dates": {"start": course_start, "end": course_end},
        "workflow_status": status, "visibility": visibility,
        "registration_link": registration_url,
        "program_code": event.get("program_code") or program.get("prefix") or "",
        "category": event.get("category") or event.get("program_category") or program.get("category") or "",
        "event_start": event_start, "event_end": event_end,
        "checkin_start": event.get("checkin_start") or "", "checkin_end": event.get("checkin_end") or "",
        "mode": event.get("mode") or "", "languages": [languages.get(str(v), str(v)) for v in lang_ids],
        "min_age": event.get("min_age"), "max_age": event.get("max_age"),
        "registration_status": status, "registration_count": event.get("registrations"),
        "contact": event.get("contact") or event.get("ashram_contact") or "",
        "registration_url": registration_url, "source_url": source_url,
        "ashram_page_url": page_url, "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def load_dataset():
    if not OUTPUT_PATH.exists():
        return {"schema_version": 1, "updated_at": None, "records": [], "ashram_status": {}}
    try:
        data = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("records"), list):
            raise ValueError("Unexpected dataset structure")
        data.setdefault("ashram_status", {})
        return data
    except Exception as exc:
        raise RuntimeError(f"Refusing to overwrite unreadable dataset: {exc}") from exc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ashram", action="append", dest="ashrams")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--include-past", action="store_true")
    args = parser.parse_args()
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    targets = [a for a in registry if args.all or (args.ashrams and a["name"] in args.ashrams) or (not args.ashrams and not args.all and a["name"] in PILOT_NAMES)]
    if not targets:
        print("No matching Ashram registry entries selected.", file=sys.stderr)
        return 2

    # One shared cross-Ashram payload fetch; do not fetch each Ashram page separately.
    session = requests.Session()
    session.headers.update(HEADERS)
    response = session.get(SHARED_SOURCE_URL, timeout=TIMEOUT)
    response.raise_for_status()
    payload = extract_event_list(response.text)
    if len(payload["events"]) < MIN_SHARED_EVENTS:
        raise ValueError(
            f"Shared payload validation failed: received only {len(payload['events'])} events "
            f"(minimum expected {MIN_SHARED_EVENTS}). Refusing to overwrite the existing Ashram dataset. "
            "The response may be page-local or truncated."
        )
    distinct_event_ashrams = {
        str(event.get("ashram_id") or "").strip()
        for event in payload["events"]
        if isinstance(event, dict) and str(event.get("ashram_id") or "").strip()
    }
    if len(distinct_event_ashrams) < MIN_SHARED_ASHRAMS:
        raise ValueError(
            f"Shared payload validation failed: events cover only {len(distinct_event_ashrams)} Ashram IDs "
            f"(minimum expected {MIN_SHARED_ASHRAMS}). Refusing to overwrite the existing Ashram dataset."
        )

    metadata_by_slug: dict[str, list[dict]] = {}
    for item in payload["ashrams"]:
        slug = str(item.get("slug") or "").strip().casefold()
        if slug:
            metadata_by_slug.setdefault(slug, []).append(item)
    programs = {str(p.get("id")): p for p in (payload.get("programs") or []) if isinstance(p, dict)}
    languages = {str(v.get("id")): str(v.get("language")) for v in (payload.get("languages") or []) if isinstance(v, dict)}
    events_by_ashram_id: dict[str, list[dict]] = {}
    for event in payload["events"]:
        if isinstance(event, dict):
            aid = str(event.get("ashram_id") or "").strip()
            if aid:
                events_by_ashram_id.setdefault(aid, []).append(event)

    dataset = load_dataset()
    existing, statuses = dataset["records"], dataset["ashram_status"]
    now = datetime.now(IST)
    successes = failures = skipped = 0
    for target in targets:
        name, page_url = target["name"], target["programs_url"]
        if not page_url.startswith(BASE_URL + "/"):
            statuses[name] = {"status": "skipped_unsupported_source", "source_url": page_url,
                              "checked_at": now.isoformat(timespec="seconds"),
                              "note": "Not hosted on official programs.vvmvp.org; retained for future source research."}
            skipped += 1
            print(f"SKIP {name}: unsupported source")
            continue
        try:
            slug = slug_from_url(page_url)
            candidates = metadata_by_slug.get(slug.casefold(), [])
            if not candidates:
                raise ValueError(f"Slug {slug!r} not present in shared Ashram metadata")
            if len(candidates) > 1:
                candidates = [a for a in candidates if any(
                    str(e.get("slug") or "").casefold() == slug.casefold()
                    for e in events_by_ashram_id.get(str(a.get("id") or ""), [])
                )]
            if len(candidates) != 1:
                raise ValueError(f"Expected one metadata match for slug {slug!r}; found {len(candidates)} after event-ID validation")
            ashram = candidates[0]
            aid = str(ashram.get("id") or "").strip()
            if not aid:
                raise ValueError(f"Shared metadata for {slug!r} has no ID")
            source_events = events_by_ashram_id.get(aid, [])
            mismatches = [e for e in source_events if str(e.get("slug") or "").casefold() != slug.casefold()]
            if mismatches:
                raise ValueError(f"{len(mismatches)} events for Ashram ID {aid} carry a different slug")
            # A valid Ashram can have no events in the shared feed. Treat that
            # as a successful connection with an empty upcoming-program list,
            # rather than a connection failure. The Ashram's map landmark is
            # maintained independently in ashrams.json.
            refreshed, seen = [], set()
            for event in source_events:
                start = parse_dt(event.get("event_start"))
                if not args.include_past and (start is None or start < now):
                    continue
                if str(event.get("visibility_mode") or "").casefold() != "public":
                    continue
                if str(event.get("last_status") or "").casefold() not in {"approved", "published", "active"}:
                    continue
                record = clean_record(event, ashram, programs, languages, SHARED_SOURCE_URL, page_url)
                if record["record_id"] not in seen:
                    seen.add(record["record_id"])
                    refreshed.append(record)
            existing = [r for r in existing if str(r.get("ashram_id")) != aid]
            existing.extend(refreshed)
            statuses[name] = {
                "status": "success", "ashram_id": aid, "slug": slug,
                "source_url": SHARED_SOURCE_URL, "ashram_page_url": page_url,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "events_seen_for_ashram": len(source_events),
                "upcoming_public_approved_records": len(refreshed),
                "payload_event_count": len(payload["events"]),
                "payload_ashram_count": len(payload["ashrams"]),
            }
            successes += 1
            print(f"OK {name} (ID {aid}, slug {slug}): {len(source_events)} source events; {len(refreshed)} upcoming public approved")
        except Exception as exc:
            failures += 1
            statuses[name] = {"status": "failed_preserved_previous", "source_url": SHARED_SOURCE_URL,
                              "ashram_page_url": page_url,
                              "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": str(exc)}
            print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)

    dataset["records"] = sorted(existing, key=lambda r: (str(r.get("ashram_name", "")).casefold(), str(r.get("event_start", "")), str(r.get("record_id", ""))))
    dataset["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    dataset["ashram_status"] = statuses
    OUTPUT_PATH.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Finished: {successes} Ashrams refreshed, {skipped} skipped, {failures} failures; {len(dataset['records'])} total records.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
