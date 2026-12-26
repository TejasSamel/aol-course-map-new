#!/usr/bin/env python3
"""Index VVMVP Ashram events and safely merge partial embedded-feed updates."""
from __future__ import annotations
import argparse, json, re, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import Any
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
REGISTRY_PATH = ROOT / "ashrams.json"
OUTPUT_PATH = ROOT / "ashram_programs.json"
BASE_URL = "https://programs.vvmvp.org"
SHARED_SOURCE_URL = f"{BASE_URL}/ashrams/bangalore/"
PILOT_NAMES = ["Bangalore Ashram", "Pune Ashram", "Rishikesh Ashram", "Rishikesh Swarg Dham (Ved Nikethan)"]
IST = ZoneInfo("Asia/Kolkata")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; AOLCourseFinder/1.0)", "Accept": "text/html,application/xhtml+xml"}
TIMEOUT = (15, 45)
MIN_SHARED_VVMVP_EVENTS = 20
MIN_SHARED_VVMVP_ASHRAM_COVERAGE = 0.5


def extract_event_list(html: str) -> dict[str, Any]:
    """Read every embedded feed object and choose the most complete snapshot."""
    candidates = []
    for marker in re.finditer(r"\bvar\s+vvmvp_event_list\s*=\s*", html):
        start = html.find("{", marker.end())
        if start < 0:
            continue
        depth, in_string, escaped, end = 0, False, False, None
        for pos in range(start, len(html)):
            char = html[pos]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = pos + 1
                    break
        if end is None:
            continue
        try:
            payload = json.loads(html[start:end])
        except (TypeError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict) or not isinstance(payload.get("ashrams"), list):
            continue
        raw_events = payload.get("events")
        if isinstance(raw_events, dict):
            events = list(raw_events.values())
        elif isinstance(raw_events, list):
            events = raw_events
        else:
            continue
        events = [event for event in events if isinstance(event, dict)]
        if not events:
            continue
        event_ids = [str(event.get("id") or "").strip() for event in events]
        if any(not event_id for event_id in event_ids) or len(event_ids) != len(set(event_ids)):
            continue
        payload["events"] = events
        candidates.append((len(events), marker.start(), payload))
    if not candidates:
        raise ValueError("No complete embedded VVMVP event-list object found")
    # A page may contain a short initial object and a later, fully loaded one.
    # Prefer the object with the most events; for equal sizes, take the last.
    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[-1][2]

def fetch_shared_feed(session: requests.Session) -> dict[str, Any]:
    """Fetch the page bootstrap, then its advertised REST endpoint if the page is partial."""
    response = session.get(SHARED_SOURCE_URL, timeout=TIMEOUT)
    response.raise_for_status()
    page_payload = extract_event_list(response.text)
    best_payload = page_payload
    endpoint = str(page_payload.get("url") or "").strip()
    nonce = str(page_payload.get("nonce") or "").strip()
    if len(page_payload["events"]) >= MIN_SHARED_VVMVP_EVENTS:
        return page_payload
    if not endpoint.startswith(BASE_URL + "/wp-json/"):
        return page_payload

    api_headers = {
        "Accept": "application/json",
        "Referer": SHARED_SOURCE_URL,
    }
    if nonce:
        api_headers["X-WP-Nonce"] = nonce
    try:
        api_response = session.get(endpoint, headers=api_headers, timeout=TIMEOUT)
        api_response.raise_for_status()
        api_data = api_response.json()
        candidates = [api_data]
        if isinstance(api_data, dict):
            for key in ("data", "payload", "result"):
                if isinstance(api_data.get(key), dict):
                    candidates.append(api_data[key])
        for candidate in candidates:
            wrapped = "var vvmvp_event_list = " + json.dumps(candidate, ensure_ascii=False) + ";"
            try:
                candidate_payload = extract_event_list(wrapped)
            except ValueError:
                continue
            if len(candidate_payload["events"]) > len(best_payload["events"]):
                best_payload = candidate_payload
    except (requests.RequestException, ValueError, json.JSONDecodeError) as exc:
        print(f"VVMVP REST fallback unavailable; keeping embedded page feed: {exc}", file=sys.stderr)
    return best_payload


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
        "ashram_name": ashram.get("_canonical_name") or ashram.get("ashram") or event.get("ashramName") or "",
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



MONTHS = {name.lower(): index for index, name in enumerate(
    ["January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November", "December"], 1)}
MONTHS.update({name[:3].lower(): index for index, name in enumerate(
    ["January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November", "December"], 1)})


def parse_linktree_dates(label: str, today):
    match = re.search(
        r"\b([A-Za-z]{3,9})\s*(\d{1,2})\s*[-–]\s*"
        r"(?:(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
        r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|"
        r"Dec(?:ember)?)\s*)?(\d{1,2})\b",
        label, re.I
    )
    if not match:
        raise ValueError(f"Could not read programme dates from Linktree label: {label!r}")
    start_month = MONTHS[match.group(1).lower()]
    start_day = int(match.group(2))
    end_month = MONTHS[(match.group(3) or match.group(1)).lower()]
    end_day = int(match.group(4))
    start_year = today.year + (1 if start_month < today.month else 0)
    start_date = datetime(start_year, start_month, start_day).date()
    end_year = start_year + (1 if end_month < start_month else 0)
    end_date = datetime(end_year, end_month, end_day).date()
    return start_date, end_date


def scrape_kailash_linktree(session, target, now):
    response = session.get(target["programs_url"], timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    refreshed, seen = [], set()
    headings = soup.find_all(["h2", "h3", "h4"])
    for heading in headings:
        heading_text = " ".join(heading.get_text(" ", strip=True).split())
        registration = None
        accommodation_url = ""
        for node in heading.find_all_next(["a", "h2", "h3", "h4"]):
            if node.name != "a":
                break
            label = " ".join(node.get_text(" ", strip=True).split())
            href = node.get("href", "").strip()
            # Pair links only within the same programme heading. Linktree
            # occasionally contains misspellings of "registration".
            if re.search(r"\bprogram\s+(?:registration|regsitration|regsitation)\b", label, re.I):
                if registration is None:
                    registration = (label, href)
                else:
                    break
            elif registration and not accommodation_url and re.search(r"\baccommodation\b", label, re.I):
                if re.fullmatch(r"https://(?:www\.)?vvki-programs\.org/\d+(?:/[^\s?#]*)?(?:[?#][^\s]*)?", href, re.I):
                    accommodation_url = href
        if not registration:
            continue
        label, url = registration
        if not url or not re.match(r"https?://(?:www\.)?aolt\.in/", url, re.I):
            continue
        start_date, end_date = parse_linktree_dates(label, now.date())
        if end_date < now.date():
            continue
        match = re.search(r"aolt\.in/([^/?#]+)", url, re.I)
        if not match:
            raise ValueError(f"Could not derive stable registration ID from {url}")
        event_id = match.group(1)
        # The official booking URLs use the same event ID as registration.
        # Discard a mispaired accommodation link instead of sending people to
        # the wrong retreat booking.
        if accommodation_url and not re.match(r"https://(?:www\.)?vvki-programs\.org/" + re.escape(event_id) + r"(?:[/?#]|$)", accommodation_url, re.I):
            accommodation_url = ""
        record_id = f"linktree:kailashashram:{event_id}"
        if record_id in seen:
            continue
        seen.add(record_id)

        lower_title = heading_text.casefold()
        if "happiness" in lower_title:
            course_type = "Happiness Program"
            teacher = re.sub(r"^Happiness Program\s*[-–:]?\s*", "", heading_text, flags=re.I)
        elif "sanyam" in lower_title:
            course_type = "Sanyam 2" if "2" in lower_title else "Sanyam 1"
            teacher = re.sub(r"^Sanyam\s*[12]\s*[-–:]?\s*", "", heading_text, flags=re.I)
        elif "amp" in lower_title:
            course_type = "Advance Meditation Program"
            teacher = re.sub(r"^(?:Malayalam\s+)?(?:Intensive\s+)?AMP\s*", "", heading_text, flags=re.I)
        else:
            course_type = heading_text
            teacher = ""

        date_label = f"{start_date.strftime('%d %B %Y')} – {end_date.strftime('%d %B %Y')}"
        course_name = f"{heading_text} ({date_label})"
        start_stamp = f"{start_date.isoformat()} 00:00"
        end_stamp = f"{end_date.isoformat()} 23:59"
        refreshed.append({
            "record_id": record_id,
            "event_id": event_id,
            "ashram_id": "linktree:kailashashram",
            "ashram_name": "Kailash Ashram, Dharamshala, Himachal Pradesh",
            "ashram_slug": "kailashashram",
            "city": target.get("city", "Dharamshala"),
            "state": "Himachal Pradesh",
            "address": "Village Gujrehra, Gopalpur, Palampur, Himachal Pradesh 176059, India",
            "course_name": course_name,
            "title": course_name,
            "course_type": course_type,
            "program": course_type,
            "teacher_name": teacher,
            "course_dates": {"start": start_stamp, "end": end_stamp},
            "event_start": start_stamp,
            "event_end": end_stamp,
            "workflow_status": "approved",
            "visibility": "public",
            "registration_status": "active",
            "registration_link": url,
            "registration_url": url,
            "accommodation_url": accommodation_url,
            "source_url": target["programs_url"],
            "ashram_page_url": target["programs_url"],
            "program_code": "AMP" if "amp" in lower_title else "",
            "category": course_type,
            "mode": "residential",
            "languages": [],
            "contact": "",
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
    if not refreshed:
        raise ValueError("No upcoming programme registration links with readable dates were found on Linktree")
    return refreshed



def arunachal_campus_venue(venue):
    """Only the actual venue, never the repeated organizer address, qualifies."""
    return bool(re.search(
        r"\bitanagar\s+ashram\b|\bj[ou]ll?ang\b|\bjully\s+basti\b|\bpagatara\b"
        r"|\bart\s+of\s+living\s+retreat\s+cent(?:er|re)\b.*\bitanagar\b",
        venue, re.I
    ))


def arunachal_date(text, year=None):
    match = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3,9})(?:\s+(\d{4}))?", text.strip())
    if not match:
        raise ValueError(f"Unrecognized Arunachal date: {text!r}")
    day, month, explicit_year = match.groups()
    return datetime(int(explicit_year or year), MONTHS[month.lower()], int(day)).date()


def scrape_arunachal_programmes(session, target, now):
    """Read the ASP.NET repeater's actual per-programme fields."""
    from hashlib import sha1
    response = session.get(target["programs_url"], timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    prefix = "MainContent_rptPrograms_"
    titles = soup.select(f'[id^="{prefix}lblProgramName_"]')
    if not titles:
        raise ValueError("Arunachal programme repeater not found; preserving previous records")

    refreshed, seen = [], set()
    off_campus = online = expired = 0
    for node in titles:
        suffix = node["id"].rsplit("_", 1)[-1]

        def field(name):
            element = soup.find(id=f"{prefix}{name}_{suffix}")
            return " ".join(element.get_text(" ", strip=True).split()) if element else ""

        title = node.get_text(" ", strip=True)
        venue = field("Label1")
        if not title or not venue:
            raise ValueError(f"Incomplete Arunachal programme/venue fields in card {suffix}")
        if re.search(r"\bonline\b|\bzoom\b|\bvirtual\b", title + " " + venue, re.I):
            online += 1
            continue
        if not arunachal_campus_venue(venue):
            off_campus += 1
            continue

        start_text, end_text = field("lblStartDate"), field("lblEndDate")
        end_date = arunachal_date(end_text)
        start_date = arunachal_date(start_text, end_date.year)
        if not re.search(r"\b\d{4}\b", start_text) and start_date.month > end_date.month:
            start_date = arunachal_date(start_text, end_date.year - 1)
        if start_date > end_date:
            raise ValueError(f"Invalid Arunachal programme date range in card {suffix}")
        if end_date < now.date():
            expired += 1
            continue

        def valid_time(value):
            return value if re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value) else ""

        start_time = valid_time(field("lblStartTime"))
        end_time = valid_time(field("lblEndTime"))
        start = start_date.isoformat() + (" " + start_time if start_time else "")
        end = end_date.isoformat() + (" " + end_time if end_time else "")
        course_type = title
        if re.search(r"happiness", title, re.I):
            course_type = "Happiness Program"
        elif re.search(r"advanc(?:ed|e) meditation|\bAMC\b|\bAMP\b", title, re.I):
            course_type = "Advance Meditation Program"
        elif re.search(r"\bDSN\b|dynamism", title, re.I):
            course_type = "DSN"
        elif re.search(r"sahaj", title, re.I):
            course_type = "Sahaj Samadhi"
        stable = "|".join([title.casefold(), start_date.isoformat(), end_date.isoformat(), venue.casefold()])
        event_id = "arunachal-" + sha1(stable.encode("utf-8")).hexdigest()[:12]
        if event_id in seen:
            continue
        seen.add(event_id)

        contact = ", ".join(filter(None, [field("lblContact1"), field("lblContact2")]))
        programme_type = field("lblProgramType")
        # Register is an ASP.NET POST button, not a static per-event URL.
        # Never invent a direct registration address; the map has the official
        # listing as its separate Ashram details link.
        refreshed.append({
            "record_id": f"arunachal:itanagar:{event_id}",
            "event_id": event_id, "ashram_id": "arunachal:itanagar",
            "ashram_name": "Itanagar Ashram", "ashram_slug": "itanagar",
            "city": "Itanagar", "state": "Arunachal Pradesh", "address": venue,
            "course_name": title, "title": title, "course_type": course_type,
            "program": course_type, "teacher_name": field("Label3"),
            "start_date": start_date.isoformat(), "end_date": end_date.isoformat(),
            "course_dates": {"start": start, "end": end},
            "event_start": start, "event_end": end,
            "workflow_status": "approved", "visibility": "public",
            "registration_status": "active", "registration_link": "", "registration_url": "",
            "source_url": target["programs_url"], "ashram_page_url": target["programs_url"],
            "category": course_type,
            "mode": "residential" if programme_type.casefold() == "residential" else "in-person",
            "programme_type_source": programme_type,
            "weekday_timings": " – ".join(filter(None, [start_time, end_time])),
            "duration": field("lblDuration"), "contact": contact, "currency": "INR",
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
    print(f"Arunachal listing: {len(titles)} cards; {online} online, {off_campus} off campus, {expired} expired, {len(refreshed)} campus programmes")
    # A correctly parsed listing with no actual Ashram courses is a valid
    # zero, unlike an unrecognized/missing listing which raises above.
    return refreshed


def scrape_siliguri_manonmani(session, target, now):
    """Use the Manonmani on-campus cards and their official event detail pages."""
    from urllib.parse import parse_qs, urljoin, urlparse

    hub_url = target["programs_url"]
    response = session.get(hub_url, timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.select("section#programs article.pc")
    if not cards:
        raise ValueError("Manonmani campus programme cards not found; previous records preserved")

    refreshed, seen = [], set()
    for card in cards:
        heading = card.find("h3")
        date_node = card.select_one("[data-start][data-end]")
        anchor = card.select_one("a.cta[href]")
        if not heading or not date_node or not anchor:
            raise ValueError("Incomplete Manonmani campus card")
        heading_text = heading.get_text(" ", strip=True)
        # The wellness card advertises several optional 5/7/10-day stays;
        # the yoga conclave is a conference, not a course. Neither should be
        # represented as one dated AMP/SSY course.
        if re.search(r"winter\s+wellness\s+retreat|\bconclave\b", heading_text, re.I):
            continue

        link = urljoin(hub_url, anchor["href"])
        parsed = urlparse(link)
        path_match = re.fullmatch(r"/in-en/program/(\d+)/?", parsed.path)
        if (parsed.scheme != "https" or parsed.hostname not in {"www.artofliving.org", "artofliving.org"}
                or not path_match):
            # Unknown dated course card: fail closed, do not silently discard
            # a future same-host registration format or an unrelated link.
            raise ValueError(f"Unrecognized Manonmani course destination: {heading_text}")
        program_id = path_match.group(1)
        if program_id in seen:
            continue
        seen.add(program_id)
        start_date = datetime.fromisoformat(date_node["data-start"]).date()
        end_date = datetime.fromisoformat(date_node["data-end"]).date()
        if end_date < start_date:
            raise ValueError(f"Invalid Manonmani date range for {program_id}")
        if end_date < now.date():
            continue

        detail = session.get(link, timeout=TIMEOUT)
        detail.raise_for_status()
        detail_soup = BeautifulSoup(detail.text, "html.parser")
        events = []
        for script in detail_soup.find_all("script", type="application/ld+json"):
            try:
                obj = json.loads(script.string or script.get_text())
            except (TypeError, ValueError):
                continue
            nodes = obj if isinstance(obj, list) else [obj]
            for item in nodes:
                if not isinstance(item, dict):
                    continue
                graph = item.get("@graph")
                for candidate in ([item] + graph if isinstance(graph, list) else [item]):
                    if isinstance(candidate, dict) and candidate.get("@type") == "Event":
                        events.append(candidate)
        matching = [event for event in events if
                    str(event.get("startDate", ""))[:10] == start_date.isoformat()
                    and str(event.get("endDate", ""))[:10] == end_date.isoformat()]
        if len(matching) != 1:
            raise ValueError(f"Could not verify event dates against official detail page {program_id}")
        event = matching[0]
        if str(event.get("eventStatus", "")).endswith("EventCancelled"):
            continue
        if (not str(event.get("eventStatus", "")).endswith("EventScheduled") or
                not str(event.get("eventAttendanceMode", "")).endswith("OfflineEventAttendanceMode")):
            raise ValueError(f"Event {program_id} is not verified as scheduled/in-person")
        location = event.get("location") or {}
        postal = location.get("address") or {}
        venue = str(location.get("name") or postal.get("streetAddress") or "")
        if not re.search(r"siliguri\s+ashram|manonmani\s+mantap", venue, re.I):
            raise ValueError(f"Event {program_id} is not verified at Siliguri Ashram")
        address = ", ".join(filter(None, [venue, postal.get("addressLocality"),
                                          postal.get("addressRegion"), postal.get("postalCode")]))
        title = str(event.get("name") or "").strip()
        if not title:
            raise ValueError(f"Missing official event title {program_id}")
        course_type = "Advance Meditation Program" if re.search(r"\bAMP\b|advanc(?:ed|e) meditation", title, re.I) else title
        performers = event.get("performer") or []
        if isinstance(performers, dict):
            performers = [performers]
        teacher = "; ".join(str(person["name"]) for person in performers
                            if isinstance(person, dict) and person.get("name"))
        registration_url = ""
        for a in detail_soup.find_all("a", href=True):
            url = urljoin(link, a["href"])
            reg = urlparse(url)
            if (reg.scheme == "https" and reg.hostname in {"www.artofliving.online", "artofliving.online"}
                    and reg.path == "/registration.php"
                    and parse_qs(reg.query).get("event_id") == [program_id]):
                registration_url = url
                break
        if not registration_url:
            raise ValueError(f"Official registration link missing for Siliguri {program_id}")
        languages = []
        lang_codes = {"EN": "English", "हि": "Hindi", "ব": "Bengali", "ने": "Nepali"}
        for item in card.select(".langs span"):
            lang = lang_codes.get(item.get_text(strip=True))
            if lang and lang not in languages:
                languages.append(lang)
        offer = event.get("offers") or {}
        contribution = f"{offer.get('priceCurrency', 'INR')} {offer['price']}" if isinstance(offer, dict) and offer.get("price") else ""
        event_id = f"manonmani-{program_id}"
        refreshed.append({
            "record_id": f"manonmani:siliguri:{program_id}",
            "event_id": event_id, "ashram_id": "manonmani:siliguri",
            "ashram_name": "Siliguri Ashram", "ashram_slug": "siliguri",
            "city": "Siliguri", "state": "West Bengal", "address": address,
            "course_name": title, "title": title, "course_type": course_type,
            "program": course_type, "teacher_name": teacher,
            "start_date": start_date.isoformat(), "end_date": end_date.isoformat(),
            "course_dates": {"start": start_date.isoformat(), "end": end_date.isoformat()},
            "event_start": start_date.isoformat(), "event_end": end_date.isoformat(),
            "workflow_status": "approved", "visibility": "public",
            "registration_status": "active", "registration_link": registration_url,
            "registration_url": registration_url, "source_url": hub_url,
            "ashram_page_url": hub_url, "programme_detail_url": link,
            "category": course_type, "mode": "in-person", "languages": languages,
            "contribution": contribution, "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
    print(f"Manonmani campus listing: {len(cards)} cards; {len(refreshed)} verified dated in-person courses")
    return refreshed


def is_ongoing_record(record, now):
    """Keep a previously verified on-campus event through its active end date."""
    try:
        dates = record["course_dates"]
        start = datetime.fromisoformat(dates["start"])
        end = datetime.fromisoformat(dates["end"])
        if len(dates["end"]) == 10:
            end = end.replace(hour=23, minute=59, second=59)
        start = start.replace(tzinfo=IST) if start.tzinfo is None else start
        end = end.replace(tzinfo=IST) if end.tzinfo is None else end
        return start <= now <= end
    except (KeyError, TypeError, ValueError):
        return False


def same_course_dates(left, right):
    if left.get("record_id") == right.get("record_id"):
        return True
    left_teacher = str(left.get("teacher_name") or "").strip().casefold()
    right_teacher = str(right.get("teacher_name") or "").strip().casefold()
    return (
        (not left_teacher or not right_teacher or left_teacher == right_teacher)
        and str(left.get("course_type") or "").casefold() == str(right.get("course_type") or "").casefold()
        and all(str(left.get("course_dates", {}).get(k, ""))[:10] ==
                str(right.get("course_dates", {}).get(k, ""))[:10] for k in ("start", "end"))
    )


def replace_source_partition(existing, refreshed, name, now, venue_check=None):
    """Replace one verified campus snapshot, retaining an already-running course."""
    previous = [r for r in existing if str(r.get("ashram_name", "")).split(",")[0].strip().casefold() == name.casefold()]
    other = [r for r in existing if r not in previous]
    ongoing = [
        r for r in previous
        if is_ongoing_record(r, now)
        and (venue_check is None or venue_check(str(r.get("address", ""))))
        and not any(same_course_dates(r, candidate) for candidate in refreshed)
    ]
    return other + refreshed + ongoing, len(ongoing)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ashram", action="append", dest="ashrams")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--include-past", action="store_true")
    args = parser.parse_args()

    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    targets = [
        item for item in registry
        if item.get("active_for_index", True)
        and (args.all
        or (args.ashrams and item["name"] in args.ashrams)
        or (not args.ashrams and not args.all and item["name"] in PILOT_NAMES))
    ]
    if not targets:
        print("No matching Ashram registry entries selected.", file=sys.stderr)
        return 2

    session = requests.Session()
    session.headers.update(HEADERS)
    dataset = load_dataset()
    existing = dataset["records"]
    statuses = dataset["ashram_status"]
    now = datetime.now(IST)
    successes = failures = skipped = 0

    # Standalone source adapters may be refreshed without contacting VVMVP.
    # A full run still validates the complete shared feed before any writes.
    if any(t.get("programs_url", "").startswith(BASE_URL + "/ashrams/") for t in targets):
        shared_payload = fetch_shared_feed(session)
        active_vvmvp = [
            item for item in registry
            if item.get("active_for_index", True)
            and item.get("programs_url", "").startswith(BASE_URL + "/ashrams/")
        ]
        metadata_by_slug = {}
        for item in shared_payload["ashrams"]:
            metadata_by_slug.setdefault(str(item.get("slug") or "").strip().casefold(), []).append(item)
        event_ashram_ids = {
            str(event.get("ashram_id") or "").strip()
            for event in shared_payload["events"]
            if isinstance(event, dict)
        }
        covered_slugs = set()
        for target in active_vvmvp:
            slug = slug_from_url(target["programs_url"]).casefold()
            candidates = metadata_by_slug.get(slug, [])
            if any(str(candidate.get("id") or "").strip() in event_ashram_ids for candidate in candidates):
                covered_slugs.add(slug)
        required_coverage = max(
            2,
            int(len(active_vvmvp) * MIN_SHARED_VVMVP_ASHRAM_COVERAGE + 0.999),
        )
        if len(shared_payload["events"]) < MIN_SHARED_VVMVP_EVENTS or len(covered_slugs) < required_coverage:
            raise ValueError(
                "Shared VVMVP feed is incomplete; refusing to replace any Ashram data. "
                f"Received {len(shared_payload['events'])} events covering {len(covered_slugs)} "
                f"of {len(active_vvmvp)} active VVMVP Ashrams; require at least "
                f"{MIN_SHARED_VVMVP_EVENTS} events and {required_coverage} Ashrams."
            )
        shared_programs = {
            str(item.get("id")): item
            for item in (shared_payload.get("programs") or [])
            if isinstance(item, dict)
        }
        shared_languages = {
            str(item.get("id")): str(item.get("language"))
            for item in (shared_payload.get("languages") or [])
            if isinstance(item, dict)
        }
        print(
            f"Loaded shared VVMVP feed: {len(shared_payload['events'])} events, "
            f"{len(shared_payload['ashrams'])} Ashrams"
        )

    for target in targets:
        name, page_url = target["name"], target["programs_url"]
        if "manonmani.org/pms/links" in page_url.casefold():
            try:
                refreshed = scrape_siliguri_manonmani(session, target, now)
                existing, ongoing_count = replace_source_partition(existing, refreshed, name, now)
                statuses[name] = {
                    "status": "success",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "upcoming_public_approved_records": len(refreshed),
                    "ongoing_preserved_records": ongoing_count,
                    "adapter": "manonmani_pms_links",
                }
                successes += 1
                print(f"OK {name}: {len(refreshed)} upcoming in-person programmes; {ongoing_count} ongoing preserved")
            except Exception as exc:
                failures += 1
                statuses[name] = {
                    "status": "failed_preserved_previous",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "error": str(exc),
                }
                print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)
            continue

        if "artoflivingarunachal.in" in page_url.casefold():
            try:
                refreshed = scrape_arunachal_programmes(session, target, now)
                existing, ongoing_count = replace_source_partition(
                    existing, refreshed, name, now, arunachal_campus_venue
                )
                statuses[name] = {
                    "status": "success",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "upcoming_public_approved_records": len(refreshed),
                    "ongoing_preserved_records": ongoing_count,
                    "adapter": "arunachal_in_person_listing",
                }
                successes += 1
                print(f"OK {name}: {len(refreshed)} upcoming in-person programmes; {ongoing_count} ongoing preserved")
            except Exception as exc:
                failures += 1
                statuses[name] = {
                    "status": "failed_preserved_previous",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "error": str(exc),
                }
                print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)
            continue

        if "linktr.ee/kailashashram" in page_url.casefold():
            try:
                refreshed = scrape_kailash_linktree(session, target, now)
                existing = [
                    record for record in existing
                    if not str(record.get("record_id", "")).startswith("linktree:kailashashram:")
                ]
                existing.extend(refreshed)
                statuses[name] = {
                    "status": "success",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "upcoming_public_approved_records": len(refreshed),
                    "adapter": "linktree",
                }
                successes += 1
                print(f"OK {name}: {len(refreshed)} upcoming public programmes from Linktree")
            except Exception as exc:
                failures += 1
                statuses[name] = {
                    "status": "failed_preserved_previous",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "error": str(exc),
                }
                print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)
            continue

        if not page_url.startswith(BASE_URL + "/"):
            statuses[name] = {
                "status": "skipped_unsupported_source",
                "source_url": page_url,
                "checked_at": now.isoformat(timespec="seconds"),
                "note": "This Ashram uses a different website; it needs a source-specific adapter.",
            }
            skipped += 1
            print(f"SKIP {name}: unsupported source {page_url}")
            continue

        try:
            payload = shared_payload

            slug = slug_from_url(page_url).casefold()
            metadata = [
                item for item in payload["ashrams"]
                if str(item.get("slug") or "").strip().casefold() == slug
            ]
            if len(metadata) > 1:
                # Some VVMVP payloads contain duplicate slug metadata. Resolve
                # only when the existing dataset identifies one clear Ashram ID.
                scored = []
                for candidate in metadata:
                    candidate_id = str(candidate.get("id") or "").strip()
                    feed_count = sum(
                        1 for event in payload["events"]
                        if str(event.get("ashram_id") or "").strip() == candidate_id
                    )
                    known_count = sum(
                        1 for record in existing
                        if str(record.get("ashram_id") or "").strip() == candidate_id
                    )
                    scored.append(((feed_count, known_count), candidate))
                scored.sort(key=lambda item: item[0], reverse=True)
                if not scored or scored[0][0] == (0, 0) or (
                    len(scored) > 1 and scored[0][0] == scored[1][0]
                ):
                    raise ValueError(
                        f"Ambiguous Ashram metadata for slug {slug!r}; "
                        f"the shared feed and existing records do not identify one clear ID."
                    )
                metadata = [scored[0][1]]
            if not metadata:
                raise ValueError(f"No Ashram metadata record found for slug {slug!r}")
            ashram = dict(metadata[0])
            ashram["_canonical_name"] = target["name"]
            aid = str(ashram.get("id") or "").strip()
            if not aid:
                raise ValueError(f"Ashram metadata for {slug!r} has no ID")

            source_events = [
                event for event in payload["events"]
                if isinstance(event, dict)
                and str(event.get("ashram_id") or "").strip() == aid
            ]
            previous_for_ashram = [
                record for record in existing
                if str(record.get("ashram_id") or "").strip() == aid
            ]

            programs = shared_programs
            languages = shared_languages

            refreshed, seen = [], set()
            invalid_date_records = 0
            for event in source_events:
                start_dt = parse_dt(event.get("event_start"))
                if not args.include_past and (start_dt is None or start_dt < now):
                    continue
                if str(event.get("visibility_mode") or "").strip().casefold() != "public":
                    continue
                status = str(event.get("last_status") or "").strip().casefold()
                if status not in {"approved", "published", "active", "pushed_to_gws"}:
                    continue
                end_dt = parse_dt(event.get("event_end"))
                if start_dt is None or end_dt is None or end_dt < start_dt:
                    invalid_date_records += 1
                    continue
                record = clean_record(
                    event, ashram, programs, languages, page_url, page_url
                )
                if record["record_id"] not in seen:
                    seen.add(record["record_id"])
                    refreshed.append(record)

            # The validated shared VVMVP payload is the current snapshot for all
            # Ashrams. Replace this Ashram partition so disappeared/expired events
            # do not linger as stale map records. Other-source Ashrams are untouched.
            merged_by_id = {record["record_id"]: record for record in refreshed}
            existing = [
                record for record in existing
                if str(record.get("ashram_id") or "").strip() != aid
            ]
            existing.extend(merged_by_id.values())
            statuses[name] = {
                "status": "success",
                "ashram_id": aid,
                "slug": slug,
                "source_url": page_url,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "events_seen_for_ashram": len(source_events),
                "incoming_upcoming_public_approved_records": len(refreshed),
                "invalid_date_records_skipped": invalid_date_records,
                "replaced_previous_records": len(previous_for_ashram),
                "merged_upcoming_public_approved_records": len(merged_by_id),
                "page_event_count": len(payload["events"]),
                "page_ashram_count": len(payload["ashrams"]),
            }
            successes += 1
            print(
                f"OK {name} (ID {aid}, slug {slug}): "
                f"{len(source_events)} source events; {len(refreshed)} incoming public approved; "
                f"{len(merged_by_id)} retained/merged records"
            )
        except Exception as exc:
            failures += 1
            statuses[name] = {
                "status": "failed_preserved_previous",
                "source_url": page_url,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "error": str(exc),
            }
            print(f"FAIL {name}; previous records retained: {exc}", file=sys.stderr)

    dataset["records"] = sorted(
        existing,
        key=lambda record: (
            str(record.get("ashram_name", "")).casefold(),
            str(record.get("event_start") or record.get("course_dates", {}).get("start", "")),
            str(record.get("record_id", record.get("event_id", ""))),
        ),
    )
    dataset["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    dataset["record_count"] = len(dataset["records"])
    dataset["ashram_status"] = statuses
    OUTPUT_PATH.write_text(
        json.dumps(dataset, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Finished: {successes} Ashrams refreshed, {skipped} skipped, "
        f"{failures} failures; {len(dataset['records'])} total records."
    )
    # Commit successful source updates even when unrelated Ashrams fail; their previous snapshots remain intact.
    return 1 if failures and not successes else 0


if __name__ == "__main__":
    raise SystemExit(main())
