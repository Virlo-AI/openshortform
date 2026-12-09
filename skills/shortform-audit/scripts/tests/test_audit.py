"""Run: python3 -I skills/shortform-audit/scripts/tests/test_audit.py"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import audit  # noqa: E402


class AuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        cls.r = audit.main([os.path.join(HERE, "fixture.csv"), "--handle", "@test", "--platform", "tiktok", "--out", cls.out])
        cls.by_url = {p["url"].rsplit("/", 1)[1]: p for p in cls.r["posts"]}

    def test_parse_numbers(self):
        self.assertEqual(audit.parse_number("1.2M"), 1_200_000)
        self.assertEqual(audit.parse_number("38K"), 38_000)
        self.assertEqual(audit.parse_number("10,000"), 10_000)
        self.assertIsNone(audit.parse_number(""))

    def test_missing_count_left_out(self):
        self.assertNotIn("p7", self.by_url)
        self.assertTrue(any("missing count" in n for n in self.r["notes"]))

    def test_pinned_not_in_baseline(self):
        # typical views for p1 = median of the other unpinned posts, so the pinned 900K never lifts it
        self.assertLess(self.by_url["p1"]["typical_views"], 20000)

    def test_post_never_in_its_own_baseline(self):
        p1 = self.by_url["p1"]
        self.assertGreater(p1["outlier"], 50)
        self.assertEqual(p1["label"], "breakout")

    def test_bought_reach(self):
        self.assertEqual(self.by_url["p6"]["bought_reach"], "like rate under 0.5%")
        self.assertNotIn("p6", [p["url"].rsplit("/", 1)[1] for p in self.r["shortlist"]])

    def test_pinned_not_in_shortlist(self):
        self.assertNotIn("p0", [p["url"].rsplit("/", 1)[1] for p in self.r["shortlist"]])

    def test_repeat_check(self):
        self.assertEqual(self.r["repeat_check"]["posts_at_10x"], 3)  # the pinned hit counts here
        self.assertTrue(self.r["repeat_check"]["read"].startswith("repeatable"))

    def test_slots_and_cadence(self):
        self.assertTrue(any(g["group"] == "evening 17-22" for g in self.r["by_slot"]))
        self.assertIsNotNone(self.r["cadence"])

    def test_results_file_written(self):
        self.assertTrue(any(f.endswith("-test-results.json") for f in os.listdir(self.out)))


if __name__ == "__main__":
    unittest.main()
