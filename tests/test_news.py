"""Regression checks for source truthfulness, parsing and failure retention."""
from datetime import datetime, timezone, date
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("news", Path(__file__).resolve().parents[1] / "update_news.py")
news = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = news
spec.loader.exec_module(news)
NOW = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)
SOURCE = {"id": "test", "name": "Official science", "url": "https://news.example.org/feed", "hosts": ["news.example.org"], "parser": "rss", "categories": ["science"], "language": "en"}


class ParsingTests(unittest.TestCase):
    def test_invalid_dates_are_not_replaced_with_today(self):
        for value in [None, "", "unknown", "2026-02-30", "February 30, 2026"]:
            self.assertIsNone(news.parse_date(value))

    def test_publisher_date_formats(self):
        for text in ["décembre 3, 2026", "2026-12-03 07:40:13", "نشرت : 2026-12-03 07:40:13", "Thu, 03 Dec 2026 08:00:00 GMT"]:
            self.assertEqual(news.parse_date(text), "2026-12-03")
        self.assertEqual(news.parse_date("19 Jan 2027"), "2027-01-19")

    def test_future_publication_rejected_but_future_event_allowed(self):
        item = {"title": "Conference", "summary": "Science", "published_at": "2026-12-09", "event_start": "2027-01-19"}
        self.assertFalse(news.eligible(item, SOURCE, NOW.date()))
        item["published_at"] = "2026-12-03"
        self.assertTrue(news.eligible(item, SOURCE, NOW.date()))

    def test_html_and_script_contents_are_removed(self):
        self.assertEqual(news.clean_text('<p>Science <strong>today</strong></p><script>bad()</script><style>.x{}</style>'), 'Science today')

    def test_unsafe_and_unrelated_urls_are_rejected(self):
        for value in ["javascript:alert(1)", "data:text/html,bad", "https://news.example.org@evil.org/story", "https://news.example.org/story\n", "https://news.example.org:bad/story", "https://evil.org/story"]:
            self.assertIsNone(news.safe_url(value, hosts=SOURCE["hosts"]))
        self.assertIsNone(news.safe_url("https://dspace.univ-temouchent.edu.dz/browse"))
        self.assertEqual(news.safe_url("https://news.example.org/story/?utm_source=x#part"), "https://news.example.org/story")

    def test_rss_markup_missing_date_and_narrow_namespace_repair(self):
        markup = '''<rss xmlns:a="https://a.example/"xmlns:b="https://b.example/"><channel><item>
        <title>Scientific result</title><link>https://news.example.org/story/</link>
        <description><![CDATA[<p>A <b>useful result</b> &amp; a method.</p><script>bad()</script>]]></description>
        </item></channel></rss>'''
        item = news.parse_rss(markup, SOURCE)[0]
        self.assertEqual(item["summary"], "A useful result & a method")
        self.assertEqual(item["summary_kind"], "publisher_excerpt")
        self.assertIsNone(item["published_at"])

    def test_empty_feed_is_valid_but_error_page_is_not(self):
        self.assertEqual(news.parse_rss('<rss><channel/></rss>', SOURCE), [])
        with self.assertRaises(ValueError):
            news.parse_rss('<html><body>Server error</body></html>', SOURCE)
        with self.assertRaises(ValueError):
            news.parse_university('<html><body>Layout changed</body></html>', SOURCE)

    def test_event_date_does_not_replace_publication_date(self):
        markup = '''<div class="re_card"><div class="badge_date">19 Jan 2027</div><div class="re_card_body">
        <a href="https://news.example.org/event/abc123"><h3 class="card_title_ubbat">Science workshop</h3></a>
        <span class="re_card_info_d">2026-12-01</span><p>A science event.</p></div></div>'''
        item = news.parse_university(markup, {**SOURCE, "article_path": "/event/[a-f0-9]+$"})[0]
        self.assertEqual(item["published_at"], "2026-12-01")
        self.assertEqual(item["event_start"], "2027-01-19")

    def test_funding_classification(self):
        self.assertIn("funding", news.categories_for("Bourse Erasmus+", "", ["university"]))
        self.assertIn("funding", news.categories_for("منح للطلبة", "", ["university"]))
        self.assertNotIn("funding", news.categories_for("Workshop", "Erasmus+ H2skillsMed training event", ["conferences"]))

    def test_deadlines_require_explicit_label_and_full_unambiguous_date(self):
        self.assertEqual(news.parse_deadline("Candidatures jusqu’au 15 novembre 2026."), "2026-11-15")
        self.assertEqual(news.parse_deadline("Date limite de candidature : 10/12/2026."), "2026-12-10")
        self.assertEqual(news.parse_deadline("Application deadline: December 31, 2026."), "2026-12-31")
        self.assertEqual(news.parse_deadline("آخر أجل : 2026-12-10"), "2026-12-10")
        self.assertEqual(news.parse_deadline("العرض مفتوح لغاية 10 جانفي 2027"), "2027-01-10")
        self.assertEqual(news.parse_deadline("الترشح إلى غاية 15 نوفمبر 2026. إيداع الملفات في أجل أقصاه 15 نوفمبر 2026."), "2026-11-15")
        for text in ["Programme 2027, workshop on 15 November 2026.", "Jusqu’au 15 novembre", "Deadline: February 30, 2026", "Deadline: 2026-12-01. Deadline: 2026-12-15."]:
            self.assertIsNone(news.parse_deadline(text), text)

    def test_feed_boilerplate_is_not_shown_as_news(self):
        markup = '''<rss><channel><item><title>A scientific discovery</title><link>https://news.example.org/story</link>
        <description><![CDATA[<p>An authentic publisher excerpt.</p><p>The post <a href="x">A scientific discovery</a> appeared first on <a href="y">Science</a>.</p>]]></description>
        </item></channel></rss>'''
        self.assertEqual(news.parse_rss(markup, SOURCE)[0]["summary"], "An authentic publisher excerpt")

    def test_detail_relevance_filter_runs_after_title_enrichment(self):
        listing = '''<div class="re_card"><div class="re_card_body"><a href="https://news.example.org/event/abc123">
        <h3 class="card_title_ubbat">International workshop...</h3></a><span class="re_card_info_d">2026-12-01</span><p>A workshop.</p></div></div>'''
        detail = '<h1 class="post_title">International workshop: excluded topic</h1><div class="post_description">A detailed description.</div>'
        source = {**SOURCE, "parser": "university", "article_path": "/event/[a-f0-9]+$", "article_details": True, "exclude": "excluded topic"}
        with patch.object(news.Fetcher, "get", side_effect=[listing, detail]):
            self.assertEqual(news.retrieve_source(source, NOW.date()), [])

    def test_funding_deadline_uses_full_announcement_or_stays_unverified(self):
        listing = '''<div class="re_card"><a href="https://news.example.org/actuality/abc123"><h3 class="card_title_ubbat">Bourse universitaire</h3></a>
        <span class="re_card_info_d">2026-12-01</span><p>Announcement excerpt.</p></div>'''
        source = {**SOURCE, "parser": "university", "article_path": "/actuality/[a-f0-9]+$", "article_details": True}
        for deadline_text, expected in [("Date limite : 31 décembre 2026", "2026-12-31"), ("Programme 2027; modalités à confirmer", None)]:
            detail = '<h1 class="post_title">Bourse universitaire</h1><div class="post_description">' + 'Research opportunity. ' * 30 + deadline_text + '</div>'
            with self.subTest(deadline=expected), patch.object(news.Fetcher, "get", side_effect=[listing, detail]):
                item = news.retrieve_source(source, NOW.date())[0]
                self.assertEqual(item.get("deadline"), expected)
                if expected:
                    self.assertEqual(item["deadline_source"], "publisher_text")
                else:
                    self.assertEqual(item["availability"], "unverified")


class RetentionTests(unittest.TestCase):
    def previous(self):
        item = news.source_item(SOURCE, "Previous scientific result", "A verified excerpt", "https://news.example.org/story", "2026-12-03")
        return {"schema_version": 2, "last_success_at": "2026-12-07T12:00:00Z", "sources": [{"id": "test", "last_success_at": "2026-12-07T12:00:00Z"}], "items": [item]}

    def test_total_failure_retains_records_and_success_date(self):
        old = self.previous()
        def fail(source, today):
            raise TimeoutError("Source timed out")
        data, success, total = news.assemble_news({"sources": [SOURCE]}, old, [], NOW, fail)
        self.assertEqual((success, total), (0, 1))
        self.assertEqual(data["items"], old["items"])
        self.assertEqual(data["last_success_at"], old["last_success_at"])
        self.assertEqual(data["sources"][0]["last_success_at"], old["last_success_at"])
        self.assertEqual(data["sources"][0]["status"], "error")

    def test_successful_empty_feed_replaces_previous_records(self):
        data, success, _ = news.assemble_news({"sources": [SOURCE]}, self.previous(), [], NOW, lambda source, today: [])
        self.assertEqual(success, 1)
        self.assertEqual(data["items"], [])
        self.assertEqual(data["sources"][0]["status"], "empty")
        self.assertEqual(data["last_success_at"], "2026-12-08T12:00:00Z")

    def test_curated_translations_and_aliases_override_feed(self):
        old = self.previous()
        manual = {**old["items"][0], "title": {"en": "Verified", "fr": "Vérifié"}, "internal_url": "workshop.html", "aliases": ["https://news.example.org/translation"]}
        duplicate = {**old["items"][0], "url": "https://news.example.org/translation"}
        data, _, _ = news.assemble_news({"sources": [SOURCE]}, old, [manual], NOW, lambda source, today: [old["items"][0], duplicate])
        self.assertEqual(len(data["items"]), 1)
        self.assertEqual(data["items"][0]["title"]["fr"], "Vérifié")
        self.assertEqual(data["items"][0]["internal_url"], "workshop.html")

    def test_curated_only_source_does_not_claim_automated_success(self):
        data, success, total = news.assemble_news({"sources": [{**SOURCE, "parser": "curated"}]}, {}, [], NOW)
        self.assertEqual((success, total), (0, 0))
        self.assertIsNone(data["last_success_at"])
        self.assertEqual(data["sources"][0]["status"], "curated")

    def test_companion_javascript_escapes_script_delimiters(self):
        with tempfile.TemporaryDirectory() as folder:
            news.write_data(Path(folder), {"title": "</script><script>alert(1)</script>"})
            script = (Path(folder) / "news-data.js").read_text()
            self.assertNotIn("<script>", script)
            self.assertEqual(json.loads((Path(folder) / "news.json").read_text())["title"], "</script><script>alert(1)</script>")


if __name__ == "__main__":
    unittest.main()
