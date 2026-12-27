"""Private, local SQLite state. Never place its database in a public repository."""
import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS matters (
 id TEXT PRIMARY KEY, data TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS documents (
 matter_id TEXT NOT NULL REFERENCES matters(id), doc_id TEXT NOT NULL,
 version TEXT NOT NULL, sha TEXT NOT NULL, text TEXT NOT NULL, meta TEXT NOT NULL,
 seq INTEGER PRIMARY KEY AUTOINCREMENT,
 UNIQUE(matter_id,doc_id,version));
CREATE TABLE IF NOT EXISTS events (
 id TEXT PRIMARY KEY, matter_id TEXT NOT NULL, kind TEXT NOT NULL,
 payload TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS jobs (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL REFERENCES events(id),
 agent TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'queued',
 attempts INTEGER NOT NULL DEFAULT 0, error TEXT, UNIQUE(event_id,agent));
CREATE TABLE IF NOT EXISTS records (
 matter_id TEXT NOT NULL REFERENCES matters(id), kind TEXT NOT NULL, key TEXT NOT NULL,
 data TEXT NOT NULL, event_id TEXT NOT NULL, updated TEXT NOT NULL,
 PRIMARY KEY(matter_id,kind,key));
CREATE TABLE IF NOT EXISTS artifacts (
 id TEXT PRIMARY KEY, matter_id TEXT NOT NULL REFERENCES matters(id), agent TEXT NOT NULL,
 kind TEXT NOT NULL, data TEXT NOT NULL, evidence TEXT NOT NULL,
 requires_evidence INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'draft',
 created TEXT NOT NULL, event_id TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, action TEXT NOT NULL,
 data TEXT NOT NULL, previous TEXT NOT NULL, hash TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS jobs_state_seq ON jobs(state,seq);
CREATE INDEX IF NOT EXISTS documents_by_matter ON documents(matter_id,doc_id,seq);
CREATE INDEX IF NOT EXISTS artifact_by_matter ON artifacts(matter_id,kind);
"""

class Store:
    def __init__(self, path, create=True):
        try:
            self._open(path, create)
        except (sqlite3.Error,OSError) as exc:
            self._close_quietly()
            # Actionable operator error instead of a traceback or a partial database.
            if isinstance(exc,IsADirectoryError) or getattr(exc,"errno",None)==21:
                raise ValueError("database path is a directory, not a file") from None
            if isinstance(exc,sqlite3.DatabaseError):
                raise ValueError("database file is unreadable or not a SQLite database") from None
            raise ValueError("cannot open database: "+type(exc).__name__) from None

    def _open(self, path, create=True):
        self.db = None
        if path != ":memory:":
            path = Path(path)
            if not create and not path.exists():
                # Read-only commands never create a database file; report an empty state instead.
                path = ":memory:"
            else:
                path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                # Refuse to treat a directory as a database file.
                if path.is_dir():
                    raise IsADirectoryError(str(path))
                if create:
                    # Restrict newly-created files; existing directories remain the operator's responsibility.
                    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
                    os.close(fd)
                    os.chmod(path, 0o600)
        self.db = sqlite3.connect(str(path), isolation_level=None, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA busy_timeout=30000")
        self.db.executescript(SCHEMA)

    def _close_quietly(self):
        db = getattr(self,"db",None)
        if db is not None:
            try:
                db.close()
            except sqlite3.Error:
                pass
        self.db = None

    def close(self):
        self.db.close()

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self.db.rollback()
            raise
        else:
            self.db.commit()

    def query(self, sql, args=()):
        return [dict(row) for row in self.db.execute(sql, args)]

    def one(self, sql, args=()):
        row = self.db.execute(sql, args).fetchone()
        return dict(row) if row else None

    def audit(self, action, data):
        previous = self.one("SELECT hash FROM audit ORDER BY seq DESC LIMIT 1")
        previous = previous["hash"] if previous else "0"*64
        ts, encoded = now(), dump(data)
        hash_ = digest(dump([ts, action, encoded, previous]))
        self.db.execute("INSERT INTO audit(ts,action,data,previous,hash) VALUES(?,?,?,?,?)",
                        (ts, action, encoded, previous, hash_))

    def verify_audit(self):
        previous = "0"*64
        for row in self.query("SELECT * FROM audit ORDER BY seq"):
            expected = digest(dump([row["ts"],row["action"],row["data"],previous]))
            if row["previous"] != previous or row["hash"] != expected:
                return False
            previous = expected
        return True

    def matter(self, matter):
        row = self.one("SELECT * FROM matters WHERE id=?", (matter,))
        if row:
            row["data"] = json.loads(row["data"])
        return row

    def records(self, matter, kind=None):
        rows = self.query("SELECT * FROM records WHERE matter_id=?"+(" AND kind=?" if kind else "")+
                          " ORDER BY kind,key", (matter, kind) if kind else (matter,))
        for row in rows:
            row["data"] = json.loads(row["data"])
        return rows

    def record(self, matter, kind, key, data, event):
        before = self.one("SELECT data FROM records WHERE matter_id=? AND kind=? AND key=?", (matter,kind,key))
        self.db.execute("""INSERT INTO records VALUES(?,?,?,?,?,?) ON CONFLICT(matter_id,kind,key)
          DO UPDATE SET data=excluded.data,event_id=excluded.event_id,updated=excluded.updated""",
          (matter,kind,key,dump(data),event,now()))
        self.audit("record.updated", {"matter":matter,"kind":kind,"key":key,"event":event,
                                  "before_hash":digest(before["data"]) if before else None,"hash":digest(dump(data))})

    def doc(self, matter, doc_id, version):
        return self.one("SELECT * FROM documents WHERE matter_id=? AND doc_id=? AND version=?",
                        (matter,doc_id,version))

    def latest_doc(self,matter,doc_id):
        return self.one("SELECT * FROM documents WHERE matter_id=? AND doc_id=? ORDER BY seq DESC LIMIT 1",
                        (matter,doc_id))

    def validate_citation(self, matter, cite, *, latest=True):
        if not isinstance(cite,dict) or set(cite)!={"doc_id","version","sha","start","end","quote"}:
            return "malformed citation"
        if not all(isinstance(cite[k],str) for k in ("doc_id","version","sha","quote")):
            return "invalid citation values"
        row = self.doc(matter,cite["doc_id"],cite["version"])
        if not row or row["sha"]!=cite["sha"] or digest(row["text"])!=row["sha"]:
            return "document or hash mismatch"
        a,b = cite["start"],cite["end"]
        if type(a) is not int or type(b) is not int or not 0<=a<b<=len(row["text"]):
            return "invalid offsets"
        if row["text"][a:b]!=cite["quote"] or not cite["quote"].strip():
            return "quote mismatch"
        if latest and self.latest_doc(matter,cite["doc_id"])["version"]!=cite["version"]:
            return "superseded source version"
        return None

    def artifact(self, artifact_id):
        row = self.one("SELECT * FROM artifacts WHERE id=?", (artifact_id,))
        if row:
            row["data"],row["evidence"] = json.loads(row["data"]),json.loads(row["evidence"])
        return row

    def artifacts(self,matter):
        return [self.artifact(r["id"]) for r in self.query("SELECT id FROM artifacts WHERE matter_id=? ORDER BY created,id",(matter,))]
