"""Research coordination and auditable, non-overlapping work."""
from datetime import date, datetime, timezone
from .model import edit, index, next_id, TASK_STATUS

def claim(path, question, owner, scope, structured_scope=None):
    if not owner.strip() or not scope.strip():
        raise ValueError("Owner and precise research scope are required")
    with edit(path,operation="claim") as data:
        q = index(data,"questions")[question]
        if q["state"] not in {"open","paused","awaiting_document","awaiting_information"}:
            raise ValueError("Question is active or completed")
        for other in data["questions"]:
            if other["state"] == "in_progress" and other.get("scope","").strip().casefold() == scope.strip().casefold():
                raise ValueError("Identical scope already assigned; reconcile coverage")
        if structured_scope is not None:
            from .coordination import active_conflicts
            conflicts=active_conflicts(data,structured_scope,question)
            if conflicts: raise ValueError("Overlapping active scopes: "+", ".join(conflicts))
            q["structured_scope"]=structured_scope
        else:
            q.pop("structured_scope",None)
        q.update(state="in_progress", owner=owner, scope=scope, updated=date.today().isoformat(),
                 claimed_at=datetime.now(timezone.utc).isoformat())
    return question

def log(path, question, owner, coverage, method, result, next_step, state):
    if state not in TASK_STATUS or state in {"open"}:
        raise ValueError("Invalid next state")
    if not all(x.strip() for x in (owner,coverage,method,result,next_step)):
        raise ValueError("Research log fields must be nonempty")
    with edit(path,operation="research_log") as data:
        q = index(data,"questions")[question]
        if q["state"] != "in_progress" or q.get("owner") != owner:
            raise ValueError("Only the current assignee may record work; claim first")
        ident = next_id(data,"L")
        data["activities"].append({"id":ident,"question":question,"owner":owner,
            "date":date.today().isoformat(),"coverage":coverage,"method":method,
            "result":result,"next_step":next_step,"scope":q.get("scope",""),"structured_scope":q.get("structured_scope"),"branch":q.get("branch")})
        q.update(state=state, next_step=next_step, updated=date.today().isoformat())
    return ident

def recommend(data, graph):
    """Deterministic recommendations, not automatic claims.
    Rank by explicit priority, least recently worked unit, then deepest unit.
    """
    branch_map={b["id"]:b for b in graph["branches"]}
    last={}
    qmap=index(data,"questions")
    for a in data["activities"]:
        q=qmap.get(a["question"],{})
        branch=a.get("branch") or q.get("branch","")
        last[branch]=max(last.get(branch,""),a["date"]+" "+a["id"])
    eligible=[q for q in data["questions"] if q["state"] in {"open","paused"}]
    def order(q):
        b=q.get("branch","")
        return (-(float(q.get("priority",0))>=100),last.get(b,""),-branch_map.get(b,{}).get("generation",0),-float(q.get("priority",0)),q["id"])
    return sorted(eligible,key=order)
