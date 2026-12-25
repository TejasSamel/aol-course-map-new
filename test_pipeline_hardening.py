"""Offline, synthetic regression tests for the isolated pipeline candidate."""
import contextlib
from datetime import date, datetime, timedelta
import io
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import audit_course_data as audit
import scrape_ashram_programs as scraper


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        pass


class FakeSession:
    def __init__(self, routes):
        self.routes = routes
        self.headers = {}
        self.calls = []

    def get(self, url, timeout=None):
        self.calls.append(url)
        reply = self.routes[url]
        if isinstance(reply, Exception):
            raise reply
        return FakeResponse(reply)


def campus_html(campus_id, slug, event_ids, future_start, future_end):
    records = [
        {"id": event_id, "ashram_id": campus_id, "name": "Happiness Program",
         "program_id": "1", "event_start": future_start, "event_end": future_end,
         "visibility_mode": "public", "last_status": "approved", "mode": "residential",
         "languages": ["1"]}
        for event_id in event_ids
    ]
    data = {"events": records, "ashrams": [{"id": campus_id, "slug": slug,
             "ashram": slug.title() + " Ashram"}], "programs": [{"id": "1", "program": "Happiness Program"}],
            "languages": [{"id": "1", "language": "English"}]}
    return "<html><script>var vvmvp_event_list = " + json.dumps(data) + ";</script></html>"


class SourceRegressionTests(unittest.TestCase):
    def test_one_campus_failure_does_not_block_other_campus_and_candidate_isolated(self):
        bangalore = "https://programs.vvmvp.org/ashrams/bangalore/"
        pune = "https://programs.vvmvp.org/ashrams/triveni"
        mysore = "https://programs.vvmvp.org/ashrams/mysore/"
        vasad_registry = "https://register.vvmvp.org/ekam/index.php/public/campus/index/0102"
        vasad_feed = "https://programs.vvmvp.org/ashrams/vasad/"
        now = datetime.now(scraper.IST)
        future_start = (now + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        future_end = (now + timedelta(days=4)).strftime("%Y-%m-%d %H:%M:%S")

        registry = [
            {"name": "Bangalore Ashram", "programs_url": bangalore},
            {"name": "Pune Ashram", "programs_url": pune},
            {"name": "Mysore Ashram", "programs_url": mysore},
            {"name": "Vasad Ashram", "programs_url": vasad_registry},
        ]
        old = [
            {"record_id": "1:old", "event_id": "old", "ashram_id": "1", "ashram_name": "Bangalore Ashram", "event_end": future_end},
            {"record_id": "2:old", "event_id": "old", "ashram_id": "2", "ashram_name": "Pune Ashram", "event_end": future_end},
            {"record_id": "3:old", "event_id": "old", "ashram_id": "3", "ashram_name": "Mysore Ashram", "event_end": future_end},
        ]
        baseline = {"records": old, "record_count": len(old), "ashram_status": {}}
        session = FakeSession({
            bangalore: RuntimeError("Simulated unavailable campus"),
            pune: campus_html("2", "triveni", ["new", "new"], future_start, future_end),
            mysore: campus_html("3", "mysore", [], future_start, future_end),
            vasad_feed: campus_html("4", "vasad", ["new"], future_start, future_end),
        })
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "ashrams.json"
            source_path.write_text(json.dumps(registry), encoding="utf-8")
            baseline_path = root / "ashram_programs.json"
            baseline_path.write_text(json.dumps(baseline), encoding="utf-8")
            original_bytes = baseline_path.read_bytes()
            candidate = root / "candidate" / "ashram_programs.json"
            with patch.object(scraper, "REGISTRY_PATH", source_path), patch.object(scraper, "OUTPUT_PATH", baseline_path), \
                    patch.object(scraper.requests, "Session", return_value=session), \
                    patch("sys.argv", ["scraper", "--all", "--output", str(candidate)]), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(scraper.main(), 0)
            self.assertEqual(baseline_path.read_bytes(), original_bytes)
            result = json.loads(candidate.read_text(encoding="utf-8"))

        self.assertEqual(session.calls, [bangalore, pune, mysore, vasad_feed])
        self.assertEqual({r["record_id"] for r in result["records"]}, {"1:old", "2:old", "2:new", "3:old", "4:new"})
        self.assertEqual(len(result["records"]), 5)
        self.assertEqual(result["ashram_status"]["Bangalore Ashram"]["status"], "failed_preserved_previous")
        self.assertEqual(result["ashram_status"]["Pune Ashram"]["status"], "success")
        self.assertEqual(result["ashram_status"]["Mysore Ashram"]["status"], "no_events_in_source_preserved_previous")
        self.assertEqual(result["ashram_status"]["Vasad Ashram"]["source_url"], vasad_feed)

    def test_itanagar_numbered_cards_and_actual_venue(self):
        def card(n, title, venue, dates):
            return f"{n}.\n{title}\n{venue}\n{dates}\nInstructor(s)\nTeacher Example\nTime\n08:00 - 10:00\nDuration\n2 hours/day\nProgram Type\nResidential\nAddress\nItanagar Ashram, Jollang\nDonation\n₹ 1234"
        page = "\n".join([
            card(1, "Advanced Meditation Course (AMC)", "Art of Living Ashram, Pagatara", "24 Dec-27 Dec 2026"),
            card(2, "Online Sahaj Samadhi", "On Zoom App", "28 Dec-31 Dec 2026"),
            card(3, "Happiness Program", "School in another town", "03 Jan-06 Jan 2027"),
            card(4, "Happiness Program", "Art of Living Retreat Center, Jollang", "31 Dec-03 Jan 2027"),
        ])
        result = scraper.parse_arunachal_programme_text(
            page, {"programs_url": "https://artoflivingarunachal.in/Program-Registration.aspx?ID=list"},
            datetime(2026, 12, 26, tzinfo=scraper.IST))
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["course_type"], "Advance Meditation Program")
        self.assertEqual(result[0]["start_date"], "2026-12-24")
        self.assertEqual(result[1]["start_date"], "2026-12-31")
        self.assertEqual(result[1]["end_date"], "2027-01-03")
        self.assertTrue(all(r["registration_url"] == "" and r["source_url"].endswith("ID=list") for r in result))

    @unittest.skipUnless(importlib.util.find_spec("bs4"), "BeautifulSoup is installed in CI")
    def test_siliguri_navigation_is_not_course_data(self):
        hub = "https://manonmani.org/pms/links"
        event = "https://manonmani.org/pms/event/amp-jan"
        noise = ('<nav><a href="?lang=bn">Bengali</a><a href="#visit">Visit</a></nav>'
                 '<section><p>AMP 4 Days 7–10 January 2027</p>'
                 '<a href="index.php?page=course_interest">Register interest</a>'
                 '<a href="index.php?page=links&go=28.0">Activities</a></section>')
        with self.assertRaises(ValueError):
            scraper.scrape_siliguri_manonmani(FakeSession({hub: noise}),
                {"programs_url": hub}, datetime(2026, 12, 26, tzinfo=scraper.IST))
        real_card = ('<article><h3>AMP 4 Days</h3><p>7–10 January 2027</p>'
                     '<a href="event/amp-jan">Reserve your place</a></article>')
        session = FakeSession({hub: noise + real_card, event: "<p>Teacher: Example</p><p>Venue: Siliguri Ashram</p>"})
        result = scraper.scrape_siliguri_manonmani(session, {"programs_url": hub},
            datetime(2026, 12, 26, tzinfo=scraper.IST))
        self.assertEqual(len(result), 1)
        self.assertEqual(session.calls, [hub, event])
        self.assertEqual(result[0]["registration_url"], event)

    def test_unparseable_itanagar_is_not_empty_success(self):
        with self.assertRaises(ValueError):
            scraper.parse_arunachal_programme_text(
                "Generic registration page", {"programs_url": "https://example.invalid/list"},
                datetime(2026, 12, 26, tzinfo=scraper.IST))


class AuditTests(unittest.TestCase):
    def test_duplicates_expired_dates_coordinates_and_urls(self):
        common = {"title": "Example", "start_date": "25 Dec 2026", "end_date": "28 Dec 2026",
                  "register_url": "https://example.invalid/event", "final_map_latitude": 18.5, "final_map_longitude": 73.8, "city": "Pune"}
        rows = [
            dict(common, id="1"),
            dict(common, id="1"),
            dict(common, id="2", end_date="bad"),
            dict(common, id="3", start_date="2026-12-01", end_date="2026-12-03",
                 register_url="javascript:alert(1)", final_map_latitude="nan"),
            dict(common, id="4", register_url="", final_map_latitude=0, final_map_longitude=0),
        ]
        counts = audit.audit_records(rows, "regular", date(2026, 12, 26))["counts"]
        self.assertEqual(counts["total"], 5)
        self.assertEqual(counts["duplicate_identity_groups"], 1)
        self.assertEqual(counts["invalid_date_range"], 1)
        self.assertEqual(counts["invalid_coordinates"], 1)
        self.assertEqual(counts["outside_india_envelope"], 1)
        self.assertEqual(counts["unsafe_registration_url"], 1)
        self.assertEqual(counts["missing_registration_url"], 1)
        self.assertEqual(counts["ended"], 1)
        self.assertGreaterEqual(counts["potential_duplicate_groups"], 1)

    def test_ashram_date_fallback_and_count_review(self):
        current = {"records": [{"record_id": "1", "title": "Example", "ashram_slug": "mysore",
                                 "course_dates": {"start": "2026-12-26 00:00", "end": "2026-12-28 23:59"},
                                 "registration_link": "https://example.invalid/event"}],
                   "record_count": 2, "ashram_status": {"Mysore": {"status": "failed_preserved_previous"}}}
        previous = {"records": current["records"] * 5}
        report = audit.build_report([], current, date(2026, 12, 26), previous)
        self.assertFalse(report["ashram_declared_count_matches"])
        self.assertEqual(report["ashram"]["counts"]["ongoing"], 1)
        self.assertTrue(report["reviews"][0]["large_drop_review"])
        self.assertEqual(report["source_status_counts"]["failed_preserved_previous"], 1)
        self.assertEqual(report["quality_error_count"], 1)


if __name__ == "__main__":
    unittest.main()
