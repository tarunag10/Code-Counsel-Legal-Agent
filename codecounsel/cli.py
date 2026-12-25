import argparse
import json
from pathlib import Path
from .store import Store
from .engine import Engine
from .agents import AGENT_NAMES,cite
from .model import CompatibleModel
from .worker import cycle,serve
from .watch import poll

def parser():
    p=argparse.ArgumentParser(prog="code-counsel")
    p.add_argument("--db",default="private/matters.sqlite")
    p.add_argument("--model",action="store_true",help="explicitly enable configured model drafting")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("agents")
    event=sub.add_parser("submit"); event.add_argument("file")
    worker=sub.add_parser("run"); worker.add_argument("--limit",type=int,default=1000)
    tick=sub.add_parser("tick"); tick.add_argument("--as-of"); tick.add_argument("--timezone",default="Europe/London")
    for name in ("cycle","serve"):
        cmd=sub.add_parser(name); cmd.add_argument("--inbox"); cmd.add_argument("--timezone",default="Europe/London"); cmd.add_argument("--sources")
        if name=="cycle": cmd.add_argument("--as-of")
        else: cmd.add_argument("--interval",type=int,default=30)
    st=sub.add_parser("status"); st.add_argument("--matter")
    sh=sub.add_parser("show"); sh.add_argument("matter")
    ca=sub.add_parser("citation"); ca.add_argument("matter"); ca.add_argument("doc"); ca.add_argument("version"); ca.add_argument("start",type=int); ca.add_argument("end",type=int)
    ap=sub.add_parser("review"); ap.add_argument("artifact"); ap.add_argument("decision",choices=["approve","reject"]); ap.add_argument("--reviewer",required=True); ap.add_argument("--note",required=True); ap.add_argument("--conflict-reviewed",action="store_true"); ap.add_argument("--precedent-reviewed",action="store_true")
    watch=sub.add_parser("watch"); watch.add_argument("manifest"); watch.add_argument("--as-of")
    retry=sub.add_parser("retry-failed"); retry.add_argument("job",type=int); retry.add_argument("--reason",required=True)
    sub.add_parser("audit-verify")
    sub.add_parser("demo")
    return p

def main(argv=None):
    args=parser().parse_args(argv)
    s=Store(args.db)
    try:
        e=Engine(s,CompatibleModel.from_env() if args.model else None)
        cmd=args.command
        if cmd=="agents": out=list(AGENT_NAMES)
        elif cmd=="submit":
            path=Path(args.file)
            if path.stat().st_size>2_200_000: raise ValueError("event file too large")
            d=json.loads(path.read_text())
            if set(d)-{"kind","matter_id","payload","event_id"}: raise ValueError("unknown envelope fields")
            out={"event":e.submit(d["kind"],d["matter_id"],d["payload"],d.get("event_id"))}
        elif cmd=="run": out=e.drain(args.limit)
        elif cmd=="tick": out=e.tick(args.as_of,args.timezone)
        elif cmd=="cycle": out=cycle(e,inbox=args.inbox,as_of=args.as_of,timezone=args.timezone,source_manifest=args.sources)
        elif cmd=="serve":
            serve(e,inbox=args.inbox,interval=args.interval,timezone=args.timezone,source_manifest=args.sources); return 0
        elif cmd=="status":
            out={"jobs":s.query("SELECT state,count(*) AS count FROM jobs GROUP BY state"),
                 "matters":s.query("SELECT id,status FROM matters"+(" WHERE id=?" if args.matter else ""),(args.matter,) if args.matter else ()),
                 "artifact_counts":s.query("SELECT kind,status,count(*) AS count FROM artifacts"+(" WHERE matter_id=?" if args.matter else "")+" GROUP BY kind,status",(args.matter,) if args.matter else ())}
        elif cmd=="show":
            out={"matter":s.matter(args.matter),"records":s.records(args.matter),"artifacts":s.artifacts(args.matter)}
        elif cmd=="citation":
            d=s.doc(args.matter,args.doc,args.version)
            if not d or not 0<=args.start<args.end<=len(d["text"]): raise ValueError("missing document or invalid offsets")
            out=cite(d,args.start,args.end)
        elif cmd=="review": out={"status":e.approve(args.artifact,args.reviewer,args.decision,args.note,conflict_reviewed=args.conflict_reviewed,precedent_reviewed=args.precedent_reviewed)}
        elif cmd=="watch": out=poll(e,args.manifest,args.as_of)
        elif cmd=="retry-failed": e.retry_failed(args.job,args.reason); out={"status":"queued"}
        elif cmd=="audit-verify": out={"valid":s.verify_audit()}
        elif cmd=="demo":
            from .demo import run_demo
            out=run_demo(e)
        print(json.dumps(out,indent=2,ensure_ascii=False))
        if cmd=="audit-verify" and not out["valid"]: return 1
        if cmd=="watch" and any(x["status"]=="error" for x in out): return 1
        if cmd=="run" and any(x["state"]=="failed" for x in out): return 1
        return 0
    except (ValueError,KeyError,TypeError,OSError) as ex:
        # The CLI is a trusted local operator surface. Avoid printing document content.
        print(json.dumps({"error":type(ex).__name__,"message":str(ex)})); return 1
    except KeyboardInterrupt: return 130
    finally: s.close()
