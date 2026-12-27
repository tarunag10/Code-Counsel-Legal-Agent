"""Opt-in source monitor. Byte changes are observations, not legal conclusions."""
import hashlib
import difflib
from html.parser import HTMLParser
import json
import urllib.request
from urllib.parse import urlsplit
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from .events import identifier,tags,day
from .model import NoRedirect

HOSTS={"www.gov.uk","www.legislation.gov.uk","legislation.gov.uk","www.justice.gov.uk","www.sra.org.uk","www.handbook.fca.org.uk","www.fca.org.uk"}
MAX_BYTES=5_000_000

def assert_source_url(url):
    u=urlsplit(url)
    if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None,443) or u.fragment or u.query:
        raise ValueError("source URL is not on the official HTTPS host allowlist")
    return url

def fetch_source(url):
    assert_source_url(url)
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(url,headers={"User-Agent":"CodeCounselResearch/0.1"})
    with opener.open(req,timeout=20) as response:
        raw=response.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError("source exceeds size limit")
    return raw

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden=0
        self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","noscript"}: self.hidden+=1
    def handle_endtag(self,tag):
        if tag in {"script","style","noscript"} and self.hidden: self.hidden-=1
    def handle_data(self,data):
        if not self.hidden and data.strip(): self.parts.append(" ".join(data.split()))

def visible_text(raw):
    parser=VisibleText()
    parser.feed(raw.decode("utf-8",errors="replace"))
    return "\n".join(parser.parts)

def observe(engine,source,raw,as_of):
    """Store a baseline/hash, fan out changes to currently active tagged matters."""
    if set(source)!={"source_id","url","tags"}: raise ValueError("invalid source config")
    identifier(source["source_id"]); tags(source["tags"]); day(as_of)
    # The allowlist is enforced on every observation, not only when fetching over the network.
    assert_source_url(source["url"])
    if not isinstance(raw,bytes) or not raw or len(raw)>MAX_BYTES: raise ValueError("invalid source bytes")
    sha=hashlib.sha256(raw).hexdigest()
    store=engine.store
    with store.transaction():
        store.db.execute("CREATE TABLE IF NOT EXISTS source_watch(id TEXT PRIMARY KEY,url TEXT NOT NULL,sha TEXT NOT NULL,observed TEXT NOT NULL)")
        store.db.execute("CREATE TABLE IF NOT EXISTS source_snapshots(id TEXT NOT NULL,sha TEXT NOT NULL,text TEXT NOT NULL,PRIMARY KEY(id,sha))")
        old=store.one("SELECT * FROM source_watch WHERE id=?",(source["source_id"],))
        if old and old["url"]!=source["url"]: raise ValueError("source ID cannot change URL")
        if old and old["sha"]==sha: return {"status":"unchanged","source_id":source["source_id"]}
        normalized=visible_text(raw)
        store.db.execute("INSERT OR IGNORE INTO source_snapshots VALUES(?,?,?)",(source["source_id"],sha,normalized))
        store.db.execute("INSERT INTO source_watch VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET sha=excluded.sha,observed=excluded.observed",
            (source["source_id"],source["url"],sha,as_of))
        store.audit("source.observed",{"source":source["source_id"],"hash":sha,"previous":old["sha"] if old else None})
        if not old: return {"status":"baseline","source_id":source["source_id"]}
        previous=store.one("SELECT text FROM source_snapshots WHERE id=? AND sha=?",(source["source_id"],old["sha"]))
        previous_text=previous["text"] if previous else ""
        # Limit diff input/output; raw-byte hashes still cover entire response.
        diff="\n".join(difflib.unified_diff(previous_text[:100000].splitlines(),normalized[:100000].splitlines(),fromfile="previous",tofile="current",n=2))[:4000]
        count=0
        for m in store.query("SELECT id FROM matters WHERE status IN ('open','provisional')"):
            engine._submit("regulation.observed",m["id"],{**source,"sha":sha,"previous_sha":old["sha"],"observed_on":as_of,"text_changed":previous_text!=normalized,"change_excerpt":diff or "[No changed text in bounded preview]"},internal=True)
            count+=1
        return {"status":"changed","source_id":source["source_id"],"matter_events":count}

def poll(engine,manifest,as_of=None,fetch=fetch_source):
    as_of=as_of or datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    sources=json.loads(Path(manifest).read_text())
    if not isinstance(sources,list) or len(sources)>100: raise ValueError("expected at most 100 source entries")
    results=[]
    for source in sources:
        try: results.append(observe(engine,source,fetch(source["url"]),as_of))
        except Exception as exc: results.append({"status":"error","source_id":source.get("source_id") if isinstance(source,dict) else None,"error":type(exc).__name__})
    return results
