"""Structured scope overlap, branch reconciliation and evidence review."""
from __future__ import annotations
from datetime import datetime, timezone, date
from collections import defaultdict
import re
import calendar
import unicodedata
from .model import edit, index, warnings
from .branches import ancestry
from .workspace import fingerprint

def scope_key(scope):
    if not isinstance(scope,dict): raise ValueError("Scope must be an object")
    for x in ("archive","series","objective"):
        if not isinstance(scope.get(x),str) or not scope[x].strip(): raise ValueError("Scope requires "+x)
    start,end=scope.get("start"),scope.get("end")
    if type(start) is not int or type(end) is not int or start<0 or end<start:
        raise ValueError("Scope needs inclusive nonnegative integer interval")
    return (scope["archive"].strip().casefold(),scope["series"].strip().casefold(),start,end)

def overlaps(first,second):
    a,b=scope_key(first),scope_key(second)
    return a[:2]==b[:2] and max(a[2],b[2])<=min(a[3],b[3])

def active_conflicts(data,scope,question=None):
    scope_key(scope)
    return [q["id"] for q in data["questions"] if q["id"]!=question and q["state"]=="in_progress"
            and q.get("structured_scope") and overlaps(scope,q["structured_scope"])]

def prior_coverage(data,scope):
    return [{"activity":a["id"],"question":a["question"],"coverage":a["coverage"],"result":a["result"],"next_step":a["next_step"]}
            for a in data["activities"] if a.get("structured_scope") and overlaps(scope,a["structured_scope"])]

def branch_audit(data,graph):
    valid={b["id"] for b in graph["branches"]}
    members=defaultdict(set)
    for o in graph["occurrences"]: members[o["person"]].add(o["branch"])
    results=[]
    for q in data["questions"]:
        if q.get("branch") not in valid:
            candidates=set()
            for p in q.get("people",[]): candidates.update(members[p])
            results.append({"question":q["id"],"old_branch":q.get("branch"),"candidate_branches":sorted(candidates),"resolution":"explicit review required"})
    return results

def remap_branch(path,question,new_branch,expected_old,reason,include_probable=False):
    if not reason.strip(): raise ValueError("Reconciliation rationale is required")
    with edit(path,operation="branch_remap") as data:
        graph=ancestry(data,include_probable=include_probable)
        if new_branch not in {b["id"] for b in graph["branches"]}: raise ValueError("Unknown current branch")
        q=index(data,"questions")[question]
        if q.get("branch")!=expected_old: raise ValueError("Question branch changed")
        if q["state"]=="in_progress": raise ValueError("Pause active question before branch remap")
        q["branch"]=new_branch
        data.setdefault("branch_history",[]).append({"question":question,"from":expected_old,"to":new_branch,"reason":reason,
                                                      "at":datetime.now(timezone.utc).isoformat()})

MONTHS={m.upper():i for i,m in enumerate(calendar.month_abbr) if i}
def date_range(literal):
    """Conservative closed bounds, None means open/unknown. No age heuristics."""
    if not isinstance(literal,str): return (None,None)
    s=literal.strip().upper()
    def exact(x):
        try:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}",x): d=date.fromisoformat(x); return d,d
            if re.fullmatch(r"\d{4}",x):
                y=int(x); return date(y,1,1),date(y,12,31)
            m=re.fullmatch(r"(\d{1,2})?\s*([A-Z]{3})\s+(\d{4})",x)
            if m and m[2] in MONTHS:
                y=int(m[3]); mo=MONTHS[m[2]]
                if m[1]: d=date(y,mo,int(m[1])); return d,d
                return date(y,mo,1),date(y,mo,calendar.monthrange(y,mo)[1])
        except ValueError: pass
        return None,None
    m=re.fullmatch(r"(BET) (.+) AND (.+)|(FROM) (.+) TO (.+)",s)
    if m:
        lo,hi=exact(m[2] or m[5])[0],exact(m[3] or m[6])[1]
        return (lo,hi) if lo and hi and lo<=hi else (None,None)
    if s.startswith("BEF "):
        hi=exact(s[4:])[0]
        if hi and hi>date.min: return None,date.fromordinal(hi.toordinal()-1)
    if s.startswith("AFT "):
        lo=exact(s[4:])[1]
        if lo and lo<date.max: return date.fromordinal(lo.toordinal()+1),None
    # ABT, CAL, EST and non-Gregorian expressions lack a justified numerical range.
    return exact(s)

def evidence_report(data):
    claims=defaultdict(list); normalized=defaultdict(list)
    for p in data["people"]:
        name=unicodedata.normalize("NFKD",p["name"].casefold())
        name=" ".join("".join(c for c in name if not unicodedata.combining(c)).split())
        normalized[name].append(p["id"])
    for a in data["assertions"]:
        if a["status"] in {"documented","probable"}:
            claims[(a["subject"],a["predicate"])].append(a)
    report={"potential_duplicate_names":[v for v in normalized.values() if len(v)>1],
            "contradictory_claims":[],"multiple_claim_values":[],"chronology_warnings":warnings(data),
            "conditional_relationships":[],"biological_parent_conflicts":[]}
    for (subject,predicate),vals in claims.items():
        if len({fingerprint(a["value"]) for a in vals})>1:
            report["multiple_claim_values"].append({"subject":subject,"predicate":predicate,"assertions":[a["id"] for a in vals],"note":"May be legitimate multiple values; review individually"})
    for a in data["assertions"]:
        if any(e["role"]=="contradicts" for e in a["evidence"]):
            report["contradictory_claims"].append(a["id"])
    ix=index(data,"assertions"); accepted=defaultdict(list); timeline=defaultdict(dict)
    for r in data["relationships"]:
        status=ix[r["assertion"]]["status"]
        if status!="documented":
            report["conditional_relationships"].append({"id":r["id"],"status":status})
        if r["kind"]=="parent" and r["parentage"]=="biological" and status in {"documented","probable"}:
            accepted[r["from"]].append(r["id"])
    report["biological_parent_conflicts"]=[{"child":k,"relationships":v} for k,v in accepted.items() if len(v)>2]
    for e in data["events"]:
        if ix[e["assertion"]]["status"]=="documented" and e["kind"] in {"birth","death"}:
            timeline[e["person"]].setdefault(e["kind"],[]).append((e["id"],date_range(e.get("date",""))))
    for p,events in timeline.items():
        for birth,(lo,_) in events.get("birth",[]):
            for death,(_,hi) in events.get("death",[]):
                if lo and hi and lo>hi:
                    report["chronology_warnings"].append(f"{p}: nonoverlapping birth/death bounds ({birth}, {death})")
    report["chronology_warnings"]=list(dict.fromkeys(report["chronology_warnings"]))
    return report

def common_ancestors(data,first,second,include_probable=False,max_depth=None):
    a=ancestry(data,root=first,include_probable=include_probable,max_depth=max_depth)
    b=ancestry(data,root=second,include_probable=include_probable,max_depth=max_depth)
    def group(g):
        result=defaultdict(list)
        for o in g["occurrences"]: result[o["person"]].append(o)
        return result
    aa,bb=group(a),group(b)
    result=[]
    for pid in aa.keys() & bb.keys():
        result.append({"person":pid,"first_paths":aa[pid],"second_paths":bb[pid],
                       "minimum_depths":[min(o["generation"] for o in aa[pid]),min(o["generation"] for o in bb[pid])],
                       "has_documented_path_on_both_sides":any(not o["provisional"] for o in aa[pid]) and any(not o["provisional"] for o in bb[pid])})
    return sorted(result,key=lambda x:(sum(x["minimum_depths"]),x["person"]))
