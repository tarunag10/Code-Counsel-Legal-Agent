import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from codecounsel.agents import AGENT_NAMES
from codecounsel.cli import main

PAYLOAD = {
    "title": "Supplier dispute",
    "client_ref": "C1",
    "jurisdiction": "England and Wales",
    "summary": "A claim in a court",
    "tags": ["litigation"],
}


def run_cli(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, json.loads(out.getvalue())


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.db = str(self.dir / "private" / "matters.sqlite")

    def event_file(self, envelope=None, name="event.json"):
        path = self.dir / name
        path.write_text(json.dumps(envelope or {"kind": "matter.intake", "matter_id": "M1", "payload": PAYLOAD}))
        return path

    def test_agents_command_lists_registered_agents(self):
        code, out = run_cli(["--db", ":memory:", "agents"])
        self.assertEqual(code, 0)
        self.assertEqual(out, list(AGENT_NAMES))

    def test_submit_run_and_status_happy_path(self):
        path = self.event_file()
        code, submitted = run_cli(["--db", self.db, "submit", str(path)])
        self.assertEqual(code, 0)
        self.assertIn("event", submitted)

        code, jobs = run_cli(["--db", self.db, "run"])
        self.assertEqual(code, 0)
        self.assertTrue(jobs)
        self.assertTrue(all(job["state"] == "done" for job in jobs))

        code, status = run_cli(["--db", self.db, "status"])
        self.assertEqual(code, 0)
        self.assertEqual(status["matters"], [{"id": "M1", "status": "provisional"}])
        self.assertEqual(status["jobs"], [{"state": "done", "count": len(jobs)}])

        code, audit = run_cli(["--db", self.db, "audit-verify"])
        self.assertEqual(code, 0)
        self.assertTrue(audit["valid"])

    def test_show_reports_missing_matter_as_null(self):
        code, out = run_cli(["--db", self.db, "show", "UNKNOWN"])
        self.assertEqual(code, 0)
        self.assertEqual(out, {"matter": None, "records": [], "artifacts": []})

    def test_memory_database_is_isolated_between_invocations(self):
        code, _ = run_cli(["--db", ":memory:", "submit", str(self.event_file())])
        self.assertEqual(code, 0)

        code, status = run_cli(["--db", ":memory:", "status"])
        self.assertEqual(code, 0)
        self.assertEqual(status, {"jobs": [], "matters": [], "artifact_counts": []})

    def test_missing_event_file_exits_one_with_json_error(self):
        code, out = run_cli(["--db", ":memory:", "submit", str(self.dir / "absent.json")])
        self.assertEqual(code, 1)
        self.assertEqual(out["error"], "FileNotFoundError")

    def test_unknown_envelope_field_exits_one(self):
        path = self.event_file(
            {"kind": "matter.intake", "matter_id": "M1", "payload": PAYLOAD, "unexpected": True}
        )
        code, out = run_cli(["--db", ":memory:", "submit", str(path)])
        self.assertEqual(code, 1)
        self.assertEqual(out["error"], "ValueError")

    def test_invalid_json_exits_one(self):
        path = self.dir / "bad.json"
        path.write_text("{bad")
        code, out = run_cli(["--db", ":memory:", "submit", str(path)])
        self.assertEqual(code, 1)
        self.assertEqual(out["error"], "JSONDecodeError")

    def test_oversized_event_file_is_rejected(self):
        path = self.dir / "big.json"
        path.write_text(" " * 2_200_001)
        code, out = run_cli(["--db", ":memory:", "submit", str(path)])
        self.assertEqual(code, 1)
        self.assertEqual(out["message"], "event file too large")

    def test_unknown_command_is_an_argparse_error(self):
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
            main(["--db", ":memory:", "not-a-command"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("invalid choice", err.getvalue())

    def test_missing_required_argument_is_an_argparse_error(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
            main(["--db", ":memory:", "show"])
        self.assertEqual(ctx.exception.code, 2)

    def test_demo_runs_on_memory_database(self):
        code, out = run_cli(["--db", ":memory:", "demo"])
        self.assertEqual(code, 0)
        self.assertTrue(out["audit_valid"])
        self.assertEqual(out["drafts"], 26)

    def test_model_flag_requires_configured_environment(self):
        import os
        from unittest.mock import patch

        with patch.dict(os.environ, {}, clear=True):
            code, out = run_cli(["--db", ":memory:", "--model", "agents"])
        self.assertEqual(code, 1)
        self.assertEqual(out["error"], "ValueError")


if __name__ == "__main__":
    unittest.main()
