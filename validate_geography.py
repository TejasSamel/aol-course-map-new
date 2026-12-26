"""Conservative nationwide location checks; PIN reference disagreement is not proof of error."""
import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

MANUAL = Path("manual_location_fixes.csv")
PIN_REFERENCE = Path("india_pincodes.csv")
BOUNDARY = Path("website/india-boundary-simplified.geojson")
REGULAR = Path("website/courses_for_map_final.json")
COMBINED = Path("website/course_map_data.json")


def point(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
        if math.isfinite(lat) and math.isfinite(lon) and 6 <= lat <= 38 and 68 <= lon <= 98:
            return lat, lon
    except (ValueError, TypeError):
        pass
    return None


def distance(a, b):
    x, y, u, v = map(math.radians, (*a, *b))
    h = math.sin((u-x)/2)**2 + math.cos(x)*math.cos(u)*math.sin((v-y)/2)**2
    return 6371 * 2 * math.asin(min(1, math.sqrt(h)))


def manual_locations(path=MANUAL):
    fixes = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            cid = str(row.get("course_id") or "").strip()
            lat, lon = row.get("manual_latitude"), row.get("manual_longitude")
            if not cid or not lat or not lon:
                continue
            if not point(lat, lon):
                raise ValueError(f"Invalid manual coordinates: {cid}")
            fixes[cid] = (lat.strip(), lon.strip())
    return fixes


def venue_key(row):
    return (str(row.get("pincode") or row.get("pin") or "").strip(),
            " ".join(str(row.get("address") or row.get("source_address") or "").casefold().split()))


def verified_venues(path=Path("location_audit_verified.json")):
    """Reuse independently identified venues only on exact normalized full address + PIN."""
    candidates = defaultdict(set)
    for r in json.loads(path.read_text(encoding="utf-8")):
        # Conflicting source addresses require the explicit course-ID override only.
        if any(word in r["evidence"].casefold() for word in ("conflict", "differs", "may differ", "also says")):
            continue
        key = venue_key(r)
        if all(key):
            candidates[key].add((str(r["verified_lat"]), str(r["verified_lon"])))
    return {key:next(iter(values)) for key,values in candidates.items() if len(values)==1}


def apply_manual_locations(rows, fixes, venues=None):
    """Same last-valid-course-ID-wins precedence as the existing daily merge."""
    changed = 0
    for row in rows:
        fix = fixes.get(str(row.get("course_id") or "").strip())
        if not fix:
            fix = (venues or {}).get(venue_key(row))
            current = point(row.get("final_map_latitude"), row.get("final_map_longitude"))
            if fix and current and distance(current, point(*fix)) <= 15:
                continue
        if fix and point(*fix) != point(row.get("final_map_latitude"), row.get("final_map_longitude")):
            row["final_map_latitude"], row["final_map_longitude"] = fix
            changed += 1
    return changed


def state_key(value):
    key = re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()
    aliases = {"orissa":"odisha", "chattisgarh":"chhattisgarh", "uttaranchal":"uttarakhand",
               "pondicherry":"puducherry", "nct of delhi":"delhi",
               "andaman nicobar islands":"andaman and nicobar",
               "andaman and nicobar islands":"andaman and nicobar"}
    return aliases.get(key, key)


def compatible(a, b):
    # The existing simplified boundary predates the Telangana split.
    return a == b or {a, b} == {"andhra pradesh", "telangana"}


def contains(x, y, ring):
    inside = False
    a, b = ring[-1]
    for c, d in ring:
        if (b > y) != (d > y) and x < (c-a)*(y-b)/(d-b)+a:
            inside = not inside
        a, b = c, d
    return inside


def polygons(path=BOUNDARY):
    result = []
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        for rings in ([g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]):
            xs, ys = zip(*rings[0])
            result.append((state_key(f["properties"]["NAME_1"]), min(xs), max(xs), min(ys), max(ys), rings))
    return result


def states_at(p, shapes):
    if p is None:
        return set()
    y, x = p
    return {name for name,l,r,b,t,rings in shapes if l<=x<=r and b<=y<=t
            and contains(x,y,rings[0]) and not any(contains(x,y,hole) for hole in rings[1:])}


def references(path=PIN_REFERENCE):
    refs = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            p = point(row["latitude"], row["longitude"])
            if p:
                refs[row["pincode"]].add((p,state_key(row["state"])))
    return refs


def audit(rows, data, refs, shapes, fixes):
    counts = Counter()
    flagged = []
    errors = []
    known_states = {s for entries in refs.values() for _,s in entries}
    for row in rows:
        cid = str(row.get("course_id") or row.get("id") or "")
        p = point(row.get("final_map_latitude"), row.get("final_map_longitude"))
        rr = refs.get(str(row.get("pincode") or "").strip(), [])
        pstates = {s for _,s in rr}
        mapped = states_at(p, shapes)
        addr = next((state_key(part) for part in reversed(str(row.get("address") or "").split(",")[-4:])
                     if state_key(part) in known_states), "")
        near = min((distance(p,q) for q,_ in rr), default=None) if p else None
        bucket = ("invalid_coordinate" if p is None else "no_pin_reference" if near is None
                  else "within_15_km" if near<=15 else "15_to_50_km" if near<=50 else "over_50_km")
        counts[bucket] += 1
        flags = [] if bucket == "within_15_km" else [bucket]
        if mapped and pstates and not any(compatible(a,b) for a in mapped for b in pstates):
            counts["possible_wrong_state"] += 1
            flags.append("possible_wrong_state")
        if addr and pstates and not any(compatible(addr,s) for s in pstates):
            counts["address_pin_conflict"] += 1
            flags.append("address_pin_conflict")
        if p and not mapped:
            counts["outside_simplified_boundary"] += 1
            flags.append("outside_simplified_boundary")
        fix = fixes.get(str(row.get("course_id") or "").strip())
        if fix:
            counts["manual_override"] += 1
            if p != point(*fix):
                errors.append(f"Manual override not applied: {cid}")
        if flags:
            flagged.append({"course_id":cid,"pin":row.get("pincode"),"flags":flags,
                            "distance_km":round(near,1) if near is not None else None,
                            "manual_override":bool(fix)})
    campuses = {}
    for a in data["ashrams"]:
        p = point(a.get("latitude"), a.get("longitude"))
        if not p:
            errors.append(f"Invalid Ashram coordinates: {a['name']}")
        campuses[a["name"]] = states_at(p, shapes)
    ash_count = Counter()
    for r in data["ashram_programmes"]["records"]:
        ash_count["programmes"] += 1
        name = r["ashram_name"]
        mapped = campuses.get(name)
        if mapped is None:
            errors.append(f"Missing Ashram registry entry: {name}")
        elif not mapped:
            ash_count["outside_simplified_boundary"] += 1
        elif r.get("state") and not any(compatible(state_key(r["state"]), s) for s in mapped):
            ash_count["possible_wrong_state"] += 1
    return {"regular":dict(counts), "ashram":dict(ash_count),
            "flagged":flagged, "errors":errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    rows = json.loads(REGULAR.read_text(encoding="utf-8"))
    data = json.loads(COMBINED.read_text(encoding="utf-8"))
    result = audit(rows, data, references(), polygons(), manual_locations())
    print("Geography audit:", json.dumps({k:v for k,v in result.items() if k!="flagged"}, sort_keys=True))
    # The public combined feed must agree with the regular snapshot for all retained IDs.
    locations = {str(r["id"]):point(r.get("final_map_latitude"),r.get("final_map_longitude")) for r in rows}
    for r in data["courses"]:
        if str(r["id"]) not in locations or locations[str(r["id"])] != point(r.get("final_map_latitude"),r.get("final_map_longitude")):
            result["errors"].append(f"Combined coordinate mismatch: {r['id']}")
    if args.report:
        args.report.write_text(json.dumps(result,indent=2)+"\n")
    if result["errors"]:
        raise SystemExit("\n".join(result["errors"]))


if __name__ == "__main__":
    main()
