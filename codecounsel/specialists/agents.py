"""Practice-specific executable handlers using the pinned public knowledge corpus."""
import re
from ..agents import sightings
from ..store import dump,digest

DOMAINS=("conveyancing","litigation","contract")
PRACTICE_MAP={"conveyancing":"conveyancing","litigation":"litigation","corporate":"contract","commercial":"contract"}
NAMES={d:d+"-specialist" for d in DOMAINS}
CONTRACT_TYPES=["NDA","MSA","DPA","SPA","SHAREHOLDERS","LOAN","OTHER"]
ROLE_MAP={
 "conveyancing":{"document-ingestion":["matter-intake","due-diligence"],"title-investigation":["due-diligence"],"legal-research":["regulatory-intelligence"],"enquiry-drafting":["correspondence"],"lender-compliance":["transaction"],"forms-registration":["transaction","deadline"],"tax-accounting":["transaction"],"completion-control":["transaction","deadline"],"orchestrator":["matter-intake","client-reporting"],"independent-qa":["quality-assurance"]},
 "litigation":{"intake":["matter-intake"],"evidence":["disclosure","due-diligence"],"research":["regulatory-intelligence"],"route":["matter-intake"],"service":["deadline","correspondence"],"deadlines":["deadline"],"drafting":["correspondence"],"coordinator":["client-reporting"],"qa":["quality-assurance"]},
 "contract":{"intake":["matter-intake"],"risk":["due-diligence"],"drafting":["correspondence"],"execution":["transaction","contract-obligations"],"qa":["quality-assurance"]},
}
PATTERNS={
 "conveyancing":[("title-charge",r"\b(charge|mortgage|restriction|covenant|easement)\b"),("registration",r"\b(AP1|TR1|OS1|OS2|DS1|DS3|building societ(?:y|ies)|requisition|registration)\b"),("lender-condition",r"\b(lender|certificate of title|funding condition)\b"),("search",r"\b(local search|environmental search|drainage|land charges)\b"),("leasehold",r"\b(ground rent|service charge|leasehold|building safety|section 20)\b"),("completion",r"\b(completion|exchange|undertaking|redemption)\b"),("tax",r"\b(SDLT|LTT|VAT|TOGC)\b"),("occupation",r"\b(occupier|tenancy|vacant possession)\b")],
 "litigation":[("court-order",r"\b(order|directions|hearing|judgment)\b"),("service",r"\b(served|service|deemed service|claim form)\b"),("date-review",r"\b(deadline|limitation|extension|within \d+ days)\b"),("evidence",r"\b(witness statement|exhibit|disclosure|contradiction)\b"),("privilege-review",r"\b(privileged|without prejudice|legal advice)\b"),("company-charge",r"\b(restoration|strike.off|company charge|section 859F)\b"),("route-review",r"\b(Part 8|Part 7|application notice|N208)\b")],
 "contract":[("liability",r"\b(liability cap|unlimited liability|indemnity|indemnify|fraud)\b"),("renewal",r"\b(renewal|auto.renew|termination|notice period)\b"),("confidentiality",r"\b(confidential|public domain|return|deletion|backup)\b"),("data-protection",r"\b(data processor|personal data|subprocessor|breach)\b"),("assignment",r"\b(assignment|consent|change of control)\b"),("execution",r"\b(condition precedent|signature|completion|effective date)\b"),("payment",r"\b(payment|invoice|interest|fees)\b"),("governance",r"\b(reserved matter|warranty|covenant|shareholder)\b")],
}
REFERENCE_FILES={
 "conveyancing":{"title-charge":"knowledge/practice/TITLE_REGISTERED.md","registration":"knowledge/practice/REGISTRATION.md","lender-condition":"knowledge/practice/LENDERS_AND_ILA.md","search":"knowledge/practice/SEARCHES_AND_RESULTS.md","leasehold":"knowledge/practice/LEASEHOLD_AND_BUILDING_SAFETY.md","completion":"knowledge/practice/COMPLETION.md","tax":"knowledge/practice/COMMERCIAL_AND_TAX.md","occupation":"knowledge/practice/TITLE_REGISTERED.md"},
 "litigation":{"court-order":"practice/ROUTES.md","service":"practice/SERVICE.md","date-review":"practice/DEADLINES.md","evidence":"docs/EVIDENCE_ANCHORS.md","privilege-review":"core/OPERATING_STANDARD.md","company-charge":"practice/COMPANIES.md","route-review":"practice/PART8.md"},
 "contract":{"liability":"knowledge/practice/REVIEW_AND_DRAFTING.md","renewal":"knowledge/practice/EXECUTION_AND_LIFECYCLE.md","confidentiality":"knowledge/playbooks/NDA.md","data-protection":"knowledge/playbooks/DPA.md","assignment":"knowledge/practice/REVIEW_AND_DRAFTING.md","execution":"knowledge/practice/EXECUTION_AND_LIFECYCLE.md","payment":"knowledge/playbooks/MSA.md","governance":"knowledge/playbooks/SHAREHOLDERS.md"},
}

def options(k,domain):
    if domain=="conveyancing":
        return [x["id"] for x in k.json(domain,"knowledge/workflows/profiles.json")+k.json(domain,"knowledge/building-safety/profiles.json")]
    if domain=="litigation": return list(k.json(domain,"knowledge/workflows/profiles.json")["profiles"])
    if domain=="contract": return CONTRACT_TYPES[:]
    raise ValueError("unknown practice domain")

def choose(k,domain,matter):
    tags={t.casefold() for t in matter.get("tags",[]) if isinstance(t,str)}
    matches=[p for p in options(k,domain) if p.casefold() in tags]
    return matches[0] if len(matches)==1 else None

def plan(k,domain,profile=None):
    if profile is not None and profile not in options(k,domain): raise ValueError("unknown profile")
    stages=[]; source_paths=["core/OPERATING_STANDARD.md"]; detail={}
    if domain=="conveyancing":
        src="knowledge/workflows/stages.json"
        stages=[{"id":s["id"],"title":s["title"],"status":"outstanding-review",
                 "tasks":s["mandatory_tasks"],"conditional_tasks":s.get("conditional_tasks",[]),
                 "required_documents":s["documents_required"],"dependencies":s.get("dependencies",[]),
                 "review_prompts":s.get("review_prompts",[]),"escalation_triggers":s.get("escalation_triggers",[]),
                 "expected_outputs":s.get("expected_outputs",[])}
                for s in k.json(domain,src)]
        source_paths += [src,"knowledge/workflows/profiles.json","knowledge/building-safety/profiles.json","knowledge/agents/registry.json","knowledge/legislation/rules.json","knowledge/legislation/source-index.json","knowledge/forms/catalogue.json","knowledge/building-safety/rules.json","knowledge/lenders/lender-directory.json"]
        if profile:
            detail=next(x for x in k.json(domain,"knowledge/workflows/profiles.json")+k.json(domain,"knowledge/building-safety/profiles.json") if x["id"]==profile)
        roles=k.json(domain,"knowledge/agents/registry.json")["roles"]
        role_tasks=[{"role":r["id"],"checks":r["checks"],"reference_paths":r["references"],"mapped_core_agents":ROLE_MAP[domain].get(r["id"],[])} for r in roles]
    elif domain=="litigation":
        src="knowledge/workflows/profiles.json"
        data=k.json(domain,src)
        stages=[{"id":s,"status":"outstanding-review"} for s in data["stages"]]
        detail=data["profiles"].get(profile,{})
        source_paths += [src,"knowledge/agents/PROTOCOL.md","knowledge/rule-register.json","sources.json","docs/T02_TIME_AND_CALENDAR.md","docs/EVIDENCE_ANCHORS.md"]+detail.get("references",[])
        role_tasks=[{"role":r,"mapped_core_agents":a} for r,a in ROLE_MAP[domain].items()]
    else:
        src="knowledge/agents/HANDOFF_PROTOCOL.md"
        role_tasks=[{"role":r,"mapped_core_agents":a} for r,a in ROLE_MAP[domain].items()]
        for s in ["intake","review","negotiation","drafting","execution","lifecycle","qa"]:
            stages.append({"id":s,"status":"outstanding-review"})
        source_paths += [src,"knowledge/practice/SOURCE_REGISTER.md","knowledge/practice/REVIEW_AND_DRAFTING.md","knowledge/practice/EXECUTION_AND_LIFECYCLE.md","knowledge/transactions/DEAL_WORKFLOWS.md"]
        if profile and profile!="OTHER":
            p="knowledge/playbooks/"+profile+".md"
            text=k.read(domain,p)
            detail={"playbook":p,"sections":[x.lstrip("#").strip() for x in text.splitlines() if x.startswith("## ")],
                    "review_candidates":[x[2:].strip() for x in text.splitlines() if x.startswith("- ")][:80]}
            source_paths.append(p)
    # A source reference is provenance, not a verified legal authority.
    return {"domain":domain,"profile":profile,"profile_options":options(k,domain),
            "route_selection_required":profile is None,"profile_detail":detail,"stages":stages,
            "role_tasks":role_tasks,"references":[k.ref(domain,p) for p in dict.fromkeys(source_paths)],
            "status":"review_required","human_approval_required":True,
            "limitations":["Roles are mapped responsibilities, not independently executed specialist subagents.",
              "Historical knowledge must be checked against current law, applicability, documents and instructions.","No stage is cleared by this plan."]}

def screen(k,domain,doc,profile):
    results=[]; citations=[]
    for label,e in sightings(doc,PATTERNS[domain],max_items=80):
        idx=len(citations); citations.append(e)
        path=REFERENCE_FILES[domain][label]
        results.append({"category":label,"citation_index":idx,"status":"candidate-review",
                        "research_reference":k.ref(domain,path)})
    return {"domain":domain,"profile":profile,"document_id":doc["doc_id"],"version":doc["version"],
            "candidates":results,"candidate_count":len(results),"review_required":True,
            "coverage":"Bounded keyword screening; no match does not establish absence. No rule applied automatically."},citations
