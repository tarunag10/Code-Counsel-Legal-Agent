"""Additive queue, discovery and specialist worker. Core source files are untouched."""
import json
import os
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from ..store import dump,digest,now
from ..agents import Context,check_artifact
from ..engine import Engine
from ..worker import cycle as core_cycle
from .knowledge import Knowledge
from .agents import DOMAINS,NAMES,PRACTICE_MAP,choose,options,plan,screen
from .adapters import validate_envelope,reconcile

SCHEMA="""
CREATE TABLE IF NOT EXISTS specialist_jobs (
 id TEXT PRIMARY KEY, matter_id TEXT NOT NULL REFERENCES matters(id), domain TEXT NOT NULL,
 task TEXT NOT NULL, source_event TEXT, payload TEXT NOT NULL, created TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'queued', attempts INTEGER NOT NULL DEFAULT 0, error TEXT);
CREATE INDEX IF NOT EXISTS specialist_jobs_state ON specialist_jobs(state,created,id);
CREATE TABLE IF NOT EXISTS specialist_profiles (
 matter_id TEXT NOT NULL REFERENCES matters(id), domain TEXT NOT NULL, profile TEXT NOT NULL, revision INTEGER NOT NULL,
 PRIMARY KEY(matter_id,domain));
"""

class Runtime:
    def __init__(self,store,knowledge=None,model=None):
        self.store=store; self.k=knowledge or Knowledge(); self.core=Engine(store,model)
        store.db.executescript(SCHEMA)

    def enqueue(self,matter,domain,task,payload,source_event=None):
        if not self.store.matter(matter) or domain not in DOMAINS or task not in {"plan","screen","import"}:
            raise ValueError("invalid specialist job")
        key="spj-"+digest(dump([matter,domain,task,payload,source_event]))[:40]
        cur=self.store.db.execute("""INSERT OR IGNORE INTO specialist_jobs(id,matter_id,domain,task,source_event,payload,created)
            VALUES(?,?,?,?,?,?,?)""",(key,matter,domain,task,source_event,dump(payload),now()))
        if cur.rowcount: self.store.audit("specialist.queued",{"job":key,"matter":matter,"domain":domain,"task":task,"payload_hash":digest(dump(payload))})
        return key

    def selection(self,matter,domain):
        explicit=self.store.one("SELECT profile,revision FROM specialist_profiles WHERE matter_id=? AND domain=?",(matter,domain))
        return explicit if explicit else {"profile":choose(self.k,domain,self.store.matter(matter)["data"]),"revision":0}

    def profile(self,matter,domain): return self.selection(matter,domain)["profile"]

    def configure(self,matter,domain,profile):
        if domain not in DOMAINS or profile not in options(self.k,domain): raise ValueError("unsupported specialist profile")
        if not self.store.matter(matter): raise ValueError("matter not found")
        with self.store.transaction():
            current=self.store.one("SELECT profile FROM specialist_profiles WHERE matter_id=? AND domain=?",(matter,domain))
            if not current or current["profile"]!=profile:
                self.store.db.execute("""INSERT INTO specialist_profiles VALUES(?,?,?,1) ON CONFLICT(matter_id,domain) DO UPDATE SET profile=excluded.profile,revision=specialist_profiles.revision+1 WHERE specialist_profiles.profile!=excluded.profile""",(matter,domain,profile))
                self.store.audit("specialist.profile-selected",{"matter":matter,"domain":domain,"profile":profile})
            return self.enqueue(matter,domain,"plan",self.selection(matter,domain))

    def discover(self):
        """Revisit the durable core event log. Unique job IDs make repeated scans safe."""
        seen=[]
        with self.store.transaction():
            matters=self.store.query("SELECT id FROM matters WHERE status IN ('open','provisional') ORDER BY id")
            for m in matters:
                mid=m["id"]; data=self.store.matter(mid)["data"]
                domains={r["domain"] for r in self.store.query("SELECT domain FROM specialist_profiles WHERE matter_id=?",(mid,))}
                if d:=PRACTICE_MAP.get(data["practice"]): domains.add(d)
                for domain in sorted(domains):
                    selection=self.selection(mid,domain)
                    seen.append(self.enqueue(mid,domain,"plan",selection))
                    for ev in self.store.query("SELECT id,payload FROM events WHERE matter_id=? AND kind='document.received' ORDER BY created,id",(mid,)):
                        p=json.loads(ev["payload"])
                        # No repeated full text in specialist queue records.
                        seen.append(self.enqueue(mid,domain,"screen",{**selection,"doc_id":p["doc_id"],"version":p["version"]},ev["id"]))
        return len(set(seen))

    def import_handoff(self,envelope):
        domain=validate_envelope(self.k,envelope)
        with self.store.transaction():
            # Original payload and bindings are durably stored in private SQLite, never Git.
            return self.enqueue(envelope["matter_id"],domain,"import",envelope)

    def run_one(self):
        with self.store.transaction():
            job=self.store.one("SELECT * FROM specialist_jobs WHERE state='queued' ORDER BY created,id LIMIT 1")
            if not job: return None
            self.store.db.execute("SAVEPOINT specialist_task")
            try:
                mid=job["matter_id"]; domain=job["domain"]; task=job["task"]; p=json.loads(job["payload"])
                ctx=Context(self.core,{"matter_id":mid,"event_id":job["id"],"kind":"specialist."+task,"agent":NAMES[domain]})
                if task in {"plan","screen"} and self.selection(mid,domain)!={k:p[k] for k in ("profile","revision")}:
                    ctx.record("specialist-superseded-job",job["id"],{"domain":domain,"task":task,"status":"profile-selection-superseded"})
                elif task=="plan":
                    result=plan(self.k,domain,p["profile"])
                    result["jurisdiction"]=self.store.matter(mid)["data"]["jurisdiction"]
                    result["profile_revision"]=p["revision"]
                    if domain in {"conveyancing","litigation"} and result["jurisdiction"].casefold() not in {"england and wales","england","wales","england & wales","england-and-wales"}:
                        result["limitations"].append("Jurisdiction does not match England and Wales reference corpus; do not apply this workflow without review.")
                    result["source_event"]=job["source_event"]
                    ctx.record("specialist-plan",domain,result)
                    ctx.emit("specialist-plan",domain,result)
                elif task=="screen":
                    doc=self.store.doc(mid,p["doc_id"],p["version"])
                    if not doc: raise ValueError("document missing")
                    if self.store.latest_doc(mid,p["doc_id"])["version"]!=p["version"]:
                        result={"domain":domain,"doc_id":p["doc_id"],"version":p["version"],"status":"superseded-not-screened"}
                        ctx.record("specialist-screen",job["id"],result)
                    else:
                        result,ev=screen(self.k,domain,doc,p["profile"])
                        result["source_event"]=job["source_event"]
                        ctx.record("specialist-screen",job["id"],result)
                        ctx.emit("specialist-document-review",job["id"],result,ev,bool(ev))
                else:
                    result,ev=reconcile(self.k,self.store,p)
                    result["job_id"]=job["id"]
                    # Raw handoff survives unchanged in queue; mapped results remain matter-scoped.
                    ctx.record("specialist-handoff",job["id"],result)
                    ctx.emit("specialist-import-review",job["id"],{k:v for k,v in result.items() if k not in {"original_payload","original_bindings"}},ev,True)
                self.store.db.execute("RELEASE specialist_task")
                state,error="done",None
            except Exception as exc:
                self.store.db.execute("ROLLBACK TO specialist_task");self.store.db.execute("RELEASE specialist_task")
                state="failed" if job["attempts"]>=2 else "queued";error=type(exc).__name__
            self.store.db.execute("UPDATE specialist_jobs SET state=?,attempts=attempts+1,error=? WHERE id=?",(state,error,job["id"]))
            self.store.audit("specialist.job."+state,{"job":job["id"],"domain":job["domain"],"task":job["task"],"error":error})
            return {"id":job["id"],"domain":job["domain"],"task":job["task"],"state":state,"error":error}

    def drain(self,limit=1000):
        if type(limit) is not int or not 1<=limit<=10000: raise ValueError("invalid specialist job limit")
        initial=self.core.drain()
        self.discover()
        out=[]
        for _ in range(limit):
            x=self.run_one()
            if x is None: break
            out.append(x)
        qa=self.core.drain()
        return {"core_initial_jobs":initial,"specialist_jobs":out,"core_followup_jobs":qa}

    def retry(self,job_id,reason):
        if not isinstance(reason,str) or not reason.strip() or len(reason)>2000: raise ValueError("retry reason required")
        with self.store.transaction():
            cur=self.store.db.execute("UPDATE specialist_jobs SET state='queued',attempts=0,error=NULL WHERE id=? AND state='failed'",(job_id,))
            if cur.rowcount!=1: raise ValueError("job not failed")
            self.store.audit("specialist.requeued",{"job":job_id,"reason":reason})

    def forward(self,request,reviewer,note):
        """Explicit human-authorised projection of local citations into existing core event contracts."""
        if not isinstance(request,dict) or set(request)!={"artifact_id","event_kind","citation_indices","payload"}:
            raise ValueError("invalid projection request")
        if request["event_kind"] not in {"deadline.observed","transaction.condition","contract.obligation"}:
            raise ValueError("unsupported projection kind")
        if not all(isinstance(v,str) and v.strip() and len(v)<=2000 for v in (reviewer,note)):
            raise ValueError("reviewer and note required")
        if not isinstance(request["payload"],dict) or "evidence" in request["payload"]: raise ValueError("evidence must come from selected artifact")
        with self.store.transaction():
            a=self.store.artifact(request["artifact_id"])
            if not a or a["status"]!="approved" or a["kind"] not in {"specialist-import-review","specialist-document-review"}:
                raise ValueError("reviewed specialist evidence artifact required")
            if check_artifact(self.store,a): raise ValueError("specialist evidence is stale")
            ids=request["citation_indices"]
            if not isinstance(ids,list) or not ids or any(type(i) is not int or not 0<=i<len(a["evidence"]) for i in ids) or len(set(ids))!=len(ids):
                raise ValueError("valid distinct citation indices required")
            evidence=[a["evidence"][i] for i in ids]
            for e in evidence:
                if error:=self.store.validate_citation(a["matter_id"],e): raise ValueError(error)
            payload={**request["payload"],"evidence":evidence}
            eid="sp-forward-"+digest(dump([a["id"],request["event_kind"],payload]))[:40]
            self.core._submit(request["event_kind"],a["matter_id"],payload,eid)
            self.store.audit("specialist.forwarded",{"artifact":a["id"],"event":eid,"reviewer":reviewer,"note":note})
            return eid

    def status(self):
        return {"specialist_jobs":self.store.query("SELECT domain,task,state,count(*) AS count FROM specialist_jobs GROUP BY domain,task,state"),
                "profiles":self.store.query("SELECT matter_id,domain,profile FROM specialist_profiles"),
                "draft_counts":self.store.query("SELECT agent,kind,status,count(*) AS count FROM artifacts WHERE agent LIKE '%-specialist' GROUP BY agent,kind,status")}

def handoff_inbox(rt,folder):
    inbox=Path(folder); inbox.mkdir(mode=0o700,parents=True,exist_ok=True)
    for sub in ("processed","rejected"): (inbox/sub).mkdir(mode=0o700,exist_ok=True)
    outcomes=[]
    for f in sorted(inbox.glob("*.json")):
        if f.is_symlink() or not f.is_file(): continue
        try:
            if f.stat().st_size>2_200_000: raise ValueError("handoff too large")
            eid=rt.import_handoff(json.loads(f.read_text()));state="processed"
        except (ValueError,KeyError,TypeError,UnicodeError): eid=None;state="rejected"
        target=inbox/state/f.name
        if target.exists(): target=target.with_name(str(time.time_ns())+"-"+target.name)
        os.replace(f,target);outcomes.append({"state":state,"job":eid})
    return outcomes

def cycle(rt,*,inbox=None,handoffs=None,as_of=None,timezone="Europe/London",source_manifest=None):
    core=core_cycle(rt.core,inbox=inbox,as_of=as_of,timezone=timezone,source_manifest=source_manifest)
    imports=handoff_inbox(rt,handoffs) if handoffs else []
    return {"core":core,"imports":imports,**rt.drain()}

def serve(rt,*,inbox=None,handoffs=None,interval=30,timezone="Europe/London",source_manifest=None):
    if type(interval) is not int or not 1<=interval<=3600: raise ValueError("interval out of range")
    watched=None
    while True:
        today=datetime.now(ZoneInfo(timezone)).date().isoformat()
        try:
            r=cycle(rt,inbox=inbox,handoffs=handoffs,timezone=timezone,source_manifest=source_manifest if today!=watched else None)
        except Exception as exc:
            print(json.dumps({"date":today,"error":type(exc).__name__}),flush=True)
        else:
            watched=today
            # No private data in routine logs.
            print(json.dumps({"date":today,"specialist_jobs":len(r["specialist_jobs"]),
                 "failed_specialist_jobs":sum(x["state"]=="failed" for x in r["specialist_jobs"]),
                 "accepted_imports":sum(x["state"]=="processed" for x in r["imports"]),"rejected_imports":sum(x["state"]=="rejected" for x in r["imports"])}),flush=True)
        time.sleep(interval)
