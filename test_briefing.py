import unittest
import sys
import os
import json
import time
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(__file__))
import briefing
import config


class TestUtils(unittest.TestCase):
    def test_ago_minutes(self):
        ts = int(time.time()) - 300
        result = briefing.ago(ts)
        self.assertTrue("min" in result or "分钟" in result)

    def test_ago_hours(self):
        ts = int(time.time()) - 7200
        result = briefing.ago(ts)
        self.assertTrue("h ago" in result or "小时" in result)

    def test_ago_days(self):
        ts = int(time.time()) - 172800
        result = briefing.ago(ts)
        self.assertTrue("d ago" in result or "天" in result)

    def test_ago_empty(self):
        self.assertEqual(briefing.ago(None), "")
        self.assertEqual(briefing.ago(""), "")

    def test_section_output(self):
        briefing._output_lines = []
        briefing.section("Test Section", "🔥")
        self.assertTrue(any("Test Section" in l for l in briefing._output_lines))

    def test_out_appends(self):
        briefing._output_lines = []
        briefing.out("hello")
        self.assertEqual(briefing._output_lines[-1], "hello")


class TestFetchJson(unittest.TestCase):
    @patch.object(briefing.SESSION, "get")
    def test_success(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"key": "value"}
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp
        result = briefing.fetch_json("https://example.com")
        self.assertEqual(result, {"key": "value"})

    @patch.object(briefing.SESSION, "get", side_effect=Exception("timeout"))
    def test_error(self, mock_get):
        result = briefing.fetch_json("https://example.com")
        self.assertIn("_error", result)


class TestFormatters(unittest.TestCase):
    def setUp(self):
        briefing._output_lines = []

    def test_format_hn(self):
        data = {
            "top": [{"title": "Test", "score": 10, "descendants": 5, "id": 1, "url": "https://x.com", "time": int(time.time()) - 3600}],
            "show": [], "ask": [], "search": [],
        }
        briefing.format_hn(data)
        text = "\n".join(briefing._output_lines)
        self.assertIn("Test", text)
        self.assertIn("10 pts", text)

    def test_format_github_empty(self):
        briefing.format_github([])
        text = "\n".join(briefing._output_lines)
        self.assertTrue("no results" in text or "无结果" in text)

    def test_format_github(self):
        repos = [{"full_name": "user/repo", "description": "desc", "stargazers_count": 100,
                   "language": "Python", "html_url": "https://github.com/user/repo", "created_at": "2025-01-01T00:00:00Z"}]
        briefing.format_github(repos)
        text = "\n".join(briefing._output_lines)
        self.assertIn("user/repo", text)
        self.assertIn("100 ★", text)

    def test_format_sec(self):
        filings = [{"title": "MSFT — 10-K", "link": "https://sec.gov/x", "updated": "2025-03-01", "summary": ""}]
        briefing.format_sec(filings)
        text = "\n".join(briefing._output_lines)
        self.assertIn("MSFT", text)

    def test_format_sec_empty(self):
        briefing.format_sec([])
        text = "\n".join(briefing._output_lines)
        self.assertTrue("no results" in text or "无结果" in text)

    def test_format_rss(self):
        feeds = {"TestFeed": [{"title": "Article 1", "link": "https://x.com", "published": "2025-03-01T00:00"}]}
        briefing.format_rss(feeds)
        text = "\n".join(briefing._output_lines)
        self.assertIn("Article 1", text)

    def test_format_reddit_none(self):
        briefing.format_reddit(None)
        text = "\n".join(briefing._output_lines).lower()
        self.assertTrue("skipped" in text or "跳过" in text)

    def test_format_worldbank(self):
        briefing.format_worldbank({"GDP增长率 (%) 2023": 3.1})
        text = "\n".join(briefing._output_lines)
        self.assertIn("3.1", text)

    def test_format_worldbank_empty(self):
        briefing._output_lines = []
        briefing.format_worldbank({})
        self.assertEqual(len(briefing._output_lines), 0)


class TestSaveToFile(unittest.TestCase):
    def test_save(self):
        import tempfile
        briefing._output_lines = ["line1", "line2"]
        tmp = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
        tmp.close()
        try:
            briefing.save_to_file(tmp.name)
            with open(tmp.name) as f:
                content = f.read()
            self.assertIn("line1", content)
            self.assertIn("line2", content)
        finally:
            os.unlink(tmp.name)


if __name__ == "__main__":
    unittest.main()
