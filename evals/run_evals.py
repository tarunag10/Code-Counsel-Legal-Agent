"""Deterministic offline eval runner for Code Counsel Legal Agent.

Usage: python evals/run_evals.py [--suite evals/cases/core-runtime.json]

Every case runs against a fresh in-memory SQLite database with no network access and
no model enabled. Exit code is 1 if any case fails.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from codecounsel.agents import AGENT_NAMES, cite  # noqa: E402
from codecounsel.demo import run_demo  # noqa: E402
from codecounsel.engine import Engine  # noqa: E402
from codecounsel.redact import scan_store  # noqa: E402
from codecounsel.store import Store, digest, dump  # noqa: E402

INTAKE = {"title": "Supplier dispute", "client_ref": "C1", "jurisdiction": "England and Wales",
          "summary": "A claim in a court", "tags": ["litigation"]}


def _fresh():
    store = Store(":memory:")
    return store, Engine(store)


def scenario_demo_contract(_params):
    s, e = _fresh()
    out = run_demo(e)
    jobs = out["jobs"]
    artefacts = s.artifacts("DEMO-001")
    readiness = next(a for a in artefacts if a["kind"] == "transaction-readiness")
    result = {
        "all_agents_done": all(j["state"] == "done" for j in jobs),
        "agents_seen": len({j["agent"] for j in jobs} & set(AGENT_NAMES)),
        "drafts": out["drafts"],
        "audit_valid": out["audit_valid"],
        "completion_authorised": readiness["data"]["completion_authorised"],
    }
    s.close()
    return result


def scenario_demo_determinism(_params):
    def fingerprint():
        s, e = _fresh()
        run_demo(e)
        rows = s.query("SELECT kind, agent, data, evidence FROM artifacts ORDER BY id")
        value = digest(dump(rows))
        s.close()
        return value

    return {"identical": fingerprint() == fingerprint()}


def scenario_approval_gate(_params):
    s, e = _fresh()
    result = {}
    e.submit("matter.intake", "M1", INTAKE)
    e.run_one()  # matter-intake only, QA job still queued
    draft = next(a for a in s.artifacts("M1") if a["kind"] == "matter-opening")
    try:
        e.approve(draft["id"], "Reviewer", "approve", "Reviewed", conflict_reviewed=True)
        result["approve_without_qa_fails"] = False
    except ValueError:
        result["approve_without_qa_fails"] = True
    e.drain()
    try:
        e.approve(draft["id"], "Reviewer", "approve", "Reviewed")
        result["approve_without_attestation_fails"] = False
    except ValueError:
        result["approve_without_attestation_fails"] = True
    e.approve(draft["id"], "Reviewer", "approve", "Reviewed", conflict_reviewed=True)
    result["approve_with_attestation_succeeds"] = s.artifact(draft["id"])["status"] == "approved"
    result["status_after_approval"] = s.matter("M1")["status"]
    s.close()
    return result


def scenario_citation_integrity(_params):
    s, e = _fresh()
    e.submit("matter.intake", "M1", INTAKE)
    e.drain()
    text = "Please confirm by 2027-01-04. Confidential legal advice and termination notice."
    e.submit("document.received", "M1", {"doc_id": "D1", "version": "v1", "text": text,
                                          "title": "T", "document_type": "contract"})
    e.drain()
    doc = s.doc("M1", "D1", "v1")
    citation = cite(doc, 0, len(text))
    result = {
        "valid_citation": s.validate_citation("M1", citation) is None,
        "tampered_quote_rejected": s.validate_citation("M1", {**citation, "quote": "fabricated"}) is not None,
        "cross_matter_rejected": s.validate_citation("M2", citation) is not None,
    }
    e.submit("document.received", "M1", {"doc_id": "D1", "version": "v2", "text": "Superseding text.",
                                          "title": "T", "document_type": "contract"})
    e.drain()
    result["superseded_rejected"] = s.validate_citation("M1", citation) is not None
    s.close()
    return result


def scenario_redaction_audit(_params):
    s, e = _fresh()
    e.submit("matter.intake", "M1", {**INTAKE, "summary": "Contact person.person@example.com"})
    e.drain()
    e.submit("document.received", "M1", {"doc_id": "D1", "version": "v1", "title": "T",
                                          "document_type": "other", "text": "Call 020 7946 0958 about the matter."})
    e.drain()
    out = scan_store(s, matter="M1")
    payload = json.dumps(out)
    result = {
        "categories_include": sorted({f["category"] for f in out["findings"] if f["category"] in {"email", "uk-phone"}}),
        "raw_values_absent": "person.person@example.com" not in payload and "020 7946 0958" not in payload,
        "required_fields": sorted(out.keys() & {"findings", "counts", "limitations"}),
    }
    s.close()
    return result


def scenario_approvals_report(_params):
    s, e = _fresh()
    e.submit("matter.intake", "M1", INTAKE)
    e.drain()
    out = e.pending("M1")
    first = out["pending"][0]
    result = {
        "count": out["count"],
        "kind": first["kind"],
        "required_attestations": first["required_attestations"],
        "approvable": first["approvable"],
    }
    s.close()
    return result


SCENARIOS = {
    "demo_contract": scenario_demo_contract,
    "demo_determinism": scenario_demo_determinism,
    "approval_gate": scenario_approval_gate,
    "citation_integrity": scenario_citation_integrity,
    "redaction_audit": scenario_redaction_audit,
    "approvals_report": scenario_approvals_report,
}


def check(case, result):
    problems = []
    for key, expected in case["expect"].items():
        actual = result.get(key)
        if isinstance(expected, list):
            if sorted(actual or []) != sorted(expected):
                problems.append(f"{key}: expected {expected!r}, got {actual!r}")
        elif actual != expected:
            problems.append(f"{key}: expected {expected!r}, got {actual!r}")
    return problems


def run(suite_path):
    suite = json.loads(Path(suite_path).read_text())
    if suite.get("schema_version") != 1:
        raise SystemExit("unsupported eval suite schema_version")
    results = []
    for case in suite["cases"]:
        scenario = SCENARIOS.get(case["scenario"])
        if scenario is None:
            results.append({"id": case["id"], "passed": False, "problems": ["unknown scenario"]})
            continue
        try:
            actual = scenario(case.get("params", {}))
            problems = check(case, actual)
        except Exception as exc:  # noqa: BLE001 - report error type only, never content
            results.append({"id": case["id"], "passed": False, "problems": [type(exc).__name__]})
            continue
        results.append({"id": case["id"], "passed": not problems, "problems": problems})
    return {"suite": suite["suite"], "passed": sum(r["passed"] for r in results),
            "failed": sum(not r["passed"] for r in results), "results": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run offline deterministic evals.")
    parser.add_argument("--suite", default=str(Path(__file__).resolve().parent / "cases" / "core-runtime.json"))
    args = parser.parse_args(argv)
    report = run(args.suite)
    print(json.dumps(report, indent=2))
    return 1 if report["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
