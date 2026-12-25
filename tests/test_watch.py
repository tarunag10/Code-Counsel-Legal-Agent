"""Focused tests for the source monitor: HTML extraction, diff bounds and URL fetching."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from codecounsel.engine import Engine
from codecounsel.model import NoRedirect
from codecounsel.store import Store
from codecounsel.watch import MAX_BYTES, fetch_source, observe, poll, visible_text

SOURCE = {"source_id": "x", "url": "https://www.gov.uk/synthetic", "tags": ["litigation"]}
INTAKE = {
    "title": "Supplier dispute", "client_ref": "C1", "jurisdiction": "England and Wales",
    "summary": "A claim in a court", "tags": ["litigation"],
}


class FakeResponse:
    def __init__(self, raw):
        self.raw = raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit=-1):
        return self.raw if limit < 0 else self.raw[:limit]


class FakeOpener:
    def __init__(self, raw=None, error=None):
        self.raw, self.error, self.requests = raw, error, []

    def open(self, request, timeout=None):
        self.requests.append((request, timeout))
        if self.error:
            raise self.error
        return FakeResponse(self.raw)


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.s = Store(":memory:")
        self.e = Engine(self.s)
        self.e.submit("matter.intake", "M1", INTAKE)
        self.e.drain()

    def tearDown(self):
        self.s.close()

    def test_baseline_then_unchanged_does_not_emit_events(self):
        self.assertEqual(observe(self.e, SOURCE, b"<p>first</p>", "2027-01-01")["status"], "baseline")
        events = self.s.query("SELECT count(*) AS n FROM events")[0]["n"]

        out = observe(self.e, SOURCE, b"<p>first</p>", "2027-01-02")
        self.assertEqual(out, {"status": "unchanged", "source_id": "x"})
        self.assertEqual(self.s.query("SELECT count(*) AS n FROM events")[0]["n"], events)

    def test_byte_change_emits_bounded_diff_and_routes_to_open_matters(self):
        observe(self.e, SOURCE, b"<p>first</p>", "2027-01-01")
        out = observe(self.e, SOURCE, b"<p>second</p>", "2027-01-03")
        self.assertEqual(out, {"status": "changed", "source_id": "x", "matter_events": 1})

        self.e.drain()
        artifact = next(a for a in self.s.artifacts("M1") if a["kind"] == "regulatory-review")["data"]
        self.assertIn("+second", artifact["change_excerpt"])
        self.assertTrue(artifact["text_changed"])
        self.assertLessEqual(len(artifact["change_excerpt"]), 4000)

    def test_diff_is_truncated_for_very_large_documents(self):
        observe(self.e, SOURCE, ("<p>" + "a" * 200_000 + "</p>").encode(), "2027-01-01")
        observe(self.e, SOURCE, ("<p>" + "b" * 200_000 + "</p>").encode(), "2027-01-02")
        self.e.drain()

        artifact = next(a for a in self.s.artifacts("M1") if a["kind"] == "regulatory-review")["data"]
        self.assertLessEqual(len(artifact["change_excerpt"]), 4000)
        self.assertTrue(artifact["text_changed"])

    def test_hidden_markup_change_is_reported_as_no_text_change(self):
        observe(self.e, SOURCE, b"<html><script>var a=1;</script><p>same</p></html>", "2027-01-01")
        out = observe(self.e, SOURCE, b"<html><script>var a=2;</script><p>same</p></html>", "2027-01-02")
        self.assertEqual(out["status"], "changed")

        self.e.drain()
        artifact = next(a for a in self.s.artifacts("M1") if a["kind"] == "regulatory-review")["data"]
        self.assertFalse(artifact["text_changed"])
        self.assertEqual(artifact["change_excerpt"], "[No changed text in bounded preview]")

    def test_url_change_for_same_source_id_is_rejected(self):
        observe(self.e, SOURCE, b"<p>first</p>", "2027-01-01")
        with self.assertRaises(ValueError):
            observe(self.e, {**SOURCE, "url": "https://www.gov.uk/other"}, b"<p>first</p>", "2027-01-02")

    def test_source_config_and_bytes_are_validated(self):
        bad_configs = [
            {"source_id": "x", "url": "https://www.gov.uk/x"},
            {**SOURCE, "extra": True},
            {**SOURCE, "source_id": ""},
            {**SOURCE, "tags": "litigation"},
            {**SOURCE, "tags": ["t"] * 51},
        ]
        for config in bad_configs:
            with self.subTest(config=config):
                with self.assertRaises(ValueError):
                    observe(self.e, config, b"<p>x</p>", "2027-01-01")
        for raw in [b"", None, "text"]:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    observe(self.e, SOURCE, raw, "2027-01-01")
        with self.assertRaises(ValueError):
            observe(self.e, SOURCE, b"<p>x</p>", "2027-02-30")

    def test_visible_text_drops_hidden_elements_and_normalises_space(self):
        html = (
            b"<html><head><style>.a{}</style></head><body>"
            b"<script>var hidden='x';</script><p>  Hello\xc2\xa0 world  </p>"
            b"<noscript>ignored</noscript></body></html>"
        )
        self.assertEqual(visible_text(html), "Hello world")

    def test_visible_text_replaces_invalid_utf8(self):
        self.assertEqual(visible_text(b"<p>caf\xff</p>"), "caf\ufffd")

    def test_fetch_source_allowlist_cases(self):
        for url in [
            "http://www.gov.uk/foo", "https://localhost/foo", "https://www.gov.uk:8080/foo",
            "https://user@www.gov.uk/foo", "https://www.gov.uk/foo#x",
            "https://www.gov.uk/foo?x=1", "https://evil.example/foo",
        ]:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    fetch_source(url)

    def test_fetch_source_accepts_allowlisted_hosts(self):
        opener = FakeOpener(raw=b"<p>ok</p>")
        with patch("codecounsel.watch.urllib.request.build_opener", return_value=opener):
            for url in [
                "https://www.gov.uk/synthetic", "https://www.legislation.gov.uk/x",
                "https://legislation.gov.uk/x", "https://www.justice.gov.uk/x",
                "https://www.sra.org.uk/x", "https://www.handbook.fca.org.uk/x",
                "https://www.fca.org.uk/x", "https://www.gov.uk:443/x",
            ]:
                with self.subTest(url=url):
                    self.assertEqual(fetch_source(url), b"<p>ok</p>")

        self.assertEqual(len(opener.requests), 8)
        request, timeout = opener.requests[0]
        self.assertEqual(request.get_header("User-agent"), "CodeCounselResearch/0.1")
        self.assertEqual(timeout, 20)

    def test_fetch_source_rejects_oversized_response(self):
        opener = FakeOpener(raw=b"x" * (MAX_BYTES + 1))
        with patch("codecounsel.watch.urllib.request.build_opener", return_value=opener):
            with self.assertRaises(ValueError) as ctx:
                fetch_source("https://www.gov.uk/synthetic")
        self.assertIn("size limit", str(ctx.exception))

    def test_fetch_source_accepts_response_at_size_limit(self):
        opener = FakeOpener(raw=b"x" * MAX_BYTES)
        with patch("codecounsel.watch.urllib.request.build_opener", return_value=opener):
            self.assertEqual(len(fetch_source("https://www.gov.uk/synthetic")), MAX_BYTES)

    def test_redirects_are_not_followed(self):
        with self.assertRaises(ValueError) as ctx:
            NoRedirect().redirect_request(None, None, None, None, None, None)
        self.assertIn("redirects", str(ctx.exception))

    def test_poll_routes_errors_per_source_and_returns_valid_results(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "sources.json"
            manifest.write_text(json.dumps([SOURCE, {"source_id": "y", "url": "bad", "tags": ["t"] * 51}]))
            out = poll(self.e, manifest, "2027-01-01", fetch=lambda url: b"<p>first</p>")
        self.assertEqual([item["status"] for item in out], ["baseline", "error"])
        self.assertEqual(out[1], {"status": "error", "source_id": "y", "error": "ValueError"})

    def test_poll_manifest_shape_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "sources.json"
            manifest.write_text(json.dumps({"not": "a list"}))
            with self.assertRaises(ValueError):
                poll(self.e, manifest, "2027-01-01", fetch=lambda url: b"<p>x</p>")
            manifest.write_text(json.dumps([SOURCE] * 101))
            with self.assertRaises(ValueError):
                poll(self.e, manifest, "2027-01-01", fetch=lambda url: b"<p>x</p>")


if __name__ == "__main__":
    unittest.main()
