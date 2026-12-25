#!/usr/bin/env python3
"""Read-only data quality report; never modify or publish course datasets."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime
import json
import math
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo


def clean(value):
    return " ".join(str(value).split()) if value is not None else ""


def parse_day(value):
    value = clean(value)
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        pass
    for fmt in ("%d %b %Y", "%d %B %Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def record_day(record, field):
    dates = record.get("course_dates")
    dates = dates if isinstance(dates, dict) else {}
    # A populated but malformed primary field must be reported, not silently
    # hidden by falling back to a different representation of the date.
    for value in (record.get(field + "_date"), record.get("event_" + field), dates.get(field)):
        if clean(value):
            return parse_day(value)
    return None


def safe_web_url(value):
    try:
        parsed = urlsplit(clean(value))
        return parsed.scheme in ("http", "https") and bool(parsed.hostname) and not parsed.username and not parsed.password and not any(c.isspace() for c in clean(value))
    except ValueError:
        return False


def campus_key(record):
    # Prefer the stable slug; display names sometimes include city and state.
    return clean(record.get("ashram_slug") or clean(record.get("ashram_name")).split(",")[0]).casefold() or "(missing)"


def audit_records(records, kind, today):
    metrics = Counter()
    examples = {}
    ids = Counter()
    fingerprints = Counter()
    campuses = Counter()

    def issue(code, identity):
        metrics[code] += 1
        values = examples.setdefault(code, [])
        if len(values) < 10:
            values.append(identity)

    if not isinstance(records, list):
        raise ValueError(f"{kind} dataset must contain a record array")

    for index, record in enumerate(records):
        metrics["total"] += 1
        if not isinstance(record, dict):
            issue("invalid_record", f"row:{index + 1}")
            continue
        identity = clean(record.get("record_id") if kind == "ashram" else
                         record.get("id") or record.get("sao_id") or record.get("course_id") or record.get("register_url"))
        if not identity:
            issue("missing_id", f"row:{index + 1}")
            identity = f"row:{index + 1}"
        else:
            # Do not include registration URLs or personal fields in reports.
            if "://" in identity:
                identity = "url-id:" + str(index + 1)
                ids[clean(record.get("register_url"))] += 1
            else:
                ids[identity] += 1

        title = clean(record.get("title") or record.get("course_name"))
        if not title:
            issue("missing_title", identity)
        start, end = record_day(record, "start"), record_day(record, "end")
        if start is None or end is None or end < start:
            issue("invalid_date_range", identity)
        elif end < today:
            issue("ended", identity)
        elif start <= today <= end:
            metrics["ongoing"] += 1

        link = clean(record.get("register_url") or record.get("registration_link") or record.get("registration_url"))
        if not link:
            issue("missing_registration_url", identity)
        elif not safe_web_url(link):
            issue("unsafe_registration_url", identity)

        if kind == "regular":
            try:
                lat = float(record["final_map_latitude"])
                lng = float(record["final_map_longitude"])
                if not math.isfinite(lat) or not math.isfinite(lng) or not -90 <= lat <= 90 or not -180 <= lng <= 180:
                    raise ValueError()
                if not (6 <= lat <= 38 and 67 <= lng <= 98):
                    issue("outside_india_envelope", identity)
            except (KeyError, ValueError, TypeError, OverflowError):
                issue("invalid_coordinates", identity)
            location = clean(record.get("address") or record.get("city")).casefold()
        else:
            location = campus_key(record)
            campuses[location] += 1
            if location == "(missing)":
                issue("missing_campus", identity)
            registration_status = clean(record.get("registration_status") or record.get("workflow_status")).casefold()
            if registration_status in {"cancelled", "canceled", "private", "deleted", "unpublished"}:
                issue("inactive_ashram_record", identity)

        # This is a REVIEW signal only. Similar titles and dates may represent
        # different batches or registration IDs, so never delete automatically.
        if title and start and end and location:
            fingerprints[(location, title.casefold(), start, end)] += 1

    for identity, count in ids.items():
        if count > 1:
            issue("duplicate_identity_groups", "url-id-group" if "://" in identity else identity)
            metrics["extra_duplicate_identity_rows"] += count - 1

    metrics["potential_duplicate_groups"] = sum(1 for n in fingerprints.values() if n > 1)
    metrics["extra_potential_duplicate_rows"] = sum(n - 1 for n in fingerprints.values() if n > 1)
    return {"counts": dict(sorted(metrics.items())), "examples": examples, "campus_counts": dict(sorted(campuses.items()))}


ERROR_CODES = {
    "invalid_record", "missing_id", "missing_title", "invalid_date_range",
    "unsafe_registration_url", "invalid_coordinates", "missing_campus",
    "duplicate_identity_groups", "inactive_ashram_record",
}


def read_json(path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def compare_counts(current, previous, drop_threshold=0.20):
    """Report drops and increases; flag large drops without deleting records."""
    changes = []
    for key in sorted(set(current) | set(previous)):
        before, after = previous.get(key, 0), current.get(key, 0)
        if before == after:
            continue
        delta = after - before
        ratio = delta / before if before else None
        flagged = bool(before and (after == 0 or (ratio is not None and ratio <= -drop_threshold)))
        surge = bool(before and ratio is not None and ratio >= drop_threshold)
        changes.append({"scope": key, "before": before, "after": after, "delta": delta,
                        "change_percent": round(100 * ratio, 1) if ratio is not None else None,
                        "large_drop_review": flagged, "large_increase_review": surge})
    return changes


def build_report(regular, ashrams, today, baseline=None):
    if not isinstance(ashrams, dict) or not isinstance(ashrams.get("records"), list):
        raise ValueError("Ashram dataset must contain a records array")
    regular_report = audit_records(regular, "regular", today)
    ashram_report = audit_records(ashrams["records"], "ashram", today)
    status = ashrams.get("ashram_status") or {}
    if not isinstance(status, dict):
        raise ValueError("Ashram status must be an object")
    # Checked-at is not a last-success timestamp. Do not treat a failed,
    # partial, skipped or preserved source as live data.
    sources = []
    for name, info in sorted(status.items()):
        if not isinstance(info, dict):
            continue
        sources.append({
            "campus": name,
            "status": info.get("status", "unknown"),
            "checked_at": info.get("checked_at"),
            "incoming_records": info.get("incoming_upcoming_public_approved_records", info.get("upcoming_public_approved_records")),
            "previous_records_retained": info.get("retained_previous_records", info.get("previous_records_preserved")),
            "coverage": info.get("coverage", "unknown"),
        })
    declared_count_matches = ashrams.get("record_count") == len(ashrams["records"])
    report = {
        "as_of_ist": today.isoformat(),
        "mode": "read_only_no_publication",
        "regular": regular_report,
        "ashram": ashram_report,
        "ashram_declared_count_matches": declared_count_matches,
        "source_status_counts": dict(Counter(str(s["status"]) for s in sources)),
        "sources": sources,
        "reviews": [],
    }
    if baseline is not None:
        old = audit_records(baseline["records"], "ashram", today)
        report["reviews"] = compare_counts(ashram_report["campus_counts"], old["campus_counts"])
        report["ashram_total_change"] = compare_counts(
            {"all": len(ashrams["records"])}, {"all": len(baseline["records"])}
        )
    reports = (regular_report, ashram_report)
    report["quality_error_count"] = sum(r["counts"].get(code, 0) for r in reports for code in ERROR_CODES) + int(not declared_count_matches)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regular", type=Path, default=Path("website/courses_for_map_final.json"))
    parser.add_argument("--ashram", type=Path, default=Path("website/ashram_programs.json"))
    parser.add_argument("--baseline-ashram", type=Path)
    parser.add_argument("--as-of", type=date.fromisoformat, default=datetime.now(ZoneInfo("Asia/Kolkata")).date())
    parser.add_argument("--fail-on-errors", action="store_true",
                        help="Optional strict validation; no automatic publication even when it passes.")
    args = parser.parse_args()
    report = build_report(read_json(args.regular), read_json(args.ashram), args.as_of,
                          read_json(args.baseline_ashram) if args.baseline_ashram else None)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    risky_drop = any(r["large_drop_review"] for r in report["reviews"] + report.get("ashram_total_change", []))
    return int(args.fail_on_errors and bool(report["quality_error_count"] or risky_drop))


if __name__ == "__main__":
    raise SystemExit(main())
