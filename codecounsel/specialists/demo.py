"""Synthetic exercise of all three practice agents and three upstream handoff formats."""
from ..store import dump,digest
from .agents import NAMES

def demo(rt):
    s=rt.store;core=rt.core
    data=[
      ("SPECIAL-CONVEY","conveyancing","registered-freehold-purchase","Register contains a charge and restriction. Completion undertaking outstanding."),
      ("SPECIAL-LIT","litigation","part8","Claim form service and court order disputed. Witness statement requires review."),
      ("SPECIAL-CONTRACT","commercial","NDA","Confidential information is defined broadly. Renewal notice and liability cap need review.")
    ]
    for mid,practice,profile,text in data:
        core.submit("matter.intake",mid,{"title":"Fictional specialist exercise","client_ref":"FICTIONAL","jurisdiction":"England and Wales","summary":"Synthetic private test only","practice":practice,"tags":[profile]})
        core.drain()
        core.submit("document.received",mid,{"doc_id":"D1","version":"v1","title":"Fictional source","document_type":"contract" if practice=="commercial" else "evidence","text":text})
    rt.drain()
    def binding(mid): return {"D1":{"doc_id":"D1","version":"v1","sha":s.doc(mid,"D1","v1")["sha"]}}
    convey={"agent_id":"title-investigation","matter_id":"SPECIAL-CONVEY","state":"partial",
        "findings":[{"key":"title.charge","kind":"issue","status":"evidenced","value":"Charge candidate","risk_levels":["R3"],"evidence":[{"document_id":"D1","locator":"quote:charge and restriction"}],"authorities":[]}],
        "checks":[],"actions":[{"key":"title.review","action":"Review title and source charge","owner":None,"deadline":None}]}
    text=s.doc("SPECIAL-LIT","D1","v1")["text"];quote="Claim form service";a=text.index(quote)
    litigation={"role":"evidence","matter_id":"SPECIAL-LIT","finding_keys":["service.review"],
        "checks":{"coverage":{"status":"unverified","basis":"Synthetic review","authority_ids":["CPR6"],
          "evidence":[{"document_id":"D1","document_version":"v1","locator":"document","quote":quote,"start":a,"end":a+len(quote)}]}}}
    doc=s.doc("SPECIAL-CONTRACT","D1","v1")
    contract={"matter_id":"SPECIAL-CONTRACT","documents":[{"id":"D1","version":"v1","sha256":doc["sha"],"page_count":1,"coverage":"partial"}],
        "issues":[{"id":"I1","document_id":"D1","page":1,"quote":"Renewal notice","status":"open"}],"changes":[],"decisions":[]}
    for fmt,mid,p in [("conveyancing-handoff","SPECIAL-CONVEY",convey),("litigation-evidence-handoff","SPECIAL-LIT",litigation),("contract-trace","SPECIAL-CONTRACT",contract)]:
        rt.import_handoff({"format":fmt,"matter_id":mid,"payload":p,"bindings":binding(mid)})
    rt.drain()
    return {"specialist_agents":list(NAMES.values()),"status":rt.status(),"audit_valid":s.verify_audit(),
            "mapped_anchors":sum(len(a["evidence"]) for m,_,_,_ in data for a in s.artifacts(m) if a["kind"]=="specialist-import-review"),
            "review_drafts":sum(len([a for a in s.artifacts(m) if a["agent"].endswith("-specialist")]) for m,_,_,_ in data)}
