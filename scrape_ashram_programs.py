#!/usr/bin/env python3
"""Index official Ashram events separately from the regular Course Finder data."""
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
    if end is None: raise ValueError("Embedded event-list object is incomplete")
    payload = json.loads(html[start:end])
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list) or not isinstance(payload.get("ashrams"), list):
        raise ValueError("Event-list payload missing events or Ashram registry")
    return payload

def parse_dt(value: Any) -> datetime | None:
    if not value: return None
    try: return datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
    except ValueError: return None

def clean_record(event, ashram, programs, languages, source_url):
    event_id, ashram_id = str(event.get("id") or "").strip(), str(event.get("ashram_id") or "").strip()
    if not event_id or not ashram_id: raise ValueError("Event missing id or ashram_id")
    lang_ids = event.get("languages") or []
    if isinstance(lang_ids, str): lang_ids = [lang_ids]
    program = programs.get(str(event.get("program_id")), {})
    return {
        "record_id": f"{ashram_id}:{event_id}", "event_id": event_id, "ashram_id": ashram_id,
        "ashram_name": ashram.get("ashram") or event.get("ashramName") or "",
        "ashram_slug": ashram.get("slug") or event.get("slug") or "",
        "city": ashram.get("city") or "", "state": ashram.get("state") or "",
        "address": ashram.get("address") or "", "latitude": None, "longitude": None,
        "title": event.get("name") or "", "program": event.get("program") or program.get("program") or "",
        "program_code": event.get("program_code") or program.get("prefix") or "",
        "category": event.get("category") or event.get("program_category") or program.get("category") or "",
        "event_start": event.get("event_start") or "", "event_end": event.get("event_end") or "",
        "checkin_start": event.get("checkin_start") or "", "checkin_end": event.get("checkin_end") or "",
        "mode": event.get("mode") or "", "languages": [languages.get(str(v), str(v)) for v in lang_ids],
        "min_age": event.get("min_age"), "max_age": event.get("max_age"),
        "registration_status": event.get("last_status") or "", "visibility": event.get("visibility_mode") or "",
        "registration_count": event.get("registrations"), "contact": event.get("contact") or event.get("ashram_contact") or "",
        "registration_url": f"{BASE_URL}/events/{event_id}/", "source_url": source_url,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

def load_dataset():
    if not OUTPUT_PATH.exists(): return {"schema_version": 1, "updated_at": None, "records": [], "ashram_status": {}}
    try:
        data = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("records"), list): raise ValueError("Unexpected dataset structure")
        data.setdefault("ashram_status", {})
        return data
    except Exception as exc: raise RuntimeError(f"Refusing to overwrite unreadable dataset: {exc}") from exc

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ashram", action="append", dest="ashrams")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--include-past", action="store_true")
    args = parser.parse_args()
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    targets = [a for a in registry if args.all or (args.ashrams and a["name"] in args.ashrams) or (not args.ashrams and not args.all and a["name"] in PILOT_NAMES)]
    # Multiple registry labels can point to the same official page (e.g. Rishikesh).
    unique_targets, seen_urls = [], set()
    for item in targets:
        if item["programs_url"] not in seen_urls:
            unique_targets.append(item); seen_urls.add(item["programs_url"])
    targets = unique_targets
    if not targets:
        print("No matching Ashram registry entries selected.", file=sys.stderr); return 2
    dataset, session = load_dataset(), requests.Session()
    session.headers.update(HEADERS)
    existing, statuses = dataset["records"], dataset["ashram_status"]
    now, failures, successes = datetime.now(IST), 0, 0
    for target in targets:
        source_url, name = target["programs_url"], target["name"]
        if not source_url.startswith(BASE_URL + "/"):
            statuses[name] = {"status":"skipped_unsupported_source","source_url":source_url,"checked_at":now.isoformat(timespec="seconds"),"note":"Not hosted on official programs.vvmvp.org."}
            print(f"SKIP {name}: unsupported source"); continue
        try:
            response = session.get(source_url, timeout=TIMEOUT); response.raise_for_status()
            payload = extract_event_list(response.text)
            slug = source_url.rstrip("/").split("/")[-1]
            matches = [a for a in payload["ashrams"] if str(a.get("slug","")).casefold() == slug.casefold()]
            if len(matches) != 1: raise ValueError(f"Expected one Ashram slug {slug!r}; found {len(matches)}")
            ashram = matches[0]; aid = str(ashram.get("id") or "")
            if not aid: raise ValueError("Ashram registry row missing id")
            programs = {str(p.get("id")):p for p in (payload.get("programs") or []) if isinstance(p,dict)}
            languages = {str(v.get("id")):str(v.get("language")) for v in (payload.get("languages") or []) if isinstance(v,dict)}
            refreshed, seen = [], set()
            # Keep the complete ID distribution for diagnosis. A zero match is not
            # interpreted as "no programs": the page may use another campus/event ID.
            event_id_counts = {}
            for item in payload["events"]:
                if isinstance(item, dict):
                    event_aid = str(item.get("ashram_id") or "<missing>")
                    event_id_counts[event_aid] = event_id_counts.get(event_aid, 0) + 1
            # Match by the official Ashram ID first. Some page payloads contain
            # event rows whose Ashram metadata is more reliable than the page-local
            # registry ID, so also accept exact slug/code/name matches. This avoids
            # silently dropping real Pune/Rishikesh events when IDs are inconsistent.
            def norm(value):
                return re.sub(r"[^a-z0-9]+", "", str(value or "").casefold())
            target_slug = norm(slug)
            target_code = norm(ashram.get("ashram_code") or ashram.get("code") or "")
            target_names = {
                norm(ashram.get("ashram") or ""),
                norm(ashram.get("name") or ""),
                norm(target.get("name") or ""),
            } - {""}
            def belongs(event):
                if str(event.get("ashram_id") or "") == aid:
                    return True
                event_slug = norm(event.get("slug") or "")
                event_code = norm(event.get("ashram_code") or "")
                event_names = {
                    norm(event.get("ashramName") or ""),
                    norm(event.get("ashram_name") or ""),
                } - {""}
                if event_slug and event_slug == target_slug:
                    return True
                if target_code and event_code and event_code == target_code:
                    return True
                if event_names & target_names:
                    return True
                return False
            source_events = [e for e in payload["events"] if isinstance(e,dict) and belongs(e)]
            matched_by = {
                "ashram_id": sum(1 for e in source_events if str(e.get("ashram_id") or "") == aid),
                "slug": sum(1 for e in source_events if norm(e.get("slug") or "") == target_slug),
                "ashram_code": sum(1 for e in source_events if target_code and norm(e.get("ashram_code") or "") == target_code),
                "ashram_name": sum(1 for e in source_events if {norm(e.get("ashramName") or ""), norm(e.get("ashram_name") or "")} & target_names),
            }
            for event in source_events:
                start = parse_dt(event.get("event_start"))
                if not args.include_past and (start is None or start < now): continue
                if str(event.get("visibility_mode") or "").casefold() != "public": continue
                if str(event.get("last_status") or "").casefold() not in {"approved","published","active"}: continue
                record = clean_record(event, ashram, programs, languages, source_url)
                if record["record_id"] not in seen: seen.add(record["record_id"]); refreshed.append(record)
            # Replace only this Ashram's slice after a validated fetch; cross-Ashram duplicates stay distinct.
            existing = [r for r in existing if str(r.get("ashram_id")) != aid]
            existing.extend(refreshed)
            statuses[name] = {"status":"success","ashram_id":aid,"slug":slug,"source_url":source_url,
                "checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "events_seen_for_ashram":len(source_events),"upcoming_public_approved_records":len(refreshed),
                "event_match_methods":matched_by,
                "payload_event_count":len(payload["events"]),
                "payload_ashram_ids":event_id_counts,
                "payload_ashrams":[{"id":str(a.get("id") or ""),"slug":str(a.get("slug") or ""),"name":str(a.get("ashram") or "")} for a in payload["ashrams"]]}
            successes += 1
            print(f"OK {name} (ID {aid}): {len(refreshed)} upcoming public approved events; payload IDs={event_id_counts}")
            if not source_events:
                print(f"WARNING {name}: no events matched by ID, slug, code, or exact name; inspect payload_ashram_ids and payload_ashrams before treating as empty.")
            else:
                print(f"  Match methods: {matched_by}")
        except Exception as exc:
            failures += 1
            statuses[name] = {"status":"failed_preserved_previous","source_url":source_url,
                "checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"error":str(exc)}
            print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)
    dataset["records"] = sorted(existing,key=lambda r:(str(r.get("ashram_name","")).casefold(),str(r.get("event_start","")),str(r.get("record_id",""))))
    dataset["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    dataset["ashram_status"] = statuses
    OUTPUT_PATH.write_text(json.dumps(dataset,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Finished: {successes} Ashrams refreshed, {failures} failures; {len(dataset['records'])} total records.")
    return 1 if failures else 0

if __name__ == "__main__": raise SystemExit(main())
