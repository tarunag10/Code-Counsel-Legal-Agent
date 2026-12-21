"""Translate supported upstream handoffs into private evidence-linked review records.

Original records are retained unchanged. No claim of upstream approval is promoted.
"""
import re
import types
from ..agents import cite
from ..store import dump,digest

FORMATS={"conveyancing-handoff":"conveyancing","litigation-evidence-handoff":"litigation",
         "contract-trace":"contract","contract-handoff":"contract"}

def _schema(k,domain,path,data):
    try:
        from jsonschema import Draft202012Validator,FormatChecker
    except ImportError as exc:
        raise ValueError("Install integrations/requirements.txt before importing schema-backed handoffs") from exc
    spec=k.json(domain,path)
    Draft202012Validator(spec,format_checker=FormatChecker()).validate(data)

def _module(k,path):
    # ONLY the reviewed two pinned contract validator modules. No path supplied by an inbound event.
    if path not in {"contract_intelligence/assurance.py","contract_intelligence/traceability.py"}: raise ValueError("unsupported validator")
    source=k.read("contract",path)
    mod=types.ModuleType("pinned_contract_validator")
    exec(compile(source,path,"exec"),mod.__dict__)
    return mod

def _unique(items,key):
    values=[x[key] for x in items]
    if len(values)!=len(set(values)): raise ValueError("duplicate upstream "+key)

def validate_envelope(k,envelope):
    if not isinstance(envelope,dict) or set(envelope)-{"format","matter_id","payload","bindings","extractions"} or not {"format","matter_id","payload"}<=set(envelope):
        raise ValueError("invalid specialist import envelope")
    fmt=envelope["format"]; p=envelope["payload"]; matter=envelope["matter_id"]
    if fmt not in FORMATS or not isinstance(p,dict) or p.get("matter_id")!=matter:
        raise ValueError("unsupported handoff or matter identity mismatch")
    if len(dump(envelope).encode())>2_200_000: raise ValueError("import too large")
    if "extractions" in envelope and fmt!="contract-trace": raise ValueError("extractions permitted only for contract trace")
    bindings=envelope.get("bindings",{})
    if not isinstance(bindings,dict) or len(bindings)>1000: raise ValueError("invalid document bindings")
    for key,b in bindings.items():
        if not isinstance(key,str) or not isinstance(b,dict) or set(b)!={"doc_id","version","sha"} or not all(isinstance(v,str) and v for v in b.values()) or not re.fullmatch("[0-9a-f]{64}",b["sha"]):
            raise ValueError("invalid document binding")
    try:
        if fmt=="conveyancing-handoff":
            _schema(k,"conveyancing","schemas/agent-handoff.schema.json",p)
            for a,key in [("findings","key"),("checks","id"),("actions","key")]: _unique(p[a],key)
        elif fmt=="litigation-evidence-handoff":
            _schema(k,"litigation","schemas/evidence-handoff.json",p)
        elif fmt=="contract-trace":
            if not isinstance(p.get("documents"),list) or any(not isinstance(d,dict) or type(d.get("page_count")) is not int or not 1<=d["page_count"]<=5000 for d in p["documents"]):
                raise ValueError("document page counts must be 1..5000")
            mod=_module(k,"contract_intelligence/traceability.py")
            mod.check_trace(p)
            if "extractions" in envelope: mod.check_extracted_evidence(p,envelope["extractions"])
        else:
            _module(k,"contract_intelligence/assurance.py").check_handoff(p)
    except Exception as ex:
        if type(ex).__name__=="ValidationError": raise ValueError("upstream JSON Schema validation failed") from None
        if isinstance(ex,(KeyError,TypeError,AttributeError)): raise ValueError("invalid upstream record") from None
        raise
    return FORMATS[fmt]

def _location(text,locator):
    if locator=="document": return 0,text
    m=re.fullmatch(r"(page|paragraph) ([1-9][0-9]*)",locator)
    if not m: return None
    n=int(m.group(2)); sep=r"\f" if m.group(1)=="page" else r"\n[ \t]*\n"
    starts=[0]; ends=[]
    for hit in re.finditer(sep,text):
        ends.append(hit.start()); starts.append(hit.end())
    ends.append(len(text))
    if n>len(starts): return None
    return starts[n-1],text[starts[n-1]:ends[n-1]]

def _anchor(store,matter,bindings,source_id,quote,locator="document",version=None,source_sha=None,start=None,end=None,require_offsets=False):
    b=bindings.get(source_id)
    if not b: return None,"explicit local document binding missing"
    doc=store.doc(matter,b["doc_id"],b["version"])
    if not doc or doc["sha"]!=b["sha"] or digest(doc["text"])!=b["sha"]: return None,"binding document/hash mismatch"
    if store.latest_doc(matter,b["doc_id"])["version"]!=b["version"]: return None,"binding source superseded"
    if version and version!=b["version"]: return None,"upstream version differs from local binding"
    if source_sha and source_sha!=doc["sha"]: return None,"upstream original-byte hash differs from local text hash; original source identity not established"
    if not isinstance(quote,str) or not quote.strip(): return None,"no exact upstream quote"
    loc=_location(doc["text"],locator)
    if loc is None: return None,"unsupported or absent source locator"
    offset,fragment=loc
    if require_offsets and (type(start) is not int or type(end) is not int): return None,"explicit upstream locator offsets missing"
    if start is not None or end is not None:
        if type(start) is not int or type(end) is not int or not 0<=start<end<=len(fragment) or fragment[start:end]!=quote:
            return None,"upstream locator offsets or quote mismatch"
        pos=start
    else:
        pos=fragment.find(quote)
        if pos<0: return None,"quote not found in bound source location"
        if fragment.find(quote,pos+1)>=0: return None,"ambiguous repeated quote"
    result=cite(doc,offset+pos,offset+pos+len(quote))
    if err:=store.validate_citation(matter,result): return None,err
    return result,"local exact text matched; upstream authenticity/legal relevance unverified"

def reconcile(k,store,envelope):
    domain=validate_envelope(k,envelope)
    fmt,p,matter=envelope["format"],envelope["payload"],envelope["matter_id"]
    bindings=envelope.get("bindings",{})
    if not store.matter(matter): raise ValueError("local matter not found")
    citations=[]; anchors=[]; blockers=[]; result={}
    def add(label,source_id,quote,**kw):
        c,status=_anchor(store,matter,bindings,source_id,quote,**kw)
        ix=None
        if c:
            if c not in citations: citations.append(c)
            ix=citations.index(c)
        else: blockers.append(label+": "+status)
        anchors.append({"upstream_item":label,"upstream_document_id":source_id,"status":status,"citation_index":ix})
    if fmt=="conveyancing-handoff":
        role=p["agent_id"]; registry=k.json(domain,"knowledge/agents/registry.json")["roles"]
        role_data=next(r for r in registry if r["id"]==role)
        missing=set(role_data["checks"])-{c["id"] for c in p["checks"]}
        blockers += ["upstream check not provided: "+x for x in sorted(missing)]
        if p["state"]!="draft": blockers.append("upstream handoff state: "+p["state"])
        for f in p["findings"]:
            if f["status"]!="evidenced": blockers.append("finding "+f["key"]+": "+f["status"])
            if any(r in {"R3","R4"} for r in f["risk_levels"]): blockers.append("high-priority review: "+f["key"])
            if not f["evidence"]: blockers.append("finding has no document locator: "+f["key"])
            for e in f["evidence"]:
                add(f["key"],e["document_id"],e["locator"][6:] if e["locator"].startswith("quote:") else "")
            if f["authorities"]: blockers.append("point-of-use authority review required: "+f["key"])
        for check in p["checks"]:
            if check["status"]!="pass": blockers.append("check not passed: "+check["id"])
            for e in check["evidence"]:
                add(check["id"],e["document_id"],e["locator"][6:] if e["locator"].startswith("quote:") else "")
            if check["authorities"]: blockers.append("point-of-use authority review required: "+check["id"])
        result={"role":role,"state":p["state"],"findings":p["findings"],"checks":p["checks"],
                "actions":[{**a,"local_status":"candidate-not-calendar-verified"} for a in p["actions"]]}
        ref=k.ref(domain,"schemas/agent-handoff.schema.json")
        blockers.append("upstream locators do not include source versions or hashes; explicit bindings are operator assertions")
    elif fmt=="litigation-evidence-handoff":
        known={r["id"] for r in k.json(domain,"sources.json")}
        known|={r["rule_id"] for r in k.json(domain,"knowledge/rule-register.json")["rules"]}
        for key,check in p["checks"].items():
            if check["status"]!="pass": blockers.append("check not passed: "+key)
            for aid in check["authority_ids"]:
                blockers.append(("authority requires point-of-use review: " if aid in known else "unresolved authority ID: ")+aid)
            for e in check["evidence"]:
                if not e.get("document_version"):
                    blockers.append(key+": upstream document version missing"); continue
                add(key,e["document_id"],e["quote"],locator=e["locator"],version=e["document_version"],
                    start=e.get("start"),end=e.get("end"),require_offsets=True)
        result={"role":p["role"],"checks":p["checks"],"finding_keys":p["finding_keys"]}
        ref=k.ref(domain,"schemas/evidence-handoff.json")
    elif fmt=="contract-trace":
        mod=_module(k,"contract_intelligence/traceability.py")
        trace=mod.check_trace(p); blockers+=trace["blockers"]
        docs={d["id"]:d for d in p["documents"]}
        for issue in p["issues"]:
            d=docs[issue["document_id"]]
            add(issue["id"],d["id"],issue.get("quote"),locator="page "+str(issue["page"]),
                version=d["version"],source_sha=d["sha256"])
        result={"trace_check":trace,"documents":p["documents"],"issues":p["issues"],"changes":p["changes"],"decisions":p["decisions"]}
        if "extractions" in envelope:
            result["extraction_check"]=mod.check_extracted_evidence(p,envelope["extractions"])
        ref=k.ref(domain,"contract_intelligence/traceability.py")
    else:
        result={"handoff_check":_module(k,"contract_intelligence/assurance.py").check_handoff(p),"sources":p["sources"],"findings":p["findings"],"reported_review_mode":p["review_mode"]}
        blockers.append("contract handoff has locators only, not exact quoted source anchors")
        ref=k.ref(domain,"contract_intelligence/assurance.py")
    return {"domain":domain,"format":fmt,"source_contract":ref,"upstream_payload_hash":digest(dump(p)),
            "original_payload":p,"original_bindings":bindings,"upstream_result":result,"anchor_results":anchors,
            "blockers":sorted(set(blockers)),"review_required":True,"independent_review_verified":False,
            "legal_approval_verified":False,"limitation":"Matches check local text and supplied metadata, not original-file authenticity or legal sufficiency."},citations
