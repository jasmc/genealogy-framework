"""Guarded canonical record changes and reviewed identity reconciliation."""
from copy import deepcopy
from datetime import datetime, timezone
from .model import edit, validate, index, KINDS, next_id
from .workspace import fingerprint

PREFIX=dict(zip(KINDS,("P","R","E","S","A","Q","L")))

def apply_changes(data,changes,allow_activities=False):
    """All changes validate as one transaction; record-hash compare and swap.

    No deletes; updates explicitly include the old fingerprint. Research activity
    is appended via the research workflow, not edited by arbitrary bundles.
    """
    if not isinstance(changes,list) or not changes:
        raise ValueError("A nonempty changes array is required")
    if not all(isinstance(x,dict) for x in changes):
        raise ValueError("Malformed change")
    result=[]
    taken={x["id"] for k in KINDS for x in data[k]}|set(data.get("retired_ids",[]))
    for ch in changes:
        kind=ch.get("collection"); op=ch.get("op"); record=deepcopy(ch.get("record"))
        if kind not in KINDS or not isinstance(record,dict) or op not in {"add","replace"}:
            raise ValueError("Invalid change collection, operation or record")
        if kind=="activities" and not (allow_activities and op=="add"):
            raise ValueError("Use research log for activities")
        if kind=="sources" and record.get("object") and op=="add":
            raise ValueError("Use ingest-source for original bytes")
        if op=="add":
            ident=record.get("id") or next_id(data,PREFIX[kind])
            if ident in taken: raise ValueError("Duplicate or retired ID: "+ident)
            record["id"]=ident; taken.add(ident); data[kind].append(record)
        else:
            ident=record.get("id")
            old=index(data,kind).get(ident)
            if old is None or fingerprint(old)!=ch.get("expected"):
                raise ValueError("Changed or missing record: "+str(ident))
            if kind=="sources" and any(old.get(k)!=record.get(k) for k in ("object","sha256","size")):
                raise ValueError("Original bytes cannot be replaced in a record")
            if kind=="questions" and old.get("state")=="in_progress":
                raise ValueError("Active question changes require its assigned research workflow")
            data[kind][data[kind].index(old)]=record
        result.append(ident)
    errors=validate(data)
    if errors: raise ValueError("\n".join(errors))
    return result

def edit_records(path,changes):
    with edit(path,operation="record_batch") as data:
        return apply_changes(data,changes)

def merge_person(data, retire, keep, reason, evidence, reviewer):
    """Propose an explicit identity merge; fail on ambiguous duplicate topology."""
    if retire==keep or not reason.strip() or not reviewer.strip():
        raise ValueError("Distinct identities, rationale and reviewer required")
    people=index(data,"people"); sources=index(data,"sources")
    if retire not in people or keep not in people or not evidence or any(s not in sources for s in evidence):
        raise ValueError("Known people and citable evidence required")
    merged=deepcopy(data)
    old=deepcopy(people[retire]); target=next(p for p in merged["people"] if p["id"]==keep)
    target["aliases"]=list(dict.fromkeys(target.get("aliases",[])+[old["name"]]+old.get("aliases",[])))
    # Preserve both biographies explicitly, never silently choose one.
    if old.get("biography") and old.get("biography")!=target.get("biography"):
        target["biography"]="\n\n".join(filter(None,[target.get("biography",""),"Imported biography from "+retire+":\n"+old["biography"]]))
    merged["people"]=[p for p in merged["people"] if p["id"]!=retire]
    for r in merged["relationships"]:
        for key in ("from","to"):
            if r[key]==retire: r[key]=keep
        a=index(merged,"assertions").get(r.get("assertion"))
        if a: a["value"]=r["to"]
    for e in merged["events"]:
        if e["person"]==retire: e["person"]=keep
        if "participants" in e:e["participants"]=list(dict.fromkeys(keep if p==retire else p for p in e["participants"]))
    for a in merged["assertions"]:
        if a["subject"]==retire: a["subject"]=keep
    for q in merged["questions"]:
        if retire in q.get("people",[]): q["people"]=list(dict.fromkeys(keep if p==retire else p for p in q["people"]))
    if merged["root"]==retire: merged["root"]=keep
    merged.setdefault("retired_ids",[]).append(retire)
    aliases=merged.setdefault("identity_aliases",{})
    for k,v in list(aliases.items()):
        if v==retire: aliases[k]=keep
    aliases[retire]=keep
    merged.setdefault("identity_history",[]).append({"retired":retire,"kept":keep,"retired_record":old,
        "retained_record_before":deepcopy(people[keep]),"reason":reason,"sources":evidence,"reviewer":reviewer,
        "at":datetime.now(timezone.utc).isoformat()})
    errors=validate(merged)
    if errors:
        raise ValueError("Merge requires reconciliation; no edits applied:\n"+"\n".join(errors))
    return merged

def merge_plan(data,retire,keep,reason,evidence,reviewer):
    new=merge_person(data,retire,keep,reason,evidence,reviewer)
    return {"format":"genealogy-merge-v1","base":fingerprint(data),"retire":retire,"keep":keep,
            "reason":reason,"sources":evidence,"reviewer":reviewer,
            "affected":{k:[r["id"] for r in data[k] if r not in new[k]] for k in KINDS}}

def apply_merge(path,plan):
    if plan.get("format")!="genealogy-merge-v1": raise ValueError("Unknown merge plan")
    with edit(path,operation="identity_merge") as data:
        if fingerprint(data)!=plan.get("base"): raise ValueError("Dataset changed; regenerate merge plan")
        new=merge_person(data,plan["retire"],plan["keep"],plan["reason"],plan["sources"],plan["reviewer"])
        data.clear(); data.update(new)
    return plan["keep"]
