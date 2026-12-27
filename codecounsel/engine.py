"""Persistent deterministic event router, bounded worker and approval gate."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from .store import dump, digest, now
from .events import identifier, validate, INTERNAL
from .agents import AGENTS, ROUTES, Context, check_artifact

class Engine:
    def __init__(self,store,model=None):
        self.store=store
        self.model=model

    def _submit(self, kind, matter, payload, event_id=None, internal=False):
        identifier(matter)
        validate(kind,payload)
        if kind in INTERNAL and not internal:
            raise ValueError("internal event cannot be directly submitted")
        if kind!="matter.intake" and not self.store.matter(matter):
            raise ValueError("matter not found")
        event_id=event_id or ("evt-"+digest(dump([kind,matter,payload]))[:40])
        identifier(event_id)
        old=self.store.one("SELECT * FROM events WHERE id=?",(event_id,))
        if old:
            if (old["kind"],old["matter_id"],old["payload"])!=(kind,matter,dump(payload)):
                raise ValueError("event ID collision")
            return event_id
        if kind=="matter.intake":
            if self.store.matter(matter) or self.store.one("SELECT id FROM events WHERE matter_id=? AND kind='matter.intake'",(matter,)):
                raise ValueError("matter intake already exists")
        if "evidence" in payload:
            for cite in payload["evidence"]:
                if error:=self.store.validate_citation(matter,cite):
                    raise ValueError(error)
        if kind=="document.received":
            existing=self.store.doc(matter,payload["doc_id"],payload["version"])
            meta={k:v for k,v in payload.items() if k!="text"}
            if existing:
                raise ValueError("document version already exists; retry the original event")
            self.store.db.execute("INSERT INTO documents(matter_id,doc_id,version,sha,text,meta) VALUES(?,?,?,?,?,?)",
                (matter,payload["doc_id"],payload["version"],digest(payload["text"]),payload["text"],dump(meta)))
        self.store.db.execute("INSERT INTO events VALUES(?,?,?,?,?)",(event_id,matter,kind,dump(payload),now()))
        for agent in ROUTES[kind]:
            self.store.db.execute("INSERT INTO jobs(event_id,agent) VALUES(?,?)",(event_id,agent))
        self.store.audit("event.received",{"id":event_id,"matter":matter,"kind":kind,"payload_hash":digest(dump(payload))})
        return event_id

    def submit(self,kind,matter,payload,event_id=None):
        with self.store.transaction():
            return self._submit(kind,matter,payload,event_id)

    def run_one(self):
        with self.store.transaction():
            job=self.store.one("""SELECT j.*, e.matter_id,e.kind,e.payload FROM jobs j JOIN events e
              ON e.id=j.event_id WHERE j.state='queued' ORDER BY j.seq LIMIT 1""")
            if not job:
                return None
            self.store.db.execute("SAVEPOINT task")
            try:
                ctx=Context(self,job)
                AGENTS[job["agent"]](ctx,json.loads(job["payload"]))
                self.store.db.execute("RELEASE task")
                state,error="done",None
            except Exception as exc:
                self.store.db.execute("ROLLBACK TO task")
                self.store.db.execute("RELEASE task")
                # Avoid leaking potentially privileged inputs through logs.
                state="failed" if job["attempts"]>=2 else "queued"
                error=type(exc).__name__
            self.store.db.execute("UPDATE jobs SET state=?,attempts=attempts+1,error=? WHERE seq=?",
                                  (state,error,job["seq"]))
            self.store.audit("job."+state,{"job":job["seq"],"agent":job["agent"],"event":job["event_id"],"error":error})
            return {"job":job["seq"],"agent":job["agent"],"state":state,"error":error}

    def retry_failed(self,job_id,reason):
        if type(job_id) is not int or not isinstance(reason,str) or not reason.strip() or len(reason)>2000:
            raise ValueError("job ID and retry reason required")
        with self.store.transaction():
            row=self.store.one("SELECT state FROM jobs WHERE seq=?",(job_id,))
            if not row or row["state"]!="failed": raise ValueError("job is not failed")
            self.store.db.execute("UPDATE jobs SET state='queued',attempts=0,error=NULL WHERE seq=?",(job_id,))
            self.store.audit("job.requeued",{"job":job_id,"reason":reason})

    def drain(self,limit=1000):
        if type(limit) is not int or not 1<=limit<=100000: raise ValueError("worker limit out of range")
        results=[]
        for _ in range(limit):
            result=self.run_one()
            if result is None: break
            results.append(result)
        return results

    def pending(self,matter=None):
        """List approval-gate items: draft artifacts, their QA state and required attestations.

        Read-only. Lets an operator see what is waiting for human review without dumping
        every record in the matter.
        """
        where=" AND a.matter_id=?" if matter else ""
        args=(matter,) if matter else ()
        rows=self.store.query("SELECT a.id,a.matter_id,a.kind,a.agent,a.requires_evidence,a.created FROM artifacts a WHERE a.status='draft'"+where+" ORDER BY a.matter_id,a.created,a.id",args)
        items=[]
        for r in rows:
            a=self.store.artifact(r["id"])
            qa=self.store.one("SELECT data FROM records WHERE matter_id=? AND kind='qa' AND key=?",(r["matter_id"],r["id"]))
            issues=None
            if qa:
                issues=json.loads(qa["data"]).get("issues",[])
            stale=check_artifact(self.store,a)
            required=[]
            if a["kind"]=="matter-opening": required.append("conflict_reviewed")
            if a["kind"]=="precedent-review": required.append("precedent_reviewed")
            items.append({"artifact_id":r["id"],"matter_id":r["matter_id"],"kind":r["kind"],"agent":r["agent"],
                          "requires_evidence":bool(r["requires_evidence"]),"qa_issues":issues,
                          "qa_pending":qa is None,"stale":sorted(stale),"required_attestations":required,
                          "approvable":qa is not None and not issues and not stale})
        return {"pending":items,"count":len(items),
                "limitations":"Structural checks only. QA does not verify legal truth; approval never sends, files or bills."}

    def tick(self,as_of=None,timezone="Europe/London"):
        as_of=as_of or datetime.now(ZoneInfo(timezone)).date().isoformat()
        validate("tick",{"as_of":as_of})
        with self.store.transaction():
            results=[]
            for r in self.store.query("SELECT id FROM matters WHERE status IN ('provisional','open') ORDER BY id"):
                # A new external event on the same date triggers another sweep. Internal QA/ticks do not.
                watermark=self.store.one("SELECT count(*) AS n FROM events WHERE matter_id=? AND kind NOT IN ('tick','artifact.created')",(r["id"],))["n"]
                reviews=self.store.one("SELECT count(*) AS n FROM artifacts WHERE matter_id=? AND status!='draft'",(r["id"],))["n"]
                eid="tick-"+digest(dump([r["id"],as_of,watermark,reviews]))[:40]
                results.append(self._submit("tick",r["id"],{"as_of":as_of},event_id=eid,internal=True))
            return results

    def approve(self,artifact_id,reviewer,decision,note,*,conflict_reviewed=False,precedent_reviewed=False):
        if decision not in {"approve","reject"}: raise ValueError("invalid decision")
        if not all(isinstance(v,str) and 0<len(v.strip())<=2000 for v in (reviewer,note)):
            raise ValueError("reviewer and review note required")
        with self.store.transaction():
            a=self.store.artifact(artifact_id)
            if not a or a["status"]!="draft": raise ValueError("artifact is not pending")
            if decision=="approve":
                qa=self.store.one("SELECT data FROM records WHERE matter_id=? AND kind='qa' AND key=?",(a["matter_id"],artifact_id))
                if not qa or json.loads(qa["data"])["issues"] or check_artifact(self.store,a):
                    raise ValueError("quality gate missing, failed or stale")
                if a["kind"]=="matter-opening":
                    # An explicit operator attestation, not a performed conflict search.
                    if conflict_reviewed is not True:
                        raise ValueError("explicit conflict-review attestation required")
                    self.store.db.execute("UPDATE matters SET status='open' WHERE id=?",(a["matter_id"],))
                if a["kind"]=="precedent-review":
                    if precedent_reviewed is not True:
                        raise ValueError("explicit rights, confidentiality and currency attestation required")
                    self.store.record(a["matter_id"],"approved-precedent",a["data"]["key"],
                        {"title":a["data"]["title"],"evidence":a["evidence"],"reviewer":reviewer},a["event_id"])
                if a["kind"]=="condition-review":
                    key=a["data"]["key"]
                    row=next((r for r in self.store.records(a["matter_id"],"condition") if r["key"]==key),None)
                    if row is None: raise ValueError("linked condition record is missing")
                    self.store.record(a["matter_id"],"condition",key,{**row["data"],"verified":True,"reviewer":reviewer},a["event_id"])
                # Approval marks a draft reviewed; it does not send, execute, file, invoice or change legal status.
            status="approved" if decision=="approve" else "rejected"
            self.store.db.execute("UPDATE artifacts SET status=? WHERE id=?",(status,artifact_id))
            self.store.audit("artifact."+status,{"id":artifact_id,"matter":a["matter_id"],"reviewer":reviewer,"note":note,"conflict_reviewed":conflict_reviewed,"precedent_reviewed":precedent_reviewed})
            return status
