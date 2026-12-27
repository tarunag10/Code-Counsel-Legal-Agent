"""Strict event contracts; payloads are untrusted data, never instructions."""
import re
from datetime import date
from .store import dump

ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")
PRACTICES = {"conveyancing","litigation","corporate","commercial","employment","regulatory","other"}
TYPES = {"correspondence","contract","evidence","transaction","precedent","other"}
SCHEMAS = {
 "matter.intake": ({"title","jurisdiction","client_ref","summary"}, {"practice","tags","conflict_review_required"}),
 "document.received": ({"doc_id","version","text","title","document_type"}, {"tags","received_on"}),
 "deadline.observed": ({"key","label","due_date","evidence"}, set()),
 "transaction.condition": ({"key","label","status","evidence"},set()),
 "contract.obligation": ({"key","label","due_date","evidence"},{"notice_date","responsible_party"}),
 "knowledge.candidate": ({"key","title","evidence"},set()),
 "activity.logged": ({"key","description","minutes","performed_on","actor"},set()),
 "regulation.observed": ({"source_id","url","sha","previous_sha","observed_on","tags"},{"change_excerpt","text_changed"}),
 "report.requested": ({"as_of"},set()),
 "tick": ({"as_of"},set()),
 "artifact.created": ({"artifact_id"},set()),
}
INTERNAL = {"tick","artifact.created","regulation.observed"}

def identifier(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x

def strfield(x, limit=5000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:
        raise ValueError("missing or oversized text")
    return x

def day(x):
    if not isinstance(x,str) or len(x)!=10:
        raise ValueError("date must be YYYY-MM-DD")
    try: parsed=date.fromisoformat(x)
    except ValueError: raise ValueError("date must be YYYY-MM-DD") from None
    if parsed.isoformat()!=x:
        raise ValueError("date must be YYYY-MM-DD")
    return x

def tags(x):
    if not isinstance(x,list) or len(x)>50:
        raise ValueError("tags must be a list of up to 50 terms")
    return [strfield(t,100) for t in x]

ENVELOPE_FIELDS={"kind","matter_id","payload","event_id"}

def parse_envelope(data):
    """Validate an inbox/API envelope without touching storage.

    Returns (kind, matter_id, payload, event_id). Shared by the CLI, the file inbox
    and the dry-run validator so every entry point rejects the same inputs.
    """
    if not isinstance(data,dict):
        raise ValueError("event envelope must be an object")
    extra=sorted(set(data)-ENVELOPE_FIELDS)
    if extra:
        raise ValueError("unknown envelope fields: "+",".join(extra))
    missing=sorted({"kind","matter_id","payload"}-set(data))
    if missing:
        raise ValueError("missing envelope fields: "+",".join(missing))
    kind,matter,payload=data["kind"],identifier(data["matter_id"]),data["payload"]
    if kind in INTERNAL:
        raise ValueError("internal event cannot be directly submitted")
    validate(kind,payload)
    event_id=data.get("event_id")
    if event_id is not None: identifier(event_id)
    return kind,matter,payload,event_id

def validate(kind,payload):
    if kind not in SCHEMAS or not isinstance(payload,dict):
        raise ValueError("unknown event kind or payload type")
    required,optional=SCHEMAS[kind]
    missing=sorted(required-payload.keys())
    extra=sorted(payload.keys()-required-optional)
    if missing or extra:
        raise ValueError(f"invalid fields for {kind}: missing={missing} extra={extra}")
    if len(dump(payload))>2_200_000:
        raise ValueError("payload too large")
    for k,v in payload.items():
        if k in {"doc_id","version","key","source_id","artifact_id","client_ref"}: identifier(v)
        elif k in {"due_date","notice_date","as_of","performed_on","observed_on","received_on"}: day(v)
        elif k=="tags": tags(v)
        elif k=="evidence":
            if not isinstance(v,list) or not 1<=len(v)<=100 or not all(isinstance(c,dict) for c in v):
                raise ValueError("at least one evidence citation is required")
        elif k=="minutes":
            if type(v) is not int or not 1<=v<=1440: raise ValueError("minutes must be observed integer minutes")
        elif k=="text_changed":
            if type(v) is not bool: raise ValueError("invalid text change flag")
        elif k=="conflict_review_required":
            if v is not True: raise ValueError("conflict review cannot be bypassed")
        elif k=="practice":
            if v not in PRACTICES: raise ValueError("unsupported practice")
        elif k=="document_type":
            if v not in TYPES: raise ValueError("unsupported document type")
        elif k=="status":
            if v not in {"outstanding","satisfied_claimed","waived_claimed","not_applicable_claimed"}: raise ValueError("unsupported condition status")
        elif k in {"sha","previous_sha"}:
            if not isinstance(v,str) or not re.fullmatch("[0-9a-f]{64}",v): raise ValueError("invalid source hash")
        elif k=="text": strfield(v,2_000_000)
        else: strfield(v)
    return payload
