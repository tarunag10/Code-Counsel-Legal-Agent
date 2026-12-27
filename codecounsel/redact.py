"""Masked, read-only sensitive-data audit for stored matter text.

Findings are advisory. They never modify, redact, transmit or delete records; an
operator decides what to do. Matching is conservative (Luhn-checked card numbers,
well-known identifier shapes) and findings expose masked previews only, so a report
can be shared without disclosing the underlying value.
"""
import re
from dataclasses import dataclass

MAX_SCAN_CHARS=2_000_000

@dataclass(frozen=True)
class Rule:
    label:str
    pattern:re.Pattern
    advice:str

def _luhn(value):
    digits=[int(c) for c in value if c.isdigit()]
    if not 13<=len(digits)<=19: return False
    total=0
    for i,d in enumerate(reversed(digits)):
        if i%2==1:
            d*=2
            if d>9: d-=9
        total+=d
    return total%10==0

RULES=(
    Rule("email",re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
         "Check whether the address is client or third-party personal data before sharing."),
    Rule("uk-postcode",re.compile(r"\b(?:GIR ?0AA|[A-PR-UWYZ][A-HK-Y]?[0-9][0-9A-HJKPSTUW]? ?[0-9][ABD-HJLNP-UW-Z]{2})\b"),
         "Address data may identify a person; confirm need to disclose."),
    Rule("uk-phone",re.compile(r"(?<!\w)(?:\+44 ?\(?0?\)? ?|0)(?:1\d{2,3}|2\d|3\d|7\d{3}|8\d{3}|9\d{2}) ?\d{3,4} ?\d{3,4}(?!\w)"),
         "Contact numbers are personal data; confirm authority to disclose."),
    Rule("iban",re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){2,7}\b"),
         "Bank identifiers require explicit authority before disclosure or payment."),
    Rule("labelled-bank-account",re.compile(r"\b(?:account(?:\s+number)?|sort\s+code)\s*[:#]?\s*\d[\d -]{5,20}\d",re.I),
         "Financial identifiers require explicit authority before disclosure or payment."),
    Rule("national-insurance",re.compile(r"\b[A-CEGHJ-PR-TW-Z]{1}[A-CEGHJ-NPR-TW-Z]{1}\d{6}[A-D]\b"),
         "Government identifiers are high-risk personal data."),
    Rule("matter-reference",re.compile(r"\b(?:our\s+ref(?:erence)?|client\s+(?:ref(?:erence)?|id)|matter\s+(?:ref(?:erence)?|no\.?))\s*[:#]?\s*[A-Za-z0-9][A-Za-z0-9/_-]{2,40}",re.I),
         "References can link a document to a client or matter; check confidentiality and scope."),
    Rule("card-number",re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
         "Payment card numbers must not be stored or disclosed without specific authority."),
)

def mask(value):
    """Return a non-reversible preview: at most two leading and two trailing characters."""
    text=str(value)
    if len(text)<=8:
        return "*"*max(len(text),4)
    return f"{text[:2]}{'*'*(len(text)-4)}{text[-2:]}"

def _is_card(rule,value):
    if rule.label!="card-number": return True
    compact=re.sub(r"[ -]","",value)
    # Reject long digit runs that are clearly dates/references unless Luhn-valid.
    return _luhn(compact)

def scan_text(text,limit=100,max_chars=MAX_SCAN_CHARS):
    """Find candidate sensitive values in one string. Returns (findings,truncated)."""
    if not isinstance(text,str) or not text: return [],False
    if not isinstance(limit,int) or not 1<=limit<=1000: raise ValueError("scan limit out of range")
    truncated=len(text)>max_chars
    body=text[:max_chars]
    findings=[]; seen=set()
    for rule in RULES:
        for m in rule.pattern.finditer(body):
            value=m.group(0)
            if not _is_card(rule,value): continue
            key=(rule.label,value)
            if key in seen: continue
            seen.add(key)
            findings.append({"category":rule.label,"masked":mask(value),"length":len(value),"offset":m.start(),
                             "advice":rule.advice})
            if len(findings)>=limit: return findings,truncated
    return findings,truncated

def scan_store(store,matter=None,limit=100):
    """Read-only audit of stored documents, records and draft artifacts.

    Returns counts and masked findings only; never returns source text.
    """
    if not isinstance(limit,int) or not 1<=limit<=1000: raise ValueError("scan limit out of range")
    if matter is not None and not store.matter(matter):
        raise ValueError("matter not found")
    where=" WHERE matter_id=?" if matter else ""
    args=(matter,) if matter else ()
    docs=store.query("SELECT matter_id,doc_id,version,text,meta FROM documents"+where+" ORDER BY matter_id,doc_id,version",args)
    records=store.query("SELECT matter_id,kind,key,data,event_id FROM records"+where+" ORDER BY matter_id,kind,key",args)
    artifacts=store.query("SELECT id,matter_id,kind,data FROM artifacts"+where+" ORDER BY matter_id,id",args)
    matters=store.query("SELECT id,data FROM matters"+(" WHERE id=?" if matter else "")+" ORDER BY id",args)
    rows=[]
    truncated=False
    def inspect(mid,source,kind,key,text):
        nonlocal truncated
        findings,cut=scan_text(text,limit=max(1,limit-len(rows)))
        truncated=truncated or cut
        for f in findings:
            rows.append({"matter_id":mid,"source":source,"kind":kind,"key":key,**f})
            if len(rows)>=limit: break
    for m in matters:
        if len(rows)>=limit: break
        inspect(m["id"],"matter",None,m["id"],m["data"])
    for d in docs:
        if len(rows)>=limit: break
        inspect(d["matter_id"],"document",None,d["doc_id"]+":"+d["version"],d["text"])
    for r in records:
        if len(rows)>=limit: break
        inspect(r["matter_id"],"record",r["kind"],r["key"],r["data"]+r["event_id"])
    for a in artifacts:
        if len(rows)>=limit: break
        inspect(a["matter_id"],"artifact",a["kind"],a["id"],a["data"])
    counts={}
    for row in rows: counts[row["category"]]=counts.get(row["category"],0)+1
    return {"findings":rows,"counts":counts,"truncated":truncated,"limit":limit,
            "scanned":{"matters":len(matters),"documents":len(docs),"records":len(records),"artifacts":len(artifacts)},
            "limitations":"Advisory pattern scan only; masked previews; no record is modified. Absence of a match is not a clean clearance, and legal privilege is not determined."}
