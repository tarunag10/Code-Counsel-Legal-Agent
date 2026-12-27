"""Regression tests for hardening fixes and the redaction/approval-gate additions."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from codecounsel.agents import AGENTS, cite
from codecounsel.cli import main
from codecounsel.engine import Engine
from codecounsel.events import day, parse_envelope, validate
from codecounsel.model import CompatibleModel
from codecounsel.redact import mask, scan_store, scan_text
from codecounsel.store import Store
from codecounsel.watch import observe, assert_source_url
from codecounsel.worker import ingest_inbox

INTAKE = {"title": "Supplier dispute", "client_ref": "C1", "jurisdiction": "England and Wales",
          "summary": "A claim in a court", "tags": ["litigation"]}
SOURCE = {"source_id": "x", "url": "https://www.gov.uk/synthetic", "tags": ["litigation"]}


def run_cli(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, json.loads(out.getvalue())


class StoreErrorHandlingTests(unittest.TestCase):
    def test_directory_path_is_an_actionable_error(self):
        with tempfile.TemporaryDirectory() as d:
            adir = Path(d) / "adir"
            adir.mkdir()
            with self.assertRaises(ValueError) as ctx:
                Store(adir)
        self.assertIn("directory", str(ctx.exception))

    def test_corrupt_database_is_an_actionable_error(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.sqlite"
            p.write_text("not a database")
            with self.assertRaises(ValueError) as ctx:
                Store(p)
        self.assertIn("SQLite", str(ctx.exception))

    def test_read_only_mode_never_creates_a_database(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "missing.sqlite"
            s = Store(p, create=False)
            self.assertEqual(s.query("SELECT count(*) AS n FROM matters")[0]["n"], 0)
            s.close()
            self.assertFalse(p.exists())

    def test_read_only_mode_reports_existing_state(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "matters.sqlite"
            s = Store(p)
            e = Engine(s)
            e.submit("matter.intake", "M1", INTAKE)
            e.drain()
            s.close()
            s = Store(p, create=False)
            self.assertIsNotNone(s.matter("M1"))
            s.close()
            # an existing file is opened read/write but permission-restricted only when created
            self.assertEqual(oct(p.stat().st_mode & 0o777), "0o600")


class ValidationDeterminismTests(unittest.TestCase):
    def test_missing_and_extra_fields_are_sorted(self):
        with self.assertRaises(ValueError) as ctx:
            validate("matter.intake", {"title": "t", "zeta": 1, "alpha": 2})
        msg = str(ctx.exception)
        self.assertIn("missing=['client_ref', 'jurisdiction', 'summary']", msg)
        self.assertIn("extra=['alpha', 'zeta']", msg)
        for _ in range(20):
            with self.assertRaises(ValueError) as again:
                validate("matter.intake", {"title": "t", "zeta": 1, "alpha": 2})
            self.assertEqual(str(again.exception), msg)

    def test_day_reports_invalid_dates_consistently(self):
        for value in ("2027-02-30", "2027-13-01", "2027-1-4", "not-a-date", 20270104, None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as ctx:
                    day(value)
                self.assertEqual(str(ctx.exception), "date must be YYYY-MM-DD")

    def test_envelope_validation_rejects_missing_and_extra_and_bad_ids(self):
        with self.assertRaises(ValueError) as missing:
            parse_envelope({"kind": "matter.intake", "payload": INTAKE})
        self.assertIn("missing envelope fields: matter_id", str(missing.exception))
        with self.assertRaises(ValueError) as extra:
            parse_envelope({"kind": "matter.intake", "matter_id": "M1", "payload": INTAKE, "z": 1})
        self.assertIn("unknown envelope fields: z", str(extra.exception))
        with self.assertRaises(ValueError):
            parse_envelope({"kind": "matter.intake", "matter_id": "../etc", "payload": INTAKE})
        with self.assertRaises(ValueError):
            parse_envelope(["not", "an", "object"])

    def test_envelope_validation_accepts_optional_event_id(self):
        kind, matter, payload, event_id = parse_envelope(
            {"kind": "report.requested", "matter_id": "M1", "payload": {"as_of": "2027-01-04"}, "event_id": "e1"})
        self.assertEqual((kind, matter, event_id), ("report.requested", "M1", "e1"))
        self.assertEqual(payload, {"as_of": "2027-01-04"})


class SourceAllowlistTests(unittest.TestCase):
    def test_observe_rejects_url_off_the_allowlist(self):
        s = Store(":memory:")
        e = Engine(s)
        e.submit("matter.intake", "M1", INTAKE)
        e.drain()
        for url in ("http://www.gov.uk/x", "https://evil.example/x", "https://www.gov.uk/x?a=1"):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    observe(e, {**SOURCE, "url": url}, b"<p>x</p>", "2027-01-01")
        self.assertEqual(s.query("SELECT count(*) AS n FROM events WHERE kind='regulation.observed'")[0]["n"], 0)
        s.close()

    def test_assert_source_url_returns_allowlisted_url(self):
        self.assertEqual(assert_source_url("https://www.gov.uk/x"), "https://www.gov.uk/x")


class ModelResponseTests(unittest.TestCase):
    def model(self, body):
        m = CompatibleModel("http://127.0.0.1:1234/v1", "sample")

        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, n=-1): return body

        class Opener:
            def open(self, request, timeout=None): return Response()

        m.opener = Opener()
        return m

    def test_malformed_provider_envelopes_are_value_errors(self):
        bodies = [
            b"not json",
            b"[]",
            json.dumps({"choices": []}).encode(),
            json.dumps({"choices": [{}]}).encode(),
            json.dumps({"choices": [{"message": {}}]}).encode(),
            json.dumps({"choices": [{"message": {"content": "   "}}]}).encode(),
            json.dumps({"choices": [{"message": {"content": "x" * 12001}}]}).encode(),
        ]
        for body in bodies:
            with self.subTest(body=body[:60]):
                with self.assertRaises(ValueError):
                    self.model(body).draft("instruction", {})

    def test_valid_provider_envelope_returns_content(self):
        body = json.dumps({"choices": [{"message": {"content": "Draft text."}}]}).encode()
        self.assertEqual(self.model(body).draft("i", {}), "Draft text.")

    def test_invalid_candidate_json_is_a_value_error(self):
        m = CompatibleModel("http://127.0.0.1:1234/v1", "sample")
        m.draft = lambda *a, **k: "not a JSON array"
        with self.assertRaises(ValueError) as ctx:
            m.candidates("task", "text", ["a"])
        self.assertIn("candidate JSON", str(ctx.exception))


class InboxHardeningTests(unittest.TestCase):
    def setUp(self):
        self.s = Store(":memory:")
        self.e = Engine(self.s)

    def tearDown(self):
        self.s.close()

    def test_unreadable_file_is_rejected_without_stopping_the_batch(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "01.json").write_text(json.dumps({"kind": "matter.intake", "matter_id": "M1", "payload": INTAKE}))
            (folder / "02.json").write_text(json.dumps({"kind": "matter.intake", "matter_id": "M2", "payload": INTAKE}))
            original_read = Path.read_text

            def flaky(path, *args, **kwargs):
                if path.name == "01.json":
                    raise OSError("simulated read failure")
                return original_read(path, *args, **kwargs)

            with patch.object(Path, "read_text", flaky):
                out = ingest_inbox(self.e, folder)
            self.assertEqual([x["state"] for x in out], ["rejected", "accepted"])
            self.assertEqual(out[0]["error"], "OSError")
            self.assertIsNotNone(self.s.matter("M2"))
            self.assertTrue((folder / "processed" / "02.json").exists())
            self.assertTrue((folder / "rejected" / "01.json").exists())

    def test_accepted_event_is_not_marked_rejected_when_processing_fails(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "01.json").write_text(json.dumps({"kind": "matter.intake", "matter_id": "M1", "payload": INTAKE}))
            with patch.dict(AGENTS, {"matter-intake": lambda c, p: (_ for _ in ()).throw(RuntimeError("boom"))}), \
                 patch.object(Engine, "drain", side_effect=RuntimeError("boom")):
                out = ingest_inbox(self.e, folder)
            self.assertEqual(out[0]["state"], "accepted")
            self.assertEqual(out[0]["drain"], "deferred")
            self.assertTrue((folder / "processed" / "01.json").exists())
            self.assertFalse((folder / "rejected" / "01.json").exists())
            # the event is durably committed and retried on the next drain
            self.assertEqual(self.s.one("SELECT count(*) AS n FROM events")["n"], 1)

    def test_failed_move_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "01.json").write_text(json.dumps({"kind": "matter.intake", "matter_id": "M1", "payload": INTAKE}))
            with patch("codecounsel.worker.os.replace", side_effect=OSError("denied")):
                out = ingest_inbox(self.e, folder)
            self.assertEqual(out[0]["move"], "failed")


class ApprovalGateTests(unittest.TestCase):
    def setUp(self):
        self.s = Store(":memory:")
        self.e = Engine(self.s)
        self.e.submit("matter.intake", "M1", INTAKE)
        self.e.drain()

    def tearDown(self):
        self.s.close()

    def test_pending_lists_drafts_with_qa_state_and_attestations(self):
        out = self.e.pending("M1")
        self.assertEqual(out["count"], 1)
        item = out["pending"][0]
        self.assertEqual(item["kind"], "matter-opening")
        self.assertTrue(item["approvable"])
        self.assertEqual(item["required_attestations"], ["conflict_reviewed"])
        self.assertEqual(item["qa_issues"], [])
        self.assertFalse(item["qa_pending"])
        self.assertEqual(self.e.pending("UNKNOWN")["count"], 0)

    def test_pending_reports_missing_qa_and_stale_artifacts(self):
        self.e.submit("report.requested", "M1", {"as_of": "2027-01-04"})
        self.e.drain()
        self.s.db.execute("DELETE FROM records WHERE kind='qa'")
        out = {i["kind"]: i for i in self.e.pending("M1")["pending"]}
        self.assertTrue(out["client-progress-report"]["qa_pending"])
        self.assertFalse(out["client-progress-report"]["approvable"])

    def test_approval_of_condition_with_missing_record_is_a_value_error(self):
        d_text = "Conditions precedent: deliver at completion."
        self.e.submit("document.received", "M1", {"doc_id": "D1", "version": "v1", "text": d_text,
                                                   "title": "T", "document_type": "transaction"})
        self.e.drain()
        doc = self.s.doc("M1", "D1", "v1")
        self.e.submit("transaction.condition", "M1", {"key": "cp", "label": "CP", "status": "outstanding",
                                                       "evidence": [cite(doc, 0, len(d_text))]})
        self.e.drain()
        a = next(x for x in self.s.artifacts("M1") if x["kind"] == "condition-review")
        self.s.db.execute("DELETE FROM records WHERE kind='condition'")
        with self.assertRaises(ValueError):
            self.e.approve(a["id"], "R", "approve", "Reviewed")

    def test_review_requires_non_blank_reviewer_and_note(self):
        a = self.e.pending("M1")["pending"][0]
        for reviewer, note in (("", "note"), ("R", "   "), ("R", "x" * 2001)):
            with self.subTest(reviewer=reviewer, note=note[:5]):
                with self.assertRaises(ValueError):
                    self.e.approve(a["artifact_id"], reviewer, "approve", note, conflict_reviewed=True)


class RedactionAuditTests(unittest.TestCase):
    def test_mask_keeps_at_most_four_edge_characters(self):
        self.assertEqual(mask("short"), "*****")
        self.assertEqual(mask("4111111111111111"), "41************11")
        self.assertEqual(mask("a@b.co"), "******")

    def test_scan_finds_common_identifiers_with_masked_values(self):
        text = ("Contact jane.smith@example.com or +44 20 7946 0958. Card 4111 1111 1111 1111. "
                "NI AB123456C. Postcode SW1A 1AA. IBAN GB29 NWBK 6016 1331 9268 19.")
        findings, _ = scan_text(text, limit=50)
        categories = {f["category"] for f in findings}
        self.assertTrue({"email", "uk-phone", "card-number", "national-insurance", "uk-postcode", "iban"} <= categories)
        for f in findings:
            self.assertNotIn("jane.smith", f["masked"])
            self.assertNotIn("4111111111111111", f["masked"])
            self.assertLessEqual(len(f["masked"]), len(text))

    def test_card_numbers_require_luhn_and_cover_dates_are_ignored(self):
        findings, _ = scan_text("Reference 1234 5678 9012 3456 and date 2027-01-04.", limit=20)
        self.assertFalse(any(f["category"] == "card-number" for f in findings))
        findings, _ = scan_text("Card 4111 1111 1111 1111.", limit=20)
        self.assertTrue(any(f["category"] == "card-number" for f in findings))

    def test_scan_limits_and_truncation(self):
        findings, truncated = scan_text("mail a1@example.com, a2@example.com, a3@example.com.", limit=2)
        self.assertEqual(len(findings), 2)
        self.assertFalse(truncated)
        findings, truncated = scan_text("a@example.com " * 200, limit=5, max_chars=50)
        self.assertLessEqual(len(findings), 5)
        self.assertTrue(truncated)
        with self.assertRaises(ValueError):
            scan_text("x", limit=0)

    def test_scan_store_reports_masked_findings_only(self):
        s = Store(":memory:")
        e = Engine(s)
        e.submit("matter.intake", "M1", {**INTAKE, "summary": "Email client.person@example.com"})
        e.drain()
        e.submit("document.received", "M1", {"doc_id": "D1", "version": "v1", "title": "T", "document_type": "other",
                                               "text": "Call 020 7946 0958 about the matter."})
        e.drain()
        out = scan_store(s, matter="M1")
        self.assertTrue(out["findings"])
        self.assertIn("email", out["counts"])
        self.assertEqual(out["scanned"]["documents"], 1)
        self.assertEqual(out["scanned"]["matters"], 1)
        self.assertNotIn("client.person@example.com", json.dumps(out))
        self.assertNotIn("020 7946 0958", json.dumps(out))
        with self.assertRaises(ValueError):
            scan_store(s, matter="UNKNOWN")
        s.close()

    def test_scan_store_clean_store_has_no_findings(self):
        s = Store(":memory:")
        e = Engine(s)
        e.submit("matter.intake", "M1", INTAKE)
        e.drain()
        out = scan_store(s)
        self.assertEqual(out["findings"], [])
        self.assertFalse(out["truncated"])
        s.close()


class CliHardeningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)

    def test_version_flags(self):
        for module in ("codecounsel.cli", "codecounsel.specialists.__main__"):
            with self.subTest(module=module):
                with self.assertRaises(SystemExit) as ctx, redirect_stdout(io.StringIO()):
                    __import__(module, fromlist=["main"]).main(["--version"])
                self.assertEqual(ctx.exception.code, 0)

    def test_validate_event_accepts_and_rejects_offline(self):
        good = self.dir / "good.json"
        good.write_text(json.dumps({"kind": "matter.intake", "matter_id": "M1", "payload": INTAKE}))
        code, out = run_cli(["validate-event", str(good)])
        self.assertEqual(code, 0)
        self.assertTrue(out["valid"])
        bad = self.dir / "bad.json"
        bad.write_text(json.dumps({"kind": "tick", "matter_id": "M1", "payload": {"as_of": "2027-01-04"}}))
        code, out = run_cli(["validate-event", str(bad)])
        self.assertEqual(code, 1)
        self.assertFalse(out["valid"])
        self.assertIn("internal event", out["message"])
        self.assertFalse((self.dir / "private").exists())

    def test_read_only_commands_do_not_create_the_database(self):
        db = self.dir / "private" / "matters.sqlite"
        code, out = run_cli(["--db", str(db), "status"])
        self.assertEqual(code, 0)
        self.assertEqual(out, {"jobs": [], "matters": [], "artifact_counts": []})
        self.assertFalse(db.exists())
        code, out = run_cli(["--db", str(db), "approvals"])
        self.assertEqual((code, out["count"]), (0, 0))
        self.assertFalse(db.exists())

    def test_bad_database_path_returns_json_error_not_traceback(self):
        code, out = run_cli(["--db", str(self.dir), "status"])
        self.assertEqual(code, 1)
        self.assertIn("directory", out["message"])

    def test_approvals_and_audit_sensitive_commands(self):
        db = self.dir / "private" / "matters.sqlite"
        event = self.dir / "event.json"
        event.write_text(json.dumps({"kind": "matter.intake", "matter_id": "M1",
                                     "payload": {**INTAKE, "summary": "Email person@example.com"}}))
        self.assertEqual(run_cli(["--db", str(db), "submit", str(event)])[0], 0)
        self.assertEqual(run_cli(["--db", str(db), "run"])[0], 0)
        code, out = run_cli(["--db", str(db), "approvals", "--matter", "M1"])
        self.assertEqual(code, 0)
        self.assertEqual(out["pending"][0]["kind"], "matter-opening")
        code, out = run_cli(["--db", str(db), "audit-sensitive", "--matter", "M1"])
        self.assertEqual(code, 0)
        self.assertIn("email", out["counts"])


class SpecialistRuntimeTests(unittest.TestCase):
    def test_reconfiguring_the_same_profile_does_not_bump_revision_or_audit(self):
        from codecounsel.specialists.runtime import Runtime
        s = Store(":memory:")
        rt = Runtime(s)
        rt.core.submit("matter.intake", "M1", {**INTAKE, "practice": "conveyancing"})
        rt.core.drain()
        rt.configure("M1", "conveyancing", "leasehold-purchase")
        rt.drain()
        audit_before = s.query("SELECT count(*) AS n FROM audit WHERE action='specialist.profile-selected'")[0]["n"]
        rev_before = s.one("SELECT revision FROM specialist_profiles WHERE matter_id='M1'")["revision"]
        rt.configure("M1", "conveyancing", "leasehold-purchase")
        rt.drain()
        self.assertEqual(s.one("SELECT revision FROM specialist_profiles WHERE matter_id='M1'")["revision"], rev_before)
        self.assertEqual(s.query("SELECT count(*) AS n FROM audit WHERE action='specialist.profile-selected'")[0]["n"], audit_before)
        s.close()


class EvalSuiteTests(unittest.TestCase):
    def test_offline_eval_suite_passes(self):
        import importlib.util
        path = Path(__file__).resolve().parents[1] / "evals" / "run_evals.py"
        spec = importlib.util.spec_from_file_location("codecounsel_evals", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report = module.run(path.parent / "cases" / "core-runtime.json")
        self.assertEqual(report["failed"], 0, report["results"])
        self.assertGreaterEqual(report["passed"], 6)

    def test_eval_cases_file_has_unique_ids_and_known_scenarios(self):
        import importlib.util
        path = Path(__file__).resolve().parents[1] / "evals" / "run_evals.py"
        spec = importlib.util.spec_from_file_location("codecounsel_evals", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite = json.loads((path.parent / "cases" / "core-runtime.json").read_text())
        ids = [c["id"] for c in suite["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(c["scenario"] in module.SCENARIOS for c in suite["cases"]))
        self.assertTrue(all(c["expect"] for c in suite["cases"]))


if __name__ == "__main__":
    unittest.main()
