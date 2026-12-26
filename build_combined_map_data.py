"""Package the two independently refreshed sources for one map-data request."""

import json
import math
import re
from collections import Counter
from datetime import datetime
from urllib.parse import urlparse, parse_qs
from zoneinfo import ZoneInfo
from pathlib import Path
from validate_geography import apply_manual_locations, manual_locations, verified_venues

REGULAR = Path("website/courses_for_map_final.json")
ASHRAM = Path("ashram_programs.json")
REGISTRY = Path("ashrams.json")
OUTPUT = Path("website/course_map_data.json")

PUBLIC_STATUSES = {"approved", "published", "active", "pushed_to_gws"}
# The UI's existing campus identity for Swarg Dham is Ved Niketan Rishikesh.
# Preserve that identity (search aliases, badges and paired Rishikesh markers),
# but use the corrected curated registry coordinates and programme URL.
DISPLAY_NAMES = {
    "Rishikesh Swarg Dham (Ved Nikethan)": "Ved Niketan Rishikesh",
}
SOURCE_ALIASES = {
    "Bodh Gaya Ashram": "Bodhgaya Ashram",
    "Triveni Ashram": "Pune Ashram",
    "Vidarbha Ashram": "Nagpur Ashram",
    "Farrukhabad Ashram": "Farrukhabad Gurukul Ashram",
    "SSU Gurukul": "Sri Sri University",
}
ASHRAM_FIELDS = (
    "record_id", "event_id", "ashram_id", "ashram_name", "state",
    "course_name", "title", "course_type", "course_dates",
    "workflow_status", "visibility", "teacher_name", "contact",
    "registration_link", "registration_url", "register_url",
    "accommodation_url",
)
REGISTRY_FIELDS = ("name", "city", "latitude", "longitude", "programs_url")


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def key(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").split(",")[0].strip().lower())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def course_day(value):
    text = str(value or "").strip()
    try:
        return datetime.fromisoformat(text).date()
    except ValueError:
        try:
            return datetime.strptime(text, "%d %b %Y").date()
        except ValueError:
            return None


def official_registration_id(url):
    """Match only a verified shared event-ID namespace; never fuzzy-match titles."""
    try:
        parsed = urlparse(str(url or ""))
        if parsed.scheme == "https" and parsed.hostname in {"artofliving.online", "www.artofliving.online"} and parsed.path == "/registration.php":
            values = parse_qs(parsed.query).get("event_id", [])
            if len(values) == 1 and values[0].isdigit():
                return values[0]
    except ValueError:
        pass
    return None


def combine(regular, ashram, registry, today=None):
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    require(isinstance(regular, list) and regular, "Regular feed must be a nonempty array")
    require(all(isinstance(row, dict) and any(row.get(k) for k in ("course_id", "id", "sao_id")) for row in regular),
            "Regular feed has a missing course identity")
    for field in ("id", "sao_id"):
        identities = [str(row.get(field) or "").strip() for row in regular]
        identities = [value for value in identities if value and value != "0"]
        require(len(set(identities)) == len(identities), f"Duplicate regular {field}; refusing to publish")
    require(isinstance(ashram, dict) and isinstance(ashram.get("records"), list),
            "Ashram feed must contain a records array")
    records = ashram["records"]
    require(records and ashram.get("record_count") == len(records),
            "Ashram record count is empty or inconsistent")
    require(isinstance(registry, list) and registry, "Ashram registry missing")

    campuses = {}
    public_registry = []
    for row in registry:
        require(isinstance(row, dict) and row.get("name"), "Invalid Ashram registry row")
        canonical = row["name"]
        name = DISPLAY_NAMES.get(canonical, canonical)
        active = row.get("active_for_index") is not False
        require(key(canonical) not in campuses, f"Duplicate Ashram: {canonical}")
        campuses[key(canonical)] = campuses[key(name)] = (name, active)
        if active:
            lat, lon = float(row["latitude"]), float(row["longitude"])
            require(math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180,
                    f"Invalid coordinates: {name}")
            require(bool(row.get("city")) and bool(row.get("programs_url")),
                    f"Incomplete registry fields: {name}")
            public_registry.append({**{field: row[field] for field in REGISTRY_FIELDS}, "name": name})
    for alias, canonical in SOURCE_ALIASES.items():
        if key(canonical) in campuses:
            campuses[key(alias)] = campuses[key(canonical)]

    public_records = []
    record_ids = set()
    event_ids = set()
    excluded = Counter()
    for row in records:
        require(isinstance(row, dict), "Invalid Ashram programme row")
        if (str(row.get("workflow_status", "")).lower().strip() not in PUBLIC_STATUSES
                or str(row.get("visibility", "")).lower().strip() != "public"):
            excluded["not_public_approved"] += 1
            continue
        campus = campuses.get(key(row.get("ashram_name")))
        require(campus is not None, f"Unknown Ashram: {row.get('ashram_name')}")
        name, active = campus
        if not active:
            excluded["inactive_ashram"] += 1
            continue
        rid = str(row.get("record_id") or "").strip()
        eid = str(row.get("event_id") or "").strip()
        require(rid and eid and rid not in record_ids and eid not in event_ids,
                f"Missing or duplicate Ashram identity: {rid} / {eid}")
        require(bool(row.get("course_name") or row.get("course_type")), f"Missing programme title: {rid}")
        dates = row.get("course_dates") or {}
        try:
            start = datetime.fromisoformat(dates["start"])
            end = datetime.fromisoformat(dates["end"])
            require(start <= end, f"Inverted programme dates: {rid}")
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid programme dates: {rid}") from exc
        record_ids.add(rid)
        event_ids.add(eid)
        public_records.append({**{field: row[field] for field in ASHRAM_FIELDS if field in row},
                               "ashram_name": name})
    require(public_records, "No eligible public Ashram programmes; refusing to publish")
    # Current-date filtering is independent of the source fetch. Keep the
    # source snapshots untouched; only the public combined feed is filtered.
    active_ashram = []
    for row in public_records:
        if course_day(row["course_dates"]["end"]) < today:
            excluded["expired"] += 1
        else:
            active_ashram.append(row)
    ash_registration_ids = {
        official_registration_id(row.get("registration_link") or row.get("registration_url") or row.get("register_url"))
        for row in active_ashram
    } - {None}
    active_regular = []
    regular_excluded = Counter()
    for row in regular:
        start, end = course_day(row.get("start_date")), course_day(row.get("end_date"))
        if start is None or end is None or end < start:
            regular_excluded["invalid_dates"] += 1
        elif end < today:
            regular_excluded["expired"] += 1
        elif official_registration_id(row.get("register_url")) in ash_registration_ids:
            regular_excluded["duplicate_ashram_registration"] += 1
        else:
            active_regular.append(row)
    require(active_regular, "No current valid regular courses; refusing to publish")
    public_records = active_ashram
    counts = Counter(row["ashram_name"] for row in public_records)
    return {
        "schema_version": 1,
        "counts": {
            "regular": len(active_regular),
            "regular_source": len(regular),
            "regular_excluded": dict(regular_excluded),
            "ashram": len(public_records),
            "total": len(active_regular) + len(public_records),
            "ashram_source": len(records),
            "ashram_excluded": dict(excluded),
        },
        "ashram_source_updated_at": ashram.get("updated_at"),
        "courses": active_regular,
        "ashram_programmes": {"records": public_records},
        "ashrams": public_registry,
    }, counts


def main():
    regular = read_json(REGULAR)
    corrected = apply_manual_locations(regular, manual_locations(), verified_venues())
    data, counts = combine(regular, read_json(ASHRAM), read_json(REGISTRY))
    if corrected:
        temporary_regular = REGULAR.with_suffix(".json.tmp")
        with temporary_regular.open("w", encoding="utf-8", newline="\n") as file:
            json.dump(regular, file, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            file.write("\n")
        temporary_regular.replace(REGULAR)
    print(f"Manual coordinates updated in regular snapshot: {corrected}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    temporary.replace(OUTPUT)
    print("Combined map counts:", json.dumps(data["counts"], sort_keys=True))
    for name, count in sorted(counts.items()):
        print(f"  {name}: {count}")
    print(f"Saved {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
