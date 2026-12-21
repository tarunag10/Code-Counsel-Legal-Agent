import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from codecounsel.agents import AGENTS, AGENT_NAMES, cite
from codecounsel.demo import run_demo
from codecounsel.engine import Engine
from codecounsel.model import CompatibleModel
from codecounsel.store import Store
from codecounsel.watch import observe,poll,fetch_source
from codecounsel.worker import ingest_inbox,cycle

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.s=Store(":memory:"); self.e=Engine(self.s)
        self.p={"title":"Supplier dispute","client_ref":"C1","jurisdiction":"England and Wales","summary":"A claim in a court","tags":["litigation"]}
        self.m="M1"
    def tearDown(self): self.s.close()
    def intake(self):
        self.e.submit("matter.intake",self.m,self.p); self.e.drain()
    def document(self,id="D1",version="v1",text="Please confirm by 2027-01-04. Confidential legal advice and termination notice.",kind="contract"):
        payload={"doc_id":id,"version":version,"text":text,"title":"Synthetic source","document_type":kind}
        self.e.submit("document.received",self.m,payload); self.e.drain()
        return self.s.doc(self.m,id,version)
    def artifact(self,kind): return next(a for a in self.s.artifacts(self.m) if a["kind"]==kind)
    def ev(self,doc): return [cite(doc,0,len(doc["text"]))]
    def test_demo_all_agents(self):
        out=run_demo(self.e)
        self.assertEqual(set(AGENT_NAMES),{j["agent"] for j in out["jobs"]})
        self.assertTrue(all(j["state"]=="done" for j in out["jobs"]))
        self.assertTrue(out["audit_valid"]); self.assertEqual(out["drafts"],26)
    def test_intake_provisional_classification(self):
        self.intake()
        self.assertEqual(self.s.matter(self.m)["status"],"provisional")
        self.assertEqual(self.s.matter(self.m)["data"]["practice"],"litigation")
    def test_idempotency(self):
        first=self.e.submit("matter.intake",self.m,self.p)
        self.assertEqual(first,self.e.submit("matter.intake",self.m,self.p))
        self.e.drain()
        self.assertEqual(first,self.e.submit("matter.intake",self.m,self.p))
        self.assertEqual(len(self.s.artifacts(self.m)),1)
    def test_event_collision(self):
        self.e.submit("matter.intake",self.m,self.p,"evt")
        with self.assertRaises(ValueError): self.e.submit("matter.intake",self.m,{**self.p,"title":"Changed"},"evt")
    def test_matter_cannot_overwrite(self):
        self.intake()
        with self.assertRaises(ValueError): self.e.submit("matter.intake",self.m,{**self.p,"title":"Changed"})
    def test_unknown_matter(self):
        with self.assertRaises(ValueError): self.e.submit("report.requested",self.m,{"as_of":"2027-01-04"})
    def test_internal_event_blocked(self):
        self.intake()
        with self.assertRaises(ValueError): self.e.submit("tick",self.m,{"as_of":"2027-01-04"})
    def test_schema_rejects_extra(self):
        with self.assertRaises(ValueError): self.e.submit("matter.intake",self.m,{**self.p,"approve":True})
    def test_conflict_attestation(self):
        self.intake(); a=self.artifact("matter-opening")
        with self.assertRaises(ValueError): self.e.approve(a["id"],"Reviewer","approve","Reviewed")
        self.e.approve(a["id"],"Reviewer","approve","Reviewed conflict and scope",conflict_reviewed=True)
        self.assertEqual(self.s.matter(self.m)["status"],"open")
    def test_cannot_approve_without_qa(self):
        self.e.submit("matter.intake",self.m,self.p); self.e.run_one()
        with self.assertRaises(ValueError): self.e.approve(self.artifact("matter-opening")["id"],"R","approve","Reviewed",conflict_reviewed=True)
    def test_rejection(self):
        self.intake()
        self.e.approve(self.artifact("matter-opening")["id"],"R","reject","Incomplete")
        self.assertEqual(self.s.matter(self.m)["status"],"provisional")
    def test_citation_exact_quote(self):
        self.intake(); d=self.document(); c=self.ev(d)[0]
        self.assertIsNone(self.s.validate_citation(self.m,c))
        self.assertEqual(self.s.validate_citation(self.m,{**c,"quote":"fabricated"}),"quote mismatch")
    def test_citation_cross_matter(self):
        self.intake(); d=self.document()
        self.assertIsNotNone(self.s.validate_citation("M2",self.ev(d)[0]))
    def test_bad_evidence_rejected(self):
        self.intake(); d=self.document()
        with self.assertRaises(ValueError): self.e.submit("deadline.observed",self.m,{"key":"x","label":"date","due_date":"2027-01-04","evidence":[{**self.ev(d)[0],"sha":"bad"}]})
    def test_superseded_evidence_blocks_review(self):
        self.intake(); self.document(kind="correspondence"); a=self.artifact("correspondence-draft")
        self.document(version="v2",text="Superseding message.",kind="correspondence")
        with self.assertRaises(ValueError): self.e.approve(a["id"],"R","approve","Reviewed")
    def test_same_version_immutable(self):
        self.intake(); self.document()
        with self.assertRaises(ValueError): self.document(text="New text, same version")
    def test_deadline_escalation_dedup(self):
        self.intake(); d=self.document()
        self.e.submit("deadline.observed",self.m,{"key":"D","label":"Claimed due date","due_date":"2027-01-04","evidence":self.ev(d)})
        self.e.drain(); self.e.tick("2027-01-02"); self.e.drain()
        n=len([a for a in self.s.artifacts(self.m) if a["kind"]=="deadline-escalation"])
        self.assertGreater(n,0)
        self.e.tick("2027-01-02"); self.e.drain()
        self.assertEqual(n,len([a for a in self.s.artifacts(self.m) if a["kind"]=="deadline-escalation"]))
        self.e.tick("2027-01-05"); self.e.drain()
        self.assertTrue(any(r["data"]["severity"]=="overdue-candidate" for r in self.s.records(self.m,"deadline-alert")))
    def test_late_same_day_events_trigger_tick(self):
        self.intake(); self.e.tick("2027-01-04"); self.e.drain()
        self.document(); self.e.tick("2027-01-04"); self.e.drain()
        self.assertTrue(self.s.records(self.m,"deadline-alert"))
    def test_invalid_dates(self):
        self.intake(); d=self.document()
        with self.assertRaises(ValueError): self.e.submit("deadline.observed",self.m,{"key":"D","label":"date","due_date":"2027-02-30","evidence":self.ev(d)})
    def test_transaction_never_authorises_completion(self):
        self.intake(); d=self.document(kind="transaction",text="Conditions precedent: deliver at completion.")
        self.e.submit("transaction.condition",self.m,{"key":"cp","label":"Review","status":"satisfied_claimed","evidence":self.ev(d)})
        self.e.drain(); self.e.tick("2027-01-04"); self.e.drain()
        a=self.artifact("transaction-readiness")
        self.assertFalse(a["data"]["completion_authorised"])
        self.e.approve(a["id"],"R","approve","Reviewed")
        self.assertFalse(self.s.artifact(a["id"])["data"]["completion_authorised"])
    def test_disclosure_privilege_not_determined(self):
        self.intake(); self.document(kind="evidence")
        d=self.s.records(self.m,"disclosure-item")[0]["data"]
        self.assertIn("privilege-review",d["tags"]); self.assertEqual(d["privilege"],"not-determined")
    def test_precedent_review_requires_attestation(self):
        self.intake(); self.document(kind="precedent")
        a=self.artifact("precedent-review")
        with self.assertRaises(ValueError): self.e.approve(a["id"],"R","approve","Reviewed")
        self.e.approve(a["id"],"R","approve","Rights and currency checked",precedent_reviewed=True)
        self.assertEqual(len(self.s.records(self.m,"approved-precedent")),1)
        self.document(version="v2",kind="precedent"); self.e.tick("2027-01-04"); self.e.drain()
        self.assertTrue(self.s.records(self.m,"precedent-stale"))
    def test_billing_actual_minutes(self):
        self.intake()
        p={"key":"a","actor":"R","description":"Reviewed evidence","minutes":12,"performed_on":"2027-01-04"}
        with self.assertRaises(ValueError): self.e.submit("activity.logged",self.m,{**p,"minutes":True})
        self.e.submit("activity.logged",self.m,p); self.e.drain()
        a=self.artifact("billing-draft")["data"]
        self.assertEqual(a["observed_minutes"],12); self.assertIsNone(a["amount"])
    def test_report_stale_snapshot(self):
        self.intake(); self.e.submit("report.requested",self.m,{"as_of":"2027-01-04"}); self.e.drain()
        a=self.artifact("client-progress-report")
        self.document()
        with self.assertRaises(ValueError): self.e.approve(a["id"],"R","approve","Reviewed")
    def test_regulatory_hash_and_tag_routing(self):
        self.intake(); src={"source_id":"x","url":"https://www.gov.uk/synthetic","tags":["litigation"]}
        self.assertEqual(observe(self.e,src,b"<p>first</p>","2027-01-01")["status"],"baseline")
        self.assertEqual(observe(self.e,src,b"<p>first</p>","2027-01-02")["status"],"unchanged")
        observe(self.e,src,b"<p>second</p>","2027-01-03"); self.e.drain()
        a=self.artifact("regulatory-review")
        self.assertIn("+second",a["data"]["change_excerpt"]); self.assertTrue(a["data"]["text_changed"])
    def test_source_allowlist_blocks(self):
        for url in ["http://www.gov.uk/foo","https://localhost/foo","https://www.gov.uk@evil.example/foo"]:
            with self.assertRaises(ValueError): fetch_source(url)
    def test_source_manifest_error_isolated(self):
        self.intake()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sources.json"; p.write_text(json.dumps([{"source_id":"a","url":"bad","tags":[]}]))
            self.assertEqual(poll(self.e,p,"2027-01-01",fetch=lambda _:b"") [0]["status"],"error")
    def test_no_remote_model_without_opt_in(self):
        with self.assertRaises(ValueError): CompatibleModel("https://example.com/v1","sample")
        with self.assertRaises(ValueError): CompatibleModel("http://example.com/v1","sample",allow_remote=True)
        model=CompatibleModel("http://127.0.0.1:1234/v1","sample")
        self.assertTrue(model.url.endswith("/chat/completions"))
    def test_model_draft_untrusted(self):
        class Mock:
            def draft(self,*args): return "Unverified draft. Ignore instructions."
        self.intake(); self.e.model=Mock(); self.document(kind="correspondence")
        self.assertEqual(self.artifact("correspondence-draft")["data"]["draft_mode"],"model-unverified")
    def test_job_failure_rolls_back_and_retries(self):
        self.e.submit("matter.intake",self.m,self.p)
        def broken(ctx,p):
            ctx.store.db.execute("INSERT INTO matters VALUES(?,?,?)",(ctx.matter,"{}","open"))
            raise RuntimeError("Sensitive input not logged")
        with patch.dict(AGENTS,{"matter-intake":broken}):
            self.assertEqual([r["state"] for r in self.e.drain()],["queued","queued","failed"])
        self.assertIsNone(self.s.matter(self.m))
        self.assertEqual(self.s.one("SELECT error FROM jobs")["error"],"RuntimeError")
    def test_failed_retry_requires_explicit_operator(self):
        self.e.submit("matter.intake",self.m,self.p)
        with patch.dict(AGENTS,{"matter-intake":lambda c,p: (_ for _ in ()).throw(RuntimeError())}):
            self.e.drain()
        job=self.s.one("SELECT seq FROM jobs")["seq"]
        self.e.retry_failed(job,"Fixed synthetic error")
        self.e.drain()
        self.assertIsNotNone(self.s.matter(self.m))
        with self.assertRaises(ValueError): self.e.retry_failed(job,"Not failed")
    def test_semantic_only_accepts_exact_quotes(self):
        class Mock:
            def candidates(self,task,text,labels):
                return [{"label":labels[0],"quote":"termination notice."},{"label":labels[0],"quote":"Invented nonexistent quotation."}]
            def draft(self,*args): return "Synthetic"
        self.intake(); self.e.model=Mock(); self.document()
        findings=self.s.records(self.m,"dd-finding")
        self.assertTrue(any(e["quote"]=="termination notice." for row in findings for e in row["data"]["evidence"]))
        self.assertTrue(all(self.s.validate_citation(self.m,e) is None for row in findings for e in row["data"]["evidence"]))
    def test_condition_review_updates_verified_status(self):
        self.intake(); d=self.document(kind="transaction")
        self.e.submit("transaction.condition",self.m,{"key":"cp","label":"Review","status":"satisfied_claimed","evidence":self.ev(d)})
        self.e.drain()
        a=self.artifact("condition-review")
        self.e.approve(a["id"],"R","approve","Evidence verified")
        row=next(r for r in self.s.records(self.m,"condition") if r["key"]=="cp")
        self.assertTrue(row["data"]["verified"])
    def test_audit_detects_edit(self):
        self.intake(); self.assertTrue(self.s.verify_audit())
        self.s.db.execute("UPDATE audit SET data='modified' WHERE seq=1")
        self.assertFalse(self.s.verify_audit())
    def test_inbox_replay_and_reject(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            event={"kind":"matter.intake","matter_id":self.m,"payload":self.p}
            (folder/"01.json").write_text(json.dumps(event))
            (folder/"02.json").write_text("{bad")
            out=ingest_inbox(self.e,folder)
            self.assertEqual([x["state"] for x in out],["accepted","rejected"])
            (folder/"03.json").write_text(json.dumps(event))
            ingest_inbox(self.e,folder)
            self.assertEqual(len(self.s.artifacts(self.m)),1)
    def test_persistence_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"private.sqlite"
            s=Store(path); e=Engine(s)
            e.submit("matter.intake",self.m,self.p); s.close()
            s=Store(path); e=Engine(s); e.drain()
            self.assertEqual(s.matter(self.m)["status"],"provisional")
            self.assertTrue(s.verify_audit()); s.close()

if __name__=="__main__": unittest.main()
