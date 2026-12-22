"""Generate read-only research dossiers from one canonical dataset."""
from pathlib import Path
from hashlib import sha256
from .model import index

def write_dossiers(data, graph, destination):
    root=Path(destination)
    if root.exists():
        raise ValueError("Dossier destination must be new; never overwrite existing research.")
    root.mkdir(parents=True)
    (root/"people").mkdir()
    (root/"branches").mkdir()
    people=index(data,"people")
    occurrences=index(graph,"occurrences")
    assertions=index(data,"assertions")
    def write(path,lines):
        (root/path).write_text("\n".join(lines)+"\n",encoding="utf-8")
    def bid_path(bid):
        return "branch-" + sha256(bid.encode()).hexdigest()
    def path_text(oid):
        o=occurrences[oid]
        names=" → ".join(people[p]["name"]+" ("+p+")" for p in o["path"])
        prefix="PROVISIONAL: " if o["provisional"] else ""
        return prefix+names+"; edges: "+", ".join(o["relationships"])
    for p in data["people"]:
        pid=p["id"]
        lines=["# "+p["name"],"","ID: "+pid,"","## Biography",p.get("biography") or "Not recorded.","","## Aliases",", ".join(p.get("aliases",[])) or "None recorded.","","## Occurrence paths"]
        lines += ["- "+path_text(o["id"]) for o in graph["occurrences"] if o["person"]==pid]
        lines += ["","## Events"]
        for ev in data["events"]:
            if ev["person"]==pid or pid in ev.get("participants",[]):
                a=assertions[ev["assertion"]]
                lines.append("- "+ev["kind"]+": "+", ".join(str(ev.get(k,"")) for k in ("date","place","detail"))+" — "+a["status"]+" ("+a["id"]+")")
        lines += ["","## Relationships"]
        for r in data["relationships"]:
            if pid in (r["from"],r["to"]):
                other=r["to"] if r["from"]==pid else r["from"]
                a=assertions[r["assertion"]]
                lines.append("- "+r["kind"]+": ["+people[other]["name"]+"]("+other+".md) — "+a["status"]+" ("+a["id"]+")")
        lines += ["","## Assertions","See [assertion register](../Assertions.md) and [source catalogue](../Sources.md)."]
        write(Path("people")/(pid+".md"),lines)
    for b in graph["branches"]:
        path=Path("branches")/bid_path(b["id"])
        (root/path).mkdir()
        lines=["# "+people[b["person"]]["name"],"",b["id"]+" · generation "+str(b["generation"]),
                "", "[Canonical person profile](../../people/"+b["person"]+".md)",
                "", "## Occurrences"]
        lines += ["- "+path_text(o) for o in b["occurrences"]]
        if b["parent"]:
            lines += ["","[Parent research unit](../"+bid_path(b["parent"])+"/Summary.md)"]
        lines += ["","## Child research units"]
        lines += ["- ["+people[br["person"]]["name"]+"](../"+bid_path(br["id"])+"/Summary.md)" for br in graph["branches"] if br["id"] in b["children"]]
        lines += ["","## Gaps"]
        lines += ["- "+g["person"]+": "+str(g["missing_parent_positions"])+" missing parent position(s) at generation "+str(g["generation"]) for g in graph["gaps"] if g["branch"]==b["id"]]
        lines += ["","[Research dossier](Dossier.md)"]
        write(path/"Summary.md",lines)
        qlist=[q for q in data["questions"] if q.get("branch")==b["id"]]
        lines=["# Research dossier",b["id"],"","Derived from canonical data; update questions and activities there.","","## Questions"]
        for q in qlist:
            lines += ["","### "+q["id"]+" — "+q["question"],"State: "+q["state"],"Next step: "+q["next_step"]]
            lines += ["- "+a["date"]+" — "+a["coverage"]+"; "+a["result"]+"; resume: "+a["next_step"] for a in data["activities"] if a["question"]==q["id"]]
        if not qlist: lines.append("No assigned questions.")
        write(path/"Dossier.md",lines)
    lines=["# Source catalogue"]
    for s in data["sources"]:
        lines += ["","## "+s["id"]+" — "+s["title"]]+["- "+k+": "+str(v) for k,v in s.items() if k not in ("id","title")]
    write(Path("Sources.md"),lines)
    lines=["# Assertion register"]
    for a in data["assertions"]:
        lines += ["","## "+a["id"],a["subject"]+" | "+a["predicate"]+" | "+str(a["value"]),a["status"]+": "+a["reason"]]
        lines += ["- "+e["source"]+" ("+e["role"]+"): "+e.get("locator","") for e in a["evidence"]]
    write(Path("Assertions.md"),lines)
    lines=["# Research questions"]
    for q in data["questions"]:
        lines += ["","## "+q["id"]+" — "+q["question"],q["state"]+" | Next: "+q["next_step"]]
    write(Path("Questions.md"),lines)
    lines=["# Manual consultation register","","Prepared requests have not been sent by this software."]
    for q in data["questions"]:
        for r in q.get("manual_requests",[]):
            lines += ["","## "+q["id"]+" / "+r["id"],r["state"]+" — "+r["objective"],"Archive: "+r["archive"],"Reference: "+r["reference"],"Action: "+r["action"]]
            lines += ["- "+str(h) for h in r.get("history",[])]
    write(Path("Manual_consultations.md"),lines)
    lines=["# Research activity log"]
    for a in data["activities"]:
        lines += ["","## "+a["id"]+" · "+a["date"]]+["- "+k+": "+str(v) for k,v in a.items() if k not in ("id","date")]
    write(Path("Research_log.md"),lines)
    write(Path("README.md"),["# "+data["title"],"","Private derived snapshot; do not edit as the canonical record.","","[Central research unit](branches/"+bid_path(graph["branches"][0]["id"])+"/Summary.md)","","[Questions](Questions.md) · [Research log](Research_log.md) · [Source catalogue](Sources.md) · [Manual consultations](Manual_consultations.md)"])
