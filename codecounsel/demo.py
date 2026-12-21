"""Entirely fictional, reproducible event-driven exercise for all twelve agents."""
from .agents import cite
from .watch import observe

def run_demo(e):
    s=e.store; m="DEMO-001"
    if s.matter(m): raise ValueError("use a fresh database for the fictional demo")
    e.submit("matter.intake",m,{"title":"Fictional supplier dispute","jurisdiction":"England and Wales",
        "client_ref":"FICTIONAL-CLIENT","summary":"Contract dispute and proposed settlement with fictional parties.","practice":"litigation","tags":["commercial","litigation"]})
    e.drain()
    docs=[
        ("EMAIL","correspondence","Fictional email","Please confirm urgently by 2027-01-05 whether the outstanding paperwork is available."),
        ("CONTRACT","contract","Fictional supply agreement","Renewal notice must be given by 2027-01-10. The supplier shall provide a guarantee. Termination requires consent."),
        ("CP","transaction","Fictional settlement checklist","Conditions precedent: board approval outstanding; deliver at completion a signed agreement."),
        ("EVIDENCE","evidence","Fictional evidence note","Confidential legal advice: the alleged breach is disputed."),
        ("PRECEDENT","precedent","Fictional generic template","Fictional generic acknowledgement text, not a legal precedent."),
    ]
    for key,typ,title,body in docs:
        e.submit("document.received",m,{"doc_id":key,"version":"v1","text":body,"title":title,"document_type":typ})
    e.drain()
    def evidence(id):
        d=s.doc(m,id,"v1"); return [cite(d,0,len(d["text"]))]
    e.submit("deadline.observed",m,{"key":"response","label":"Proposed response deadline","due_date":"2027-01-05","evidence":evidence("EMAIL")})
    e.submit("transaction.condition",m,{"key":"board-approval","label":"Board approval","status":"outstanding","evidence":evidence("CP")})
    e.submit("contract.obligation",m,{"key":"renewal","label":"Renewal notice","due_date":"2027-02-01","notice_date":"2027-01-10","evidence":evidence("CONTRACT")})
    e.submit("knowledge.candidate",m,{"key":"acknowledgement","title":"Fictional acknowledgement","evidence":evidence("PRECEDENT")})
    e.submit("activity.logged",m,{"key":"review-1","actor":"Fictional reviewer","performed_on":"2027-01-04","description":"Reviewed fictional contract and correspondence","minutes":20})
    source={"source_id":"fictional-source","url":"https://www.gov.uk/fictional-demo","tags":["litigation"]}
    observe(e,source,b"fictional baseline", "2027-01-03")
    observe(e,source,b"fictional changed text", "2027-01-04")
    e.drain()
    e.tick("2027-01-04"); e.drain()
    e.submit("report.requested",m,{"as_of":"2027-01-04"}); e.drain()
    return {"matter_id":m,"jobs":s.query("SELECT agent,state,count(*) AS count FROM jobs GROUP BY agent,state ORDER BY agent"),
            "drafts":len(s.artifacts(m)),"audit_valid":s.verify_audit(),
            "artifact_kinds":sorted({a["kind"] for a in s.artifacts(m)})}
