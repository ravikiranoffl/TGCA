import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import generate_news as news

NOW = dt.datetime(2026, 12, 16, 3, 42, tzinfo=news.IST)
REPORT = "2026-12-16" + "".join(f"\n## SECTION {i} — News\nStory {i}" for i in range(1, 27))
GROUPS = {"India": [("Recent <news>", "https://news.google.com/a")]}
FEED = b"""<rss><channel><item/><item><title>Old</title><link>https://news.google.com/b</link>
<pubDate>Mon, 14 Dec 2026 20:00:00 GMT</pubDate></item>
<item><title>Recent &lt;news&gt;</title><link>https://news.google.com/a</link>
<pubDate>Tue, 15 Dec 2026 20:00:00 GMT</pubDate></item></channel></rss>"""


def response(report, grounded=False):
    return json.dumps({"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": report}]},
                                       "groundingMetadata": {"groundingChunks": [1] if grounded else []}}]})


class TestNews(unittest.TestCase):
    def setUp(self):
        from contextlib import redirect_stdout
        from io import StringIO
        capture = redirect_stdout(StringIO())
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)
        env = patch.dict(os.environ, {"GEMINI_API_KEY": "fake"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(directory.name)

    @patch.object(news, "download", side_effect=[TimeoutError(), b"broken", FEED] + [FEED] * 6)
    def test_feed_isolation_encoding_age_and_duplicates(self, get):
        self.assertEqual(news.headlines(NOW), GROUPS)
        self.assertIn("Andhra+Pradesh", get.call_args_list[1].args[0])

    @patch.object(news, "models", return_value=["test"])
    def test_search_restrictions(self, _):
        for code in (400, 403, 429):
            error = HTTPError("url", code, "error", {}, None)
            with patch.object(news, "download", side_effect=[error, response(REPORT)]) as get:
                self.assertIn("RSS headlines only", news.briefing(NOW, GROUPS))
                body = get.call_args.args[2]
                self.assertNotIn("tools", body)
                self.assertIn("Recent", body["contents"][0]["parts"][0]["text"])

    @patch.object(news, "models", return_value=["test"])
    @patch.object(news, "download", side_effect=[response(REPORT), response(REPORT, True)])
    def test_spare_key_and_grounding(self, get, _):
        os.environ["GEMINI_API_KEY_2"] = "spare"
        self.assertIn("Google Search", news.briefing(NOW, {}))
        self.assertEqual(get.call_args.args[1], "spare")

    def test_truncated_summary(self):
        self.assertFalse(news.summary(REPORT.split(" — News\nStory 26")[0]))
        self.assertEqual(news.summary(REPORT), "Story 26")

    @patch.object(news, "headlines", return_value=GROUPS)
    def test_digest_and_preservation(self, _):
        os.environ.clear()
        os.environ["GITHUB_OUTPUT"] = "output"
        news.publish(NOW)
        path = Path("2026/2026-12-16.md")
        self.assertIn("headline digest", path.read_text())
        email = Path("email_body.html").read_text()
        self.assertIn("&lt;news&gt;", email)
        self.assertIn("/blob/main/2026/2026-12-16.md", email)
        self.assertIn("report=2026/2026-12-16.md", Path("output").read_text())
        path.write_text(REPORT)
        Path("output").unlink()
        news.publish(NOW)
        self.assertEqual(path.read_text(), REPORT)
        self.assertFalse(Path("output").exists())

    @patch.object(news, "headlines", return_value={})
    def test_total_outage(self, _):
        os.environ.clear()
        with self.assertRaises(RuntimeError):
            news.publish(NOW)
        self.assertFalse(Path("email_body.html").exists())

    @patch.object(news, "download")
    def test_model_diversity(self, get):
        names = ["3.7-flash", "3.8-flash", "3.5-flash-lite", "3.4-flash-lite", "4.0-flash-image"]
        get.return_value = json.dumps({"models": [
            {"name": "models/gemini-" + name, "supportedGenerationMethods": ["generateContent"]}
            for name in names]})
        self.assertEqual(news.models("fake"), ["gemini-3.8-flash", "gemini-3.5-flash-lite"])
