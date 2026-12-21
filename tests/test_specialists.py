import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from codecounsel.store import Store
from codecounsel.specialists.knowledge import Knowledge
from codecounsel.specialists.agents import options,plan,screen
from codecounsel.specialists.adapters import reconcile,validate_envelope
from codecounsel.specialists.runtime import Runtime,cycle
from codecounsel.specialists.demo import demo

SCHEMA=importlib.util.find_spec("jsonschema") is not None

class SpecialistsTests(unittest.TestCase):
    def setUp(self):
        self.s=Store(":memory:");self.r=Runtime(self.s);self.k=self.r.k
    def tearDown(self):self.s.close()
    def matter(self,mid="M1",practice="conveyancing",tags=None):
        self.r.core.submit("matter.intake",mid,{"title":"Fictional test","client_ref":"SYNTHETIC","jurisdiction":"England and Wales","summary":"Synthetic","practice":practice,"tags":tags or []})
        self.r.core.drain()
    def doc(self,mid="M1",version="v1",text="Charge and restriction. Notice must be reviewed.",typ="evidence"):
        self.r.core.submit("document.received",mid,{"doc_id":"D1","version":version,"title":"Fictional evidence","document_type":typ,"text":text})
        self.r.core.drain()
        return self.s.doc(mid,"D1",version)
    def binding(self,mid="M1",version="v1"):
        doc=self.s.doc(mid,"D1",version)
        return {"D1":{"doc_id":"D1","version":version,"sha":doc["sha"]}}
    def contract(self,mid="M1",quote="Charge and restriction"):
        d=self.s.doc(mid,"D1","v1")
        p={"matter_id":mid,"documents":[{"id":"D1","version":"v1","sha256":d["sha"],"page_count":1,"coverage":"partial"}],
           "issues":[{"id":"I1","document_id":"D1","page":1,"quote":quote,"status":"open"}],"changes":[],"decisions":[]}
        return {"format":"contract-trace","matter_id":mid,"payload":p,"bindings":self.binding(mid)}
    def convey(self,mid="M1"):
        p={"agent_id":"title-investigation","matter_id":mid,"state":"partial",
           "findings":[{"key":"title.issue","kind":"issue","status":"evidenced","value":"Charge","risk_levels":["R3"],
            "evidence":[{"document_id":"D1","locator":"quote:Charge and restriction"}],"authorities":[]}],"checks":[],"actions":[]}
        return {"format":"conveyancing-handoff","matter_id":mid,"payload":p,"bindings":self.binding(mid)}
    def litigation(self,mid="M1",start=0):
        p={"role":"evidence","matter_id":mid,"finding_keys":["review"],"checks":{"coverage":{"status":"unverified","basis":"Synthetic","authority_ids":["CPR6"],
           "evidence":[{"document_id":"D1","document_version":"v1","locator":"document","quote":"Charge","start":start,"end":start+6}]}}}
        return {"format":"litigation-evidence-handoff","matter_id":mid,"payload":p,"bindings":self.binding(mid)}
    def test_manifest_all_files(self):
        v=self.k.verify()
        self.assertFalse(v["failures"]);self.assertEqual(sum(v["verified_counts"].values()),321)
    def test_lookup_form_rule_and_search(self):
        self.assertTrue(self.k.lookup("conveyancing","TR1"))
        self.assertTrue(self.k.lookup("litigation","cpr.6.14"))
        self.assertTrue(self.k.search("contract","renewal",3))
    def test_profile_counts(self):
        self.assertEqual(len(options(self.k,"conveyancing")),39)
        self.assertEqual(len(options(self.k,"litigation")),3)
        self.assertEqual(len(options(self.k,"contract")),7)
    def test_plan_never_clears_stages(self):
        p=plan(self.k,"conveyancing","registered-freehold-purchase")
        self.assertEqual(len(p["stages"]),15)
        self.assertTrue(all(x["status"]=="outstanding-review" for x in p["stages"]))
        self.assertTrue(p["human_approval_required"]);self.assertEqual(len(p["role_tasks"]),10)
    def test_invalid_profile(self):
        with self.assertRaises(ValueError):plan(self.k,"contract","invented")
    def test_profile_requires_selection(self):
        p=plan(self.k,"litigation")
        self.assertTrue(p["route_selection_required"])
    def test_automatic_screen_and_plan(self):
        self.matter(tags=["registered-freehold-purchase"]);self.doc()
        r=self.r.drain()
        self.assertEqual(len(r["specialist_jobs"]),2)
        a=[x for x in self.s.artifacts("M1") if x["agent"]=="conveyancing-specialist"]
        self.assertEqual(len(a),2)
        self.assertTrue(any(x["evidence"] for x in a))
        self.assertEqual(self.r.drain()["specialist_jobs"],[])
    def test_explicit_profile_revision(self):
        self.matter()
        for profile in ("leasehold-purchase","registered-freehold-purchase","leasehold-purchase"):
            self.r.configure("M1","conveyancing",profile);self.r.drain()
        row=self.s.records("M1","specialist-plan")[0]
        self.assertEqual(row["data"]["profile"],"leasehold-purchase");self.assertEqual(row["data"]["profile_revision"],3)
    def test_superseded_document_skips(self):
        self.matter();self.doc();self.doc(version="v2",text="Current restriction.")
        self.r.drain()
        self.assertTrue(any(x["data"].get("status")=="superseded-not-screened" for x in self.s.records("M1","specialist-screen")))
    def test_contract_trace_original_preserved(self):
        self.matter(practice="commercial");self.doc();e=self.contract()
        job=self.r.import_handoff(e); self.assertEqual(job,self.r.import_handoff(e))
        self.r.drain()
        rec=self.s.records("M1","specialist-handoff")[0]["data"]
        self.assertEqual(rec["original_payload"],e["payload"])
        self.assertIn("issue open: I1",rec["blockers"]);self.assertFalse(rec["legal_approval_verified"])
        a=next(a for a in self.s.artifacts("M1") if a["kind"]=="specialist-import-review")
        self.assertEqual(len(a["evidence"]),1)
    def test_contract_source_hash_mismatch(self):
        self.matter(practice="commercial");self.doc();e=self.contract()
        e["payload"]["documents"][0]["sha256"]="a"*64
        r,c=reconcile(self.k,self.s,e)
        self.assertEqual(c,[]);self.assertTrue(any("hash differs" in x for x in r["blockers"]))
    def test_ambiguous_quote(self):
        self.matter(practice="commercial");self.doc(text="Charge and restriction. Charge and restriction.")
        r,c=reconcile(self.k,self.s,self.contract());self.assertFalse(c);self.assertTrue(any("ambiguous" in b for b in r["blockers"]))
    def test_contract_missing_binding(self):
        self.matter(practice="commercial");self.doc();e=self.contract();e["bindings"]={}
        r,c=reconcile(self.k,self.s,e);self.assertEqual(c,[]);self.assertTrue(any("binding missing" in x for x in r["blockers"]))
    def test_cross_matter_rejected(self):
        self.matter(practice="commercial");self.doc();e=self.contract();e["matter_id"]="M2"
        with self.assertRaises(ValueError):self.r.import_handoff(e)
    def test_binding_cross_matter_not_adopted(self):
        self.matter("M1","commercial");self.matter("M2","commercial");self.doc("M1")
        e=self.contract("M1");e["matter_id"]="M2";e["payload"]["matter_id"]="M2"
        data,c=reconcile(self.k,self.s,e);self.assertFalse(c);self.assertTrue(any("mismatch" in x for x in data["blockers"]))
    def test_contract_handoff_no_quotes(self):
        self.matter(practice="commercial");e={"format":"contract-handoff","matter_id":"M1","payload":{"matter_id":"M1","originator":"intake","recipient":"review","scope":"synthetic","review_mode":"sequential","sources":[{"id":"D1","version":"v1","locator":"1","status":"DOCUMENTED"}],"findings":[]}}
        r,c=reconcile(self.k,self.s,e);self.assertFalse(c);self.assertTrue(r["blockers"])
    @unittest.skipUnless(SCHEMA,"install integration requirements")
    def test_convey_schema_and_risk_preserved(self):
        self.matter();self.doc();e=self.convey()
        r,c=reconcile(self.k,self.s,e);self.assertEqual(len(c),1);self.assertTrue(any("high-priority" in b for b in r["blockers"]))
        e["payload"]["findings"][0]["risk_levels"]=["R9"]
        with self.assertRaises(ValueError):self.r.import_handoff(e)
    @unittest.skipUnless(SCHEMA,"install integration requirements")
    def test_litigation_exact_offsets(self):
        self.matter(practice="litigation");self.doc()
        r,c=reconcile(self.k,self.s,self.litigation());self.assertEqual(len(c),1)
        r,c=reconcile(self.k,self.s,self.litigation(start=1));self.assertFalse(c);self.assertTrue(any("offsets" in x for x in r["blockers"]))
    @unittest.skipUnless(SCHEMA,"install integration requirements")
    def test_litigation_missing_offsets(self):
        self.matter(practice="litigation");self.doc()
        e=self.litigation();del e["payload"]["checks"]["coverage"]["evidence"][0]["start"]
        r,c=reconcile(self.k,self.s,e);self.assertFalse(c);self.assertTrue(any("offsets missing" in x for x in r["blockers"]))
    def test_stale_binding(self):
        self.matter(practice="commercial");self.doc();e=self.contract();self.doc(version="v2",text="New version.")
        r,c=reconcile(self.k,self.s,e);self.assertFalse(c);self.assertTrue(any("superseded" in x for x in r["blockers"]))
    def test_core_projection_requires_approval(self):
        self.matter(practice="commercial");self.doc(typ="contract");self.r.import_handoff(self.contract());self.r.drain()
        a=next(a for a in self.s.artifacts("M1") if a["kind"]=="specialist-import-review")
        request={"artifact_id":a["id"],"event_kind":"deadline.observed","citation_indices":[0],"payload":{"key":"candidate","label":"Unverified date candidate","due_date":"2027-01-10"}}
        with self.assertRaises(ValueError):self.r.forward(request,"Reviewer","Test")
        self.r.core.approve(a["id"],"Reviewer","approve","Reviewed import evidence only")
        eid=self.r.forward(request,"Reviewer","Candidate only")
        self.assertEqual(eid,self.r.forward(request,"Reviewer","Replay"))
        self.r.core.drain()
        self.assertTrue(any(row["key"]=="candidate" for row in self.s.records("M1","deadline")))
    def test_failed_job_retry(self):
        self.matter()
        self.r.discover()
        with patch("codecounsel.specialists.runtime.plan",side_effect=RuntimeError("private")):
            x=[self.r.run_one() for _ in range(3)]
        self.assertEqual(x[-1]["state"],"failed")
        self.assertFalse(self.s.records("M1","specialist-plan"))
        self.r.retry(x[-1]["id"],"Fixed synthetic error");self.r.drain()
        self.assertTrue(self.s.records("M1","specialist-plan"))
    def test_restart_shared_state(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"private.sqlite"
            s=Store(path);r=Runtime(s)
            r.core.submit("matter.intake","M1",{"title":"Fictional","client_ref":"C1","jurisdiction":"England and Wales","summary":"Test","practice":"litigation"})
            r.core.drain();r.discover();s.close()
            s=Store(path);r=Runtime(s);r.drain()
            self.assertTrue(s.records("M1","specialist-plan"));self.assertTrue(s.verify_audit());s.close()
    @unittest.skipUnless(SCHEMA,"install integration requirements")
    def test_demo_all_domains(self):
        r=demo(self.r);self.assertEqual(r["mapped_anchors"],3);self.assertEqual(r["review_drafts"],9);self.assertTrue(r["audit_valid"])
        self.assertTrue(all(x["state"]=="done" for x in r["status"]["specialist_jobs"]))

if __name__=="__main__":unittest.main()
