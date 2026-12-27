import argparse
import json
from pathlib import Path
from ..store import Store
from .knowledge import Knowledge
from .agents import DOMAINS,options,plan
from .runtime import Runtime,cycle,serve

def read(path):
    path=Path(path)
    if path.stat().st_size>2_200_000: raise ValueError("input file too large")
    return json.loads(path.read_text())

def main(argv=None):
    p=argparse.ArgumentParser(prog="python -m codecounsel.specialists",description="Specialist legal agents over the pinned reference corpus (research prototype).")
    from . import __version__
    p.add_argument("--version",action="version",version="codecounsel.specialists "+__version__)
    p.add_argument("--db",default="private/matters.sqlite")
    p.add_argument("--model",action="store_true",help="Enable configured model only for existing core handlers")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("verify-knowledge")
    sub.add_parser("agents")
    a=sub.add_parser("profiles");a.add_argument("domain",choices=DOMAINS)
    a=sub.add_parser("plan");a.add_argument("domain",choices=DOMAINS);a.add_argument("--profile")
    a=sub.add_parser("lookup");a.add_argument("domain",choices=DOMAINS);a.add_argument("key")
    a=sub.add_parser("search");a.add_argument("domain",choices=DOMAINS);a.add_argument("query");a.add_argument("--limit",type=int,default=20)
    a=sub.add_parser("configure");a.add_argument("matter");a.add_argument("domain",choices=DOMAINS);a.add_argument("profile")
    a=sub.add_parser("import-handoff");a.add_argument("file")
    a=sub.add_parser("forward");a.add_argument("file");a.add_argument("--reviewer",required=True);a.add_argument("--note",required=True)
    a=sub.add_parser("retry");a.add_argument("job");a.add_argument("--reason",required=True)
    a=sub.add_parser("run");a.add_argument("--limit",type=int,default=1000)
    sub.add_parser("status")
    for name in ("cycle","serve"):
        a=sub.add_parser(name);a.add_argument("--inbox");a.add_argument("--handoffs");a.add_argument("--sources");a.add_argument("--timezone",default="Europe/London")
        if name=="cycle": a.add_argument("--as-of")
        else:a.add_argument("--interval",type=int,default=30)
    sub.add_parser("demo")
    args=p.parse_args(argv);k=Knowledge();s=None
    try:
        if args.cmd=="verify-knowledge":
            out=k.verify(); print(json.dumps(out,indent=2));return int(bool(out["failures"]))
        if args.cmd=="agents":
            from ..agents import AGENT_NAMES
            from .agents import NAMES,ROLE_MAP
            out={"core":list(AGENT_NAMES),"specialists":[{"id":NAMES[d],"role_map":ROLE_MAP[d]} for d in DOMAINS]}
        elif args.cmd=="profiles": out=options(k,args.domain)
        elif args.cmd=="plan": out=plan(k,args.domain,args.profile)
        elif args.cmd=="search": out=k.search(args.domain,args.query,args.limit)
        elif args.cmd=="lookup": out=k.lookup(args.domain,args.key)
        else:
            model=None
            if args.model:
                from ..model import CompatibleModel
                model=CompatibleModel.from_env()
            s=Store(args.db);rt=Runtime(s,k,model)
            if args.cmd=="configure": out={"job":rt.configure(args.matter,args.domain,args.profile)}
            elif args.cmd=="import-handoff": out={"job":rt.import_handoff(read(args.file))}
            elif args.cmd=="forward": out={"event":rt.forward(read(args.file),args.reviewer,args.note)}
            elif args.cmd=="retry": rt.retry(args.job,args.reason);out={"status":"queued"}
            elif args.cmd=="status": out=rt.status()
            elif args.cmd=="run": out=rt.drain(args.limit)
            elif args.cmd=="cycle": out=cycle(rt,inbox=args.inbox,handoffs=args.handoffs,source_manifest=args.sources,as_of=args.as_of,timezone=args.timezone)
            elif args.cmd=="serve": serve(rt,inbox=args.inbox,handoffs=args.handoffs,source_manifest=args.sources,interval=args.interval,timezone=args.timezone);return 0
            elif args.cmd=="demo":
                from .demo import demo
                out=demo(rt)
        print(json.dumps(out,ensure_ascii=False,indent=2))
        if isinstance(out,dict) and any(x.get("state")=="failed" for x in out.get("specialist_jobs",[])):return 1
        return 0
    except (ValueError,KeyError,TypeError,OSError) as ex:
        print(json.dumps({"error":type(ex).__name__}));return 1
    except KeyboardInterrupt:return 130
    finally:
        if s:s.close()
if __name__=="__main__":raise SystemExit(main())
