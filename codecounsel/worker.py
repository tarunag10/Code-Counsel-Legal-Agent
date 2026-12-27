"""File inbox plus daily scheduler and durable job worker."""
import json
import os
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from .watch import poll
from .events import parse_envelope

def ingest_inbox(engine,folder):
    inbox=Path(folder)
    inbox.mkdir(mode=0o700,parents=True,exist_ok=True)
    destinations={name:inbox/name for name in ("processed","rejected")}
    for directory in destinations.values(): directory.mkdir(mode=0o700,exist_ok=True)
    outcomes=[]
    for file in sorted(inbox.glob("*.json")):
        if file.is_symlink() or not file.is_file(): continue
        state="rejected"
        outcome={"file":file.name,"state":"rejected","error":"UnreadableFile"}
        try:
            if file.stat().st_size>2_200_000: raise ValueError("event file too large")
            data=json.loads(file.read_text())
            kind,matter,payload,event_id=parse_envelope(data)
            event=engine.submit(kind,matter,payload,event_id)
            # Acceptance is durable before processing; a later job failure must not mark the file rejected.
            state="processed"
            outcome={"file":file.name,"event":event,"state":"accepted"}
        except (ValueError,KeyError,TypeError,UnicodeError,OSError) as exc:
            outcome={"file":file.name,"state":"rejected","error":type(exc).__name__}
        try:
            if state=="processed": engine.drain()
        except Exception:
            # Event is already committed; leave it queued for the next cycle and record no content.
            outcome["drain"]="deferred"
        try:
            dest=destinations[state]/file.name
            if dest.exists(): dest=dest.with_name(str(time.time_ns())+"-"+dest.name)
            os.replace(file,dest)
        except OSError:
            outcome["move"]="failed"
        outcomes.append(outcome)
    return outcomes

def cycle(engine,*,inbox=None,as_of=None,timezone="Europe/London",source_manifest=None):
    outputs={"inbox":ingest_inbox(engine,inbox) if inbox else []}
    outputs["before_tick"]=engine.drain()
    if source_manifest:
        outputs["sources"]=poll(engine,source_manifest,as_of)
    outputs["ticks"]=engine.tick(as_of,timezone)
    outputs["jobs"]=engine.drain()
    return outputs

def serve(engine,*,inbox=None,interval=30,timezone="Europe/London",source_manifest=None):
    if type(interval) is not int or not 1<=interval<=3600: raise ValueError("interval must be 1–3600 seconds")
    source_day=None
    while True:
        today=datetime.now(ZoneInfo(timezone)).date().isoformat()
        manifest=source_manifest if today!=source_day else None
        try:
            results=cycle(engine,inbox=inbox,timezone=timezone,source_manifest=manifest)
        except Exception as exc:
            # Keep the worker alive; emit the error type only, never privileged content.
            print(json.dumps({"date":today,"error":type(exc).__name__}),flush=True)
        else:
            if manifest:
                # Retry transient observation errors on the next process restart/day, not every 30 seconds.
                source_day=today
            # Emit counts only, not privileged content or filenames.
            print(json.dumps({"date":today,"accepted_files":len(results["inbox"]),"jobs":len(results["before_tick"])+len(results["jobs"]),
                              "failed_jobs":sum(j["state"]=="failed" for j in results["before_tick"]+results["jobs"]),
                              "source_errors":sum(x["status"]=="error" for x in results.get("sources",[]))}),flush=True)
        time.sleep(interval)
