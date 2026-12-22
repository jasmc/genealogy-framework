"""A conservative GEDCOM subset adapter. JSON is authoritative; keep raw original."""
from dataclasses import dataclass, field
import re
from .model import blank, next_id, index, status_of, validate

@dataclass
class Node:
    tag: str
    value: str = ""
    xref: str | None = None
    children: list = field(default_factory=list)
    def all(self, tag):
        return [n for n in self.children if n.tag == tag]
    def first(self, tag, default=""):
        return next((n.value for n in self.children if n.tag == tag), default)

def parse(text):
    roots, stack = [], []
    for no, line in enumerate(text.splitlines(),1):
        if not line.strip():
            continue
        m = re.fullmatch(r"(\d+)\s+(?:(@[^@]+@)\s+)?([A-Za-z0-9_]+)(?:\s+(.*))?",line)
        if not m:
            raise ValueError(f"Unrecognized GEDCOM line {no}")
        level, xref, tag, value = m.groups()
        level = int(level)
        if level > len(stack):
            raise ValueError(f"Invalid GEDCOM nesting at line {no}")
        stack = stack[:level]
        node = Node(tag,value or "",xref)
        if level:
            stack[-1].children.append(node)
        else:
            roots.append(node)
        stack.append(node)
    return roots

def import_text(text, title="Imported genealogy", root_xref=None):
    records = parse(text.lstrip("\ufeff"))
    seen = set()
    for r in records:
        if r.xref and r.xref in seen:
            raise ValueError(f"Duplicate GEDCOM cross-reference {r.xref}")
        seen.add(r.xref)
    data = blank(title)
    data["sources"].append({"id":"S000001","title":"Imported GEDCOM (unverified)","kind":"inherited_tree",
                            "notes":"An inherited digital tree is not independent documentary proof."})
    gids, sids, family_type = {}, {}, {}
    stable=[r.first("_GFID") for r in records if r.tag=="INDI" and r.first("_GFID")]
    if len(stable)!=len(set(stable)):
        raise ValueError("Duplicate framework person ID in GEDCOM")
    stable={x for x in stable if re.fullmatch(r"P[A-Za-z0-9_.-]*",x)}
    n=1
    for rec in records:
        if rec.tag == "SOUR" and rec.xref:
            sid = next_id(data,"S")
            sids[rec.xref] = sid
            data["sources"].append({"id":sid,"title":rec.first("TITL") or rec.xref,
                "kind":"inherited_tree","external_id":rec.xref})
        if rec.tag == "INDI" and rec.xref:
            pid=rec.first("_GFID")
            if pid not in stable:
                while f"P{n:06d}" in stable or f"P{n:06d}" in gids.values(): n+=1
                pid=f"P{n:06d}";n+=1
            gids[rec.xref] = pid
            names = [n.value.replace("/","").strip().replace("@@","@") for n in rec.all("NAME")]
            def note_text(node):
                return node.value+"".join(("\n" if c.tag=="CONT" else "")+c.value for c in node.children if c.tag in ("CONT","CONC"))
            name = names[0] if names and names[0] else f"Unnamed individual {rec.xref}"
            data["people"].append({"id":pid,"name":name,"aliases":names[1:],
                "biography":"\n\n".join(note_text(n) for n in rec.all("NOTE")),"external_id":rec.xref,"name_literal":rec.first("NAME"),"sex":rec.first("SEX")})
            for fam in rec.all("FAMC"):
                pedi = fam.first("PEDI").lower()
                family_type[(rec.xref,fam.value)] = {"adopted":"adoptive","birth":"biological","foster":"unknown","sealing":"unknown"}.get(pedi,"biological" if not pedi else "unknown")
    if not gids:
        raise ValueError("No INDI records")
    if root_xref is not None and root_xref not in gids:
        raise ValueError("Requested GEDCOM root does not exist")
    data["root"] = gids[root_xref] if root_xref else None
    def claim(subject,predicate,value,node):
        aid = next_id(data,"A")
        refs = [{"source":"S000001","role":"supports","locator":node.xref or node.tag}]
        for ref in node.all("SOUR"):
            if ref.value in sids:
                refs.append({"source":sids[ref.value],"role":"mentions","locator":ref.first("PAGE")})
        data["assertions"].append({"id":aid,"subject":subject,"predicate":predicate,"value":value,
            "status":"probable","reason":"Inherited GEDCOM claim; original evidence has not been reviewed.","evidence":refs})
        return aid
    tags = {"BIRT":"birth","BAPM":"baptism","CHR":"christening","DEAT":"death","BURI":"burial","RESI":"residence","OCCU":"occupation","EMIG":"emigration","IMMI":"immigration"}
    for rec in records:
        if rec.tag != "INDI" or rec.xref not in gids:
            continue
        pid = gids[rec.xref]
        claim(pid,"name",rec.first("NAME"),rec)
        for node in rec.children:
            if node.tag in tags:
                eid = next_id(data,"E")
                event = {"id":eid,"person":pid,"kind":tags[node.tag],"date":node.first("DATE"),
                         "place":node.first("PLAC"),"detail":node.value}
                data["events"].append(event)
                event["assertion"]=claim(eid,event["kind"],{k:event[k] for k in ("date","place","detail")},node)
    relation_keys = set()
    def relation(u,v,kind,rec,parentage=None):
        key = (u,v,kind,parentage) if kind=="parent" else (*sorted((u,v)),kind,None)
        if key in relation_keys:
            return
        relation_keys.add(key)
        rid=next_id(data,"R")
        r={"id":rid,"from":u,"to":v,"kind":kind}
        if parentage:
            r["parentage"]=parentage
        data["relationships"].append(r)
        r["assertion"]=claim(rid,kind,v,rec)
    for rec in records:
        if rec.tag != "FAM":
            continue
        spouses = list(dict.fromkeys(n.value for n in rec.children if n.tag in ("HUSB","WIFE")))
        children = list(dict.fromkeys(n.value for n in rec.all("CHIL")))
        for x in spouses+children:
            if x not in gids:
                raise ValueError(f"Unresolved family cross-reference: {x}")
        for child in children:
            ptype=family_type.get((child,rec.xref),"biological")
            for p in spouses:
                relation(gids[child],gids[p],"parent",rec,ptype)
        if len(spouses)==2:
            relation(gids[spouses[0]],gids[spouses[1]],"partner",rec)
        if spouses:
            for node in rec.children:
                if node.tag in {"MARR","DIV","ENGA","MARB","MARC"}:
                    eid=next_id(data,"E")
                    event={"id":eid,"person":gids[spouses[0]],"participants":[gids[x] for x in spouses],
                           "kind":{"MARR":"marriage","DIV":"divorce","ENGA":"engagement","MARB":"marriage_banns","MARC":"marriage_contract"}[node.tag],
                           "date":node.first("DATE"),"place":node.first("PLAC"),"detail":node.value}
                    data["events"].append(event)
                    event["assertion"]=claim(eid,event["kind"],{k:event[k] for k in ("date","place","detail","participants")},node)
    errors=validate(data)
    if errors:
        raise ValueError("\n".join(errors))
    return data

def export_text(data, include_probable=False):
    """Normalized GEDCOM subset. Full claims and research remain in JSON."""
    errors=validate(data)
    if errors:
        raise ValueError("\n".join(errors))
    allowed={"documented","probable"} if include_probable else {"documented"}
    assertions=index(data,"assertions")
    people=index(data,"people")
    source_ids={s["id"]:f"@S{i}@" for i,s in enumerate(data["sources"],1)}
    xrefs={p:f"@I{i}@" for i,p in enumerate(people,1)}
    def clean(x):
        return str(x or "").replace("\r"," ").replace("\n"," ").replace("@","@@")
    lines=["0 HEAD","1 SOUR GENEALOGY_FRAMEWORK","2 VERS 0.2.0","1 GEDC","2 VERS 5.5.1","2 FORM LINEAGE-LINKED","1 CHAR UTF-8"]
    def cite(aid,level):
        a=assertions[aid]
        lines.append(f"{level} _GFSTATUS {a['status']}")
        for e in a["evidence"]:
            lines.append(f"{level} SOUR {source_ids[e['source']]}")
            if e.get("locator"):
                lines.append(f"{level+1} PAGE {clean(e['locator'])}")
            lines.append(f"{level+1} NOTE Evidence role: {e['role']}")
    from collections import defaultdict
    parents=defaultdict(list)
    partners=[]
    for r in data["relationships"]:
        if status_of(r,assertions) not in allowed:
            continue
        if r["kind"]=="parent" and r["parentage"] in {"biological","adoptive"}:
            parents[(r["from"],r["parentage"])].append(r)
        elif r["kind"]=="partner":
            partners.append(r)
    families={}
    for (c,ptype), rs in parents.items():
        p=tuple(sorted(r["to"] for r in rs))
        if len(p)>2:
            raise ValueError("GEDCOM subset cannot export more than two parents per parentage type")
        families.setdefault((ptype,p),{"children":{},"partner":None,"events":[]})["children"][c]=rs
    for r in partners:
        p=tuple(sorted((r["from"],r["to"])))
        families.setdefault(("biological",p),{"children":{},"partner":None,"events":[]})["partner"]=r
    family_tags={"marriage":"MARR","divorce":"DIV","engagement":"ENGA","marriage_banns":"MARB","marriage_contract":"MARC"}
    for e in data["events"]:
        if e["kind"] in family_tags and assertions[e["assertion"]]["status"] in allowed:
            participants=tuple(sorted(set(e.get("participants",[e["person"]]))))
            if len(participants)==2:
                families.setdefault(("biological",participants),{"children":{},"partner":None,"events":[]})["events"].append(e)
    famrefs={k:f"@F{i}@" for i,k in enumerate(families,1)}
    tags={"birth":"BIRT","baptism":"BAPM","christening":"CHR","death":"DEAT","burial":"BURI","residence":"RESI","occupation":"OCCU","emigration":"EMIG","immigration":"IMMI"}
    for pid,p in people.items():
        lines.extend([f"0 {xrefs[pid]} INDI",f"1 NAME {clean(p.get('name_literal') or p['name'])}",f"1 _GFID {pid}"])
        if p.get("sex") in ("M","F","U"):
            lines.append("1 SEX "+p["sex"])
        for name in p.get("aliases",[]):
            lines.append("1 NAME "+clean(name))
        for ev in data["events"]:
            if ev["person"]!=pid or ev["kind"] not in tags or assertions[ev["assertion"]]["status"] not in allowed:
                continue
            lines.append(f"1 {tags[ev['kind']]}"+(" "+clean(ev["detail"]) if ev.get("detail") else ""))
            for key,tag in (("date","DATE"),("place","PLAC")):
                if ev.get(key):
                    lines.append(f"2 {tag} {clean(ev[key])}")
            cite(ev["assertion"],2)
        for key,f in families.items():
            ptype,ps=key
            if pid in ps: lines.append("1 FAMS "+famrefs[key])
            if pid in f["children"]:
                lines.append("1 FAMC "+famrefs[key])
                lines.append("2 PEDI "+("adopted" if ptype=="adoptive" else "birth"))
    for key,f in families.items():
        ptype,ps=key
        lines.append(f"0 {famrefs[key]} FAM")
        # HUSB/WIFE are format slots, not a sex inference.
        ordered=sorted(ps,key=lambda p: (people[p].get("sex")=="F",p))
        for tag,p in zip(("HUSB","WIFE"),ordered):
            lines.append(f"1 {tag} {xrefs[p]}")
        for child,rs in f["children"].items():
            lines.append("1 CHIL "+xrefs[child])
            for r in rs:
                lines.append("2 _GFREL "+r["id"])
                cite(r["assertion"],3)
        if f["partner"]:
            cite(f["partner"]["assertion"],1)
        for ev in f["events"]:
            lines.append("1 "+family_tags[ev["kind"]])
            for k,tag in (("date","DATE"),("place","PLAC")):
                if ev.get(k): lines.append("2 "+tag+" "+clean(ev[k]))
            cite(ev["assertion"],2)
    for s in data["sources"]:
        lines += [f"0 {source_ids[s['id']]} SOUR","1 TITL "+clean(s["title"])]
        if s.get("locator"):
            lines.append("1 NOTE "+clean(s["locator"]))
    lines.append("0 TRLR")
    return "\n".join(lines)+"\n"
