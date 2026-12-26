import csv
import json
import tempfile
import unittest
from pathlib import Path
from validate_geography import point, distance, manual_locations, apply_manual_locations, compatible, audit, venue_key, verified_venues


class GeographyTests(unittest.TestCase):
    def test_india_and_distance(self):
        self.assertIsNone(point(float("nan"), 78))
        self.assertIsNone(point(0,0))
        self.assertAlmostEqual(distance((19,73),(19,73)),0)
        self.assertGreater(distance((23.252,77.485),(19.256,72.859)),600)

    def test_manual_precedence_and_idempotence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fix.csv"
            p.write_text("course_id,manual_latitude,manual_longitude\nX,12,77\nX,,\nX,19,73\n")
            rows=[{"course_id":"X","final_map_latitude":"23","final_map_longitude":"77","title":"unchanged"},
                  {"course_id":"Y","final_map_latitude":"11","final_map_longitude":"78"}]
            fixes=manual_locations(p)
            self.assertEqual(apply_manual_locations(rows,fixes),1)
            self.assertEqual(rows[0]["title"],"unchanged")
            self.assertEqual(rows[0]["final_map_latitude"],"19")
            self.assertEqual(rows[1]["final_map_latitude"],"11")
            self.assertEqual(apply_manual_locations(rows,fixes),0)

    def test_verified_examples_and_all_evidence(self):
        fixes=manual_locations()
        evidence=json.loads(Path("location_audit_verified.json").read_text())
        self.assertEqual(len({r["course_id"] for r in evidence}),len(evidence))
        for r in evidence:
            self.assertEqual(point(*fixes[r["course_id"]]),(r["verified_lat"],r["verified_lon"]))
            self.assertGreater(distance((r["old_lat"],r["old_lon"]),point(*fixes[r["course_id"]])),15)
        self.assertLess(distance(point(*fixes["0HL21645"]),(22.4401,88.4249)),1)
        self.assertLess(distance(point(*fixes["IP23798"]),(19.256,72.859)),1)

    def test_recurring_venue_is_exact_and_manual_wins(self):
        venues=verified_venues()
        evidence=next(r for r in json.loads(Path("location_audit_verified.json").read_text()) if r["course_id"]=="IP23798")
        self.assertIn(venue_key(evidence),venues)
        row={"course_id":"NEW","pincode":evidence["pin"],"address":evidence["source_address"],"final_map_latitude":23,"final_map_longitude":77}
        self.assertEqual(apply_manual_locations([row],{},venues),1)
        self.assertEqual(apply_manual_locations([row],{"NEW":("19.2","72.9")},venues),1)
        self.assertEqual(row["final_map_latitude"],"19.2")
        row["address"]+=" unrelated venue"
        self.assertEqual(apply_manual_locations([row],{},venues),0)
        conflict=next(r for r in json.loads(Path("location_audit_verified.json").read_text()) if r["course_id"]=="0HL21645")
        self.assertNotIn(venue_key(conflict),venues)

    def test_boundary_alias_and_diagnostic_threshold(self):
        self.assertTrue(compatible("andhra pradesh","telangana"))
        row={"id":"1","course_id":"X","pincode":"400068","final_map_latitude":23.252,"final_map_longitude":77.485}
        report=audit([row],{"ashrams":[],"ashram_programmes":{"records":[]}},
                     {"400068":{((19.256,72.859),"maharashtra")}},[],{})
        self.assertEqual(report["regular"]["over_50_km"],1)
        self.assertFalse(report["errors"])

if __name__ == "__main__":
    unittest.main()
