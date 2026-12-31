import unittest
from nbtk.dashboard import render

class DashboardTests(unittest.TestCase):
    def test_score(self):
        self.assertIn("Health score: 95", render({"score": 95}))
    def test_escape(self):
        page = render({"findings": [{"message": "<img src=x onerror=alert(1)>"}]})
        self.assertNotIn("<img", page)
        self.assertIn("&lt;img", page)
    def test_changes(self):
        self.assertIn("delta", render({"changes": [{"delta": 3}]}))
