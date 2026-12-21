"""Read-only, checksum-pinned upstream reference corpus. No upstream code runs on import."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/"integrations/manifest.json"
REPOS={"contract":"contract-intelligence","conveyancing":"ew-conveyancing-legal","litigation":"ew-litigation-legal"}

class Knowledge:
    def __init__(self,root=ROOT):
        self.root=Path(root)
        manifest=json.loads((self.root/"integrations/manifest.json").read_text())
        if manifest.get("schema_version")!=1: raise ValueError("unsupported knowledge manifest")
        self.items={}
        for f in manifest["sources"]:
            key=(f["repo"],f["path"])
            if key in self.items: raise ValueError("duplicate knowledge path")
            expected="integrations/upstream/"+f["repo"]+"/"+f["path"]
            if f["repo"] not in REPOS.values() or f["path_in_repository"]!=expected or ".." in Path(f["path"]).parts or Path(f["path"]).is_absolute():
                raise ValueError("invalid manifest path")
            self.items[key]=f
        self.excluded=manifest.get("excluded",[])

    def entry(self,domain,path):
        try: return self.items[(REPOS[domain],path)]
        except KeyError: raise ValueError("source file not in pinned corpus") from None

    def read(self,domain,path):
        f=self.entry(domain,path)
        local=self.root/f["path_in_repository"]
        if not local.resolve().is_relative_to(self.root.resolve()/"integrations"/"upstream"):
            raise ValueError("reference path leaves corpus")
        raw=local.read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        if len(raw)!=f["size"] or hashlib.sha256(raw).hexdigest()!=f["sha256"] or blob!=f["blob"]:
            raise ValueError("pinned source integrity mismatch")
        return raw.decode("utf-8")

    def json(self,domain,path): return json.loads(self.read(domain,path))

    def ref(self,domain,path):
        f=self.entry(domain,path)
        self.read(domain,path)
        return {"repository":"tarunag10/"+f["repo"],"commit":f["rev"],"path":path,"blob_sha":f["blob"],
                "sha256":f["sha256"],"url":"https://github.com/tarunag10/"+f["repo"]+"/blob/"+f["rev"]+"/"+path,
                "status":"historical-reference-not-current-law"}

    def verify(self):
        failures=[]; counts={d:0 for d in REPOS}
        for d,repo in REPOS.items():
            for r,p in self.items:
                if r!=repo: continue
                try: self.read(d,p); counts[d]+=1
                except (ValueError,OSError,UnicodeError): failures.append({"domain":d,"path":p})
        return {"verified_counts":counts,"failures":failures,"excluded":self.excluded}

    def search(self,domain,query,limit=20):
        if domain not in REPOS or not isinstance(query,str) or not query.strip() or not 1<=limit<=100:
            raise ValueError("domain, query and bounded limit required")
        out=[]
        for r,p in sorted(self.items):
            if r!=REPOS[domain] or not p.endswith((".md",".json")): continue
            for i,line in enumerate(self.read(domain,p).splitlines(),1):
                if query.casefold() in line.casefold():
                    out.append({"source":self.ref(domain,p),"line":i,"excerpt":line[:1000]})
                    if len(out)>=limit: return out
        return out


    def lookup(self,domain,key):
        """Exact identifier lookup (not fuzzy legal-rule selection)."""
        if domain not in REPOS or not isinstance(key,str) or not key.strip() or len(key)>200:
            raise ValueError("domain and exact identifier required")
        paths={
          "conveyancing":["knowledge/workflows/profiles.json","knowledge/workflows/stages.json","knowledge/building-safety/profiles.json","knowledge/forms/catalogue.json","knowledge/building-safety/forms.json","knowledge/legislation/rules.json","knowledge/building-safety/rules.json","knowledge/legislation/source-index.json","knowledge/building-safety/sources.json","knowledge/lenders/lender-directory.json"],
          "litigation":["knowledge/rule-register.json","sources.json","knowledge/workflows/profiles.json"],
          "contract":[]
        }
        out=[]
        for path in paths[domain]:
            data=self.json(domain,path)
            if isinstance(data,list): rows=data
            elif isinstance(data,dict):
                rows=[]
                for member in ("rules","sources","profiles","lenders","forms"):
                    collection=data.get(member)
                    if isinstance(collection,list): rows.extend(collection)
                    elif isinstance(collection,dict): rows.extend({"id":ident,**value} for ident,value in collection.items() if isinstance(value,dict))
            else: rows=[]
            for row in rows:
                if not isinstance(row,dict): continue
                if any(isinstance(row.get(field),str) and row[field].casefold()==key.casefold() for field in ("id","code","rule_id","version_id","lender_id","name","lender","canonical_name")):
                    out.append({"source":self.ref(domain,path),"record":row,"point_of_use_status":"review_required"})
        return out
