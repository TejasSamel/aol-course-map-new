#!/usr/bin/env python3
"""Index VVMVP Ashram events and safely merge partial embedded-feed updates."""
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
# Vasad's registry links to a different booking platform. Its known VVMVP
# campus page remains a separate candidate source; never change the map URL.
VVMVP_FEED_OVERRIDES = {"Vasad Ashram": f"{BASE_URL}/ashrams/vasad/"}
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
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(str(value), fmt).replace(tzinfo=IST)
        except ValueError:
            continue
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
    from bs4 import BeautifulSoup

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



def scrape_arunachal_programmes(session, target, now):
    """Extract Itanagar in-person events from the actual HTML programme cards."""
    from bs4 import BeautifulSoup

    response = session.get(target["programs_url"], timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return parse_arunachal_programme_text(soup.get_text("\n"), target, now)


def parse_arunachal_programme_text(text, target, now):
    """Parse numbered, individually scoped programme blocks (no page-wide venue guesses)."""
    from hashlib import sha1

    date_pattern = re.compile(
        r"\b(\d{1,2})\s+([A-Za-z]{3,9})\s*[-–]\s*"
        r"(\d{1,2})\s+([A-Za-z]{3,9})\s+(\d{4})\b", re.I
    )
    # Parse each numbered programme independently from the rendered page text.
    # Ancestor-based card detection is unreliable on this site's nested layout:
    # it can group several programmes together, so one online listing then causes
    # valid in-person programmes in the same wrapper to be discarded.
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    headings = list(re.finditer(r"(?m)^[ \t]*\d+\.[ \t]*(?=\D)", text))
    cards = []
    for index, heading in enumerate(headings):
        block_end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        block = text[heading.end():block_end].strip()
        if (date_pattern.search(block)
                and re.search(r"Instructor\s*\(s\)", block, re.I)
                and re.search(r"Program\s+Type", block, re.I)
                and re.search(r"Address", block, re.I)):
            cards.append(block)

    if not cards:
        raise ValueError("No independently parsed programme blocks found on Itanagar registration page")

    refreshed = []
    for block in cards:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        # The source marks online events in the title and/or venue ("On Zoom App").
        if re.search(r"\bonline\b|\bzoom\b", block, re.I):
            continue

        date_match = date_pattern.search(block)
        if not date_match:
            continue
        start_day, start_month_name, end_day, end_month_name, end_year = date_match.groups()
        start_month = MONTHS.get(start_month_name.lower())
        end_month = MONTHS.get(end_month_name.lower())
        if not start_month or not end_month:
            continue
        try:
            end_date = datetime(int(end_year), end_month, int(end_day)).date()
            start_year = int(end_year) - (1 if start_month > end_month else 0)
            start_date = datetime(start_year, start_month, int(start_day)).date()
        except ValueError:
            continue
        if end_date < now.date() or end_date < start_date:
            continue

        def field(pattern):
            match = re.search(pattern + r"\s*:?\s*([^\r\n]+)", block, re.I)
            return " ".join(match.group(1).split()) if match else ""

        instructor = field(r"Instructor\s*\(s\)")
        time_text = field(r"Time")
        duration = field(r"Duration")
        programme_type = field(r"Program\s+Type")
        address = field(r"Address")
        contact = field(r"Contact")
        donation = field(r"(?:Donation|Contribution)")

        # Remove list numbering from the first title line. Some site versions
        # render the title without a numeric prefix, so use a conservative
        # course-title fallback if the card starts with decorative text.
        title = re.sub(r"^\s*\d+\.\s*", "", lines[0]).strip()
        if not re.search(r"happiness|meditation|sahaj|dsn|yoga|wellness|intuition|course|program", title, re.I):
            title = next((line for line in lines
                          if re.search(r"happiness|meditation|sahaj|dsn|yoga|wellness|intuition|course|program", line, re.I)), title)
        date_line_index = next((i for i, line in enumerate(lines) if date_pattern.search(line)), len(lines))
        venue = next((line for line in lines[1:date_line_index]
                      if not re.search(r"^(Instructor|Time|Duration|Program Type|Address|Contact|Donation|Contribution)\b", line, re.I)), "")

        # The site repeats its administrative Itanagar address under events
        # in other towns. Require the actual venue to identify the Ashram.
        if not re.search(r"\bashram\b|\bretreat\s+cent(?:er|re)\b", venue, re.I):
            continue
        if not re.search(r"Itanagar|Jollang|Pagatara|Jully", venue + " " + address, re.I):
            continue

        stable = "|".join([title.casefold(), start_date.isoformat(), end_date.isoformat(), venue.casefold()])
        event_id = "arunachal-" + sha1(stable.encode("utf-8")).hexdigest()[:12]
        course_type = title
        if re.search(r"happiness", title, re.I):
            course_type = "Happiness Program"
        elif re.search(r"advanced meditation|\bAMC\b|\bAMP\b", title, re.I):
            course_type = "Advance Meditation Program"
        elif re.search(r"\bDSN\b|dynamism", title, re.I):
            course_type = "DSN"
        elif re.search(r"sahaj", title, re.I):
            course_type = "Sahaj Samadhi"

        # The listing uses form controls rather than verified event links.
        # Keep its source URL, but do not label it a direct registration URL.
        registration_url = ""

        refreshed.append({
            "record_id": f"arunachal:itanagar:{event_id}",
            "event_id": event_id,
            "ashram_id": "arunachal:itanagar",
            "ashram_name": "Itanagar Ashram, Itanagar, Arunachal Pradesh",
            "ashram_slug": "itanagar",
            "city": "Itanagar",
            "state": "Arunachal Pradesh",
            "address": venue or address or "Itanagar Ashram, Jollang Road, Itanagar, Arunachal Pradesh",
            "course_name": title,
            "title": title,
            "course_type": course_type,
            "program": course_type,
            "teacher_name": instructor,
            "teachers": instructor,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "course_dates": {"start": f"{start_date.isoformat()} 00:00", "end": f"{end_date.isoformat()} 23:59"},
            "event_start": f"{start_date.isoformat()} 00:00",
            "event_end": f"{end_date.isoformat()} 23:59",
            "workflow_status": "approved",
            "visibility": "public",
            "registration_status": "active",
            "registration_link": registration_url,
            "registration_url": registration_url,
            "register_url": registration_url,
            "source_url": target["programs_url"],
            "ashram_page_url": target["programs_url"],
            "category": course_type,
            "mode": "residential" if re.search(r"\bresidential\b", programme_type, re.I) and not re.search(r"\bnon-residential\b", programme_type, re.I) else "in-person",
            "programme_type_source": programme_type,
            "weekday_timings": time_text,
            "duration": duration,
            "contact": contact,
            "phone": re.sub(r"[^0-9, +]", "", contact),
            "course_fee": re.sub(r"[^0-9.]", "", donation),
            "currency": "INR",
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })

    if not refreshed:
        raise ValueError("No upcoming in-person Itanagar programmes found after excluding online/Zoom events")
    return refreshed


def scrape_siliguri_manonmani(session, target, now):
    """Extract individual dated programme cards from the Manonmani homepage."""
    from bs4 import BeautifulSoup
    from hashlib import sha1
    from urllib.parse import parse_qs, urljoin, urlparse

    hub_url = target["programs_url"]
    response = session.get(hub_url, timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    hub_host = urlparse(hub_url).netloc.casefold()

    # The PMS homepage is a carousel: the event title/date/venue may live in
    # the card wrapper, while the anchor contains only "Reserve your place".
    # Inspect each linked card rather than treating CTA text as the title.
    cards = []
    seen_links = set()
    for anchor in soup.find_all("a", href=True):
        # A navigation or language link must never inherit the course title
        # and dates from a shared page ancestor. Only programme CTAs qualify.
        cta = " ".join(anchor.get_text(" ", strip=True).split())
        if not re.search(r"\b(?:register(?:\s+now)?|registration|reserve(?:\s+your)?\s+(?:place|seat|spot)|book(?:\s+your)?\s+(?:place|seat|spot))\b", cta, re.I):
            continue
        if anchor.find_parent(["nav", "header", "footer"]):
            continue
        raw_href = anchor["href"].strip()
        if not raw_href or raw_href.startswith("#"):
            continue
        href = urljoin(hub_url, raw_href)
        if not href.startswith(("http://", "https://")):
            continue
        parsed = urlparse(href)
        query = parse_qs(parsed.query)
        if parsed.netloc.casefold() != hub_host or href.rstrip("/") == hub_url.rstrip("/"):
            continue
        if parsed.fragment or "lang" in query or "course_interest" in query.get("page", []):
            continue
        if href in seen_links:
            continue

        node = anchor
        best_text = ""
        for _ in range(5):
            if node is None or node.name in ("html", "body", "main", "nav", "header", "footer"):
                break
            text = " ".join(node.get_text(" ", strip=True).split())
            # Prefer the smallest ancestor that contains a dated course title.
            if text and re.search(
                r"\b20\d{2}\b", text
            ) and re.search(
                r"advanced meditation|happiness|sahaj|blessings|sri sri yoga|"
                r"\bamp\b|\bdsn\b|medha|utkarsh|intuition|art excel|"
                r"\bkyc\b|\bkyt\b|\byltp\b|\bwltp\b",
                text, re.I
            ):
                best_text = text
                break
            node = node.parent
        if best_text:
            seen_links.add(href)
            cards.append((href, best_text))

    # Parse explicit date ranges in card text. Do not infer dates from unrelated
    # page-wide text (the hub also contains non-event copy and other sections).
    date_re = re.compile(
        r"\b(\d{1,2})\s*[-–]\s*(\d{1,2})\s+"
        r"(January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+(20\d{2})\b", re.I
    )
    date_re_long = re.compile(
        r"\b(\d{1,2})\s*[-–]\s*(\d{1,2})\s+"
        r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*"
        r"\s+(20\d{2})\b", re.I
    )
    month_map = {name.casefold(): number for number, name in enumerate(
        ["", "January", "February", "March", "April", "May", "June",
         "July", "August", "September", "October", "November", "December"]
    ) if name}

    refreshed, seen_events = [], set()
    for href, card_text in cards:
        match = date_re.search(card_text) or date_re_long.search(card_text)
        if not match:
            continue
        first, last, month_text, year = match.groups()
        month_key = month_text[:3].casefold()
        month_number = next((n for name, n in month_map.items() if name.startswith(month_key)), None)
        if not month_number:
            continue
        try:
            start_date = datetime(int(year), month_number, int(first)).date()
            end_date = datetime(int(year), month_number, int(last)).date()
        except ValueError:
            continue
        if end_date < start_date or end_date < now.date():
            continue

        # Course title is extracted from the card, not from the CTA label.
        title_match = re.search(
            r"(Advanced\s+Meditation\s+Program|AMP(?:\s+4\s+Days)?|"
            r"Happiness\s+Program|Sahaj\s+Samadhi(?:\s+Dhyan\s+Yoga)?|"
            r"DSN|Dynamism\s+for\s+Self\s+and\s+Nation|"
            r"Sri\s+Sri\s+Yoga|Blessings(?:\s+Program)?|Medha|Utkarsh|"
            r"Intuition\s+Process|Art\s+Excel|KYC|KYT|YLTP|WLTP)",
            card_text, re.I
        )
        if not title_match:
            continue
        title = " ".join(title_match.group(0).split())
        if re.search(r"advanced\s+meditation|\bamp\b", title, re.I):
            course_type = "Advance Meditation Program"
            title = "AMP 4 Days" if "4 days" in card_text.casefold() else "AMP"
        elif re.search(r"happiness", title, re.I):
            course_type, title = "Happiness Program", "Happiness Program"
        elif re.search(r"sahaj", title, re.I):
            course_type, title = "Sahaj Samadhi", "Sahaj Samadhi"
        elif re.search(r"\bdsn\b|dynamism", title, re.I):
            course_type, title = "DSN", "DSN"
        elif re.search(r"sri sri yoga", title, re.I):
            course_type, title = "Sri Sri Yoga", "Sri Sri Yoga"
        elif re.search(r"blessings", title, re.I):
            course_type, title = "Blessings Program", "Blessings Program"
        else:
            course_type = title

        # Follow the event URL to collect venue, teacher, languages, price and
        # any explicit registration destination. The card remains the source
        # of the date/title if the detail page is unavailable.
        detail_text = ""
        detail_soup = None
        try:
            detail = session.get(href, timeout=TIMEOUT)
            detail.raise_for_status()
            detail_soup = BeautifulSoup(detail.text, "html.parser")
            detail_text = detail_soup.get_text("\n", strip=True)
        except Exception:
            pass
        combined = card_text + "\n" + detail_text
        if re.search(r"\bonline\b|\bzoom\b|\bvirtual\b", combined, re.I):
            continue

        def field(pattern):
            m = re.search(pattern + r"\s*:?\s*([^\r\n]+)", detail_text, re.I)
            return " ".join(m.group(1).split()) if m else ""

        venue = field(r"(?:Venue|Location|Address)")
        if not venue:
            venue = "Art of Living Siliguri Ashram, Chhotu Paturam Jote, Siliguri, Kawakhari, West Bengal, India, 734012"
        if not re.search(r"siliguri", venue, re.I):
            continue

        teacher = field(r"(?:Teacher|Instructor|Facilitator)")
        if not teacher:
            teacher_match = re.search(r"\bWith\s+([A-Z][A-Za-z .'-]{2,50})", card_text)
            teacher = teacher_match.group(1).strip() if teacher_match else ""
        languages = []
        for lang in ("English", "Hindi", "Bengali", "Nepali"):
            if re.search(r"\b" + lang + r"\b", combined, re.I):
                languages.append(lang)
        price_match = re.search(r"(?:INR|₹)\s*([\d,]+(?:\.\d{1,2})?)", combined, re.I)
        contribution = "INR " + price_match.group(1).replace(",", "") if price_match else ""

        # Only use a distinct event/detail URL as a registration destination.
        registration_url = href
        stable = "|".join([course_type.casefold(), start_date.isoformat(), end_date.isoformat(), href])
        event_id = "manonmani-" + sha1(stable.encode("utf-8")).hexdigest()[:12]
        if event_id in seen_events:
            continue
        seen_events.add(event_id)

        refreshed.append({
            "record_id": f"manonmani:siliguri:{event_id}",
            "event_id": event_id,
            "ashram_id": "manonmani:siliguri",
            "ashram_name": "Siliguri Ashram",
            "ashram_slug": "siliguri",
            "city": "Siliguri",
            "state": "West Bengal",
            "address": venue,
            "course_name": title,
            "title": title,
            "course_type": course_type,
            "program": course_type,
            "teacher_name": teacher,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "course_dates": {"start": f"{start_date.isoformat()} 00:00", "end": f"{end_date.isoformat()} 23:59"},
            "event_start": f"{start_date.isoformat()} 00:00:00",
            "event_end": f"{end_date.isoformat()} 23:59:00",
            "workflow_status": "approved",
            "visibility": "public",
            "registration_status": "active",
            "registration_link": registration_url,
            "registration_url": registration_url,
            "source_url": hub_url,
            "ashram_page_url": hub_url,
            "category": course_type,
            "mode": "in-person",
            "languages": languages,
            "contribution": contribution,
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })

    if not refreshed:
        raise ValueError(
            "No upcoming dated Siliguri programme cards found on Manonmani homepage; "
            "existing verified records preserved"
        )
    return refreshed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ashram", action="append", dest="ashrams")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--include-past", action="store_true")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH,
                        help="Write a candidate snapshot here; baseline is still read from the original dataset.")
    args = parser.parse_args()

    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    # Keep previously excluded campuses outside active refresh scope.
    # Their stored historical records are not deleted by this candidate run.
    excluded = {"Sri Sri University", "Amravati Ashram"}
    targets = [
        item for item in registry
        if item["name"] not in excluded and (
            args.all
            or (args.ashrams and item["name"] in args.ashrams)
            or (not args.ashrams and not args.all and item["name"] in PILOT_NAMES)
        )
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

    # Each VVMVP page may expose only that campus's programmes. Fetch each
    # independently so a missing or malformed page cannot block other sources.
    for target in targets:
        name, page_url = target["name"], target["programs_url"]
        if "manonmani.org/pms/links" in page_url.casefold():
            try:
                refreshed = scrape_siliguri_manonmani(session, target, now)
                existing = [
                    record for record in existing
                    if not str(record.get("record_id", "")).startswith("manonmani:siliguri:")
                ]
                # Retain verified records instead of adding another card for
                # the same programme when the new source has no distinct teacher.
                def same_verified_programme(candidate, record):
                    if str(record.get("ashram_name", "")).casefold() != "siliguri ashram":
                        return False
                    if not all(str(candidate.get(k, "")).strip().casefold() == str(record.get(k, "")).strip().casefold()
                               for k in ("course_type", "start_date", "end_date")):
                        return False
                    candidate_teacher = str(candidate.get("teacher_name") or "").strip().casefold()
                    verified_teacher = str(record.get("teacher_name") or "").strip().casefold()
                    return not candidate_teacher or candidate_teacher == verified_teacher

                refreshed = [
                    candidate for candidate in refreshed
                    if not any(same_verified_programme(candidate, record) for record in existing)
                ]
                existing.extend(refreshed)
                statuses[name] = {
                    "status": "success",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "upcoming_public_approved_records": len(refreshed),
                    "adapter": "manonmani_pms_links",
                }
                successes += 1
                print(f"OK {name}: {len(refreshed)} upcoming in-person programmes")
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
                existing = [
                    record for record in existing
                    if not str(record.get("record_id", "")).startswith("arunachal:itanagar:")
                ]
                existing.extend(refreshed)
                statuses[name] = {
                    "status": "success",
                    "source_url": page_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "upcoming_public_approved_records": len(refreshed),
                    "adapter": "arunachal_in_person_listing",
                }
                successes += 1
                print(f"OK {name}: {len(refreshed)} upcoming in-person programmes")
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

        feed_url = VVMVP_FEED_OVERRIDES.get(name, page_url)
        if not feed_url.startswith(BASE_URL + "/"):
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
            response = session.get(feed_url, timeout=TIMEOUT)
            response.raise_for_status()
            payload = extract_event_list(response.text)
            slug = slug_from_url(feed_url).casefold()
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
                    known_count = sum(
                        1 for record in existing
                        if str(record.get("ashram_id") or "").strip() == candidate_id
                    )
                    scored.append((known_count, candidate))
                scored.sort(key=lambda item: item[0], reverse=True)
                if not scored or scored[0][0] == 0 or (
                    len(scored) > 1 and scored[0][0] == scored[1][0]
                ):
                    raise ValueError(
                        f"Ambiguous Ashram metadata for slug {slug!r}; "
                        f"existing records do not identify one clear ID."
                    )
                metadata = [scored[0][1]]
            if not metadata:
                raise ValueError(f"No Ashram metadata record found for slug {slug!r}")
            ashram = metadata[0]
            aid = str(ashram.get("id") or "").strip()
            if not aid:
                raise ValueError(f"Ashram metadata for {slug!r} has no ID")

            source_events = [
                event for event in payload["events"]
                if isinstance(event, dict)
                and str(event.get("ashram_id") or "").strip() == aid
            ]
            # A valid page with no current events is acceptable only if it is
            # not about to erase a previously populated Ashram feed.
            previous_for_ashram = [
                record for record in existing
                if str(record.get("ashram_id") or "").strip() == aid
            ]
            if not source_events:
                if previous_for_ashram:
                    statuses[name] = {
                        "status": "no_events_in_source_preserved_previous",
                        "ashram_id": aid,
                        "slug": slug,
                        "source_url": feed_url,
                        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "previous_records_preserved": len(previous_for_ashram),
                        "note": "The current embedded event list did not include this Ashram; existing records were retained.",
                    }
                    skipped += 1
                    print(f"SKIP {name}: no events in this feed; preserved {len(previous_for_ashram)} existing records")
                    continue

            programs = {
                str(item.get("id")): item for item in (payload.get("programs") or [])
                if isinstance(item, dict)
            }
            languages = {
                str(item.get("id")): str(item.get("language")) for item in (payload.get("languages") or [])
                if isinstance(item, dict)
            }

            refreshed, seen = [], set()
            for event in source_events:
                start_dt = parse_dt(event.get("event_start"))
                end_dt = parse_dt(event.get("event_end"))
                if start_dt is None or end_dt is None or end_dt < start_dt:
                    continue
                if not args.include_past and end_dt < now:
                    continue
                if str(event.get("visibility_mode") or "").strip().casefold() != "public":
                    continue
                status = str(event.get("last_status") or "").strip().casefold()
                if status not in {"approved", "published", "active"}:
                    continue
                record = clean_record(
                    event, ashram, programs, languages, feed_url, page_url
                )
                if record["record_id"] not in seen:
                    seen.add(record["record_id"])
                    refreshed.append(record)

            if not refreshed:
                statuses[name] = {
                    "status": "no_valid_events_preserved_previous",
                    "ashram_id": aid,
                    "slug": slug,
                    "source_url": feed_url,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "events_seen_for_ashram": len(source_events),
                    "previous_records_preserved": len(previous_for_ashram),
                }
                skipped += 1
                print(f"SKIP {name}: no valid current programmes; preserved previous records")
                continue

            # The embedded VVMVP event list can be partial. Treat it as an update
            # feed, not an authoritative replacement: upsert incoming events by ID
            # and retain previous future/undated events that were absent from it.
            retained_for_ashram = []
            for old_record in previous_for_ashram:
                if args.include_past:
                    retained_for_ashram.append(old_record)
                    continue
                old_end = parse_dt(old_record.get("event_end"))
                if old_end is None or old_end >= now:
                    retained_for_ashram.append(old_record)

            merged_by_id = {
                str(record.get("record_id") or f"{aid}:{record.get('event_id')}"): record
                for record in retained_for_ashram
            }
            for record in refreshed:
                merged_by_id[record["record_id"]] = record

            existing = [
                record for record in existing
                if str(record.get("ashram_id") or "").strip() != aid
            ]
            existing.extend(merged_by_id.values())
            statuses[name] = {
                "status": "success",
                "ashram_id": aid,
                "slug": slug,
                "source_url": feed_url,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "events_seen_for_ashram": len(source_events),
                "incoming_upcoming_public_approved_records": len(refreshed),
                "retained_previous_records": len(retained_for_ashram),
                "merged_upcoming_public_approved_records": len(merged_by_id),
                "page_event_count": len(payload["events"]),
                "page_ashram_count": len(payload["ashrams"]),
                "feed_strategy": "campus_page",
                "coverage": "partial_or_unknown",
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
                "source_url": feed_url,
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
    # Candidate runs use a separate output path; the original snapshot stays intact.
    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = output_path.with_suffix(output_path.suffix + ".tmp")
    temporary_output.write_text(
        json.dumps(dataset, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_output.replace(output_path)
    print(
        f"Finished: {successes} Ashrams refreshed, {skipped} skipped, "
        f"{failures} failures; {len(dataset['records'])} total records."
    )
    # Commit successful source updates even when unrelated Ashrams fail; their previous snapshots remain intact.
    return 1 if failures and not successes else 0


if __name__ == "__main__":
    raise SystemExit(main())
