"""Canonical JSON data and validation. No inference silently changes a claim."""
from __future__ import annotations
import json
import hashlib
import os
import re
import tempfile
from pathlib import Path
from contextlib import contextmanager
from datetime import date, datetime, timezone
from copy import deepcopy

KINDS = ("people", "relationships", "events", "sources", "assertions", "questions", "activities")
STATUS = {"documented", "probable", "unresolved", "excluded"}
TASK_STATUS = {"open", "in_progress", "paused", "awaiting_document", "awaiting_information", "completed"}
EVIDENCE_TYPES = {"original", "image", "transcription", "index", "catalogue", "inherited_tree", "testimony", "secondary"}
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")

def blank(title="Untitled genealogy"):
    return {"schema_version": 1, "title": title, "root": None, "branch_interval": 3,
            **{key: [] for key in KINDS}}

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(path, data, expected=None):
    """Atomic replacement. Writers using edit() also hold the common lock."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if expected is not None and (not p.exists() or digest(p) != expected):
        raise ValueError("Dataset changed; reload and reconcile before saving.")
    fd, temp = tempfile.mkstemp(prefix=".genealogy-", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, p)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

@contextmanager
def edit(path, operation="edit"):
    """Exclusive cooperative lock. Do not remove a stale lock until verified."""
    lock = Path(str(path) + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as e:
        raise ValueError("Dataset locked by another writer; retry after reconciliation.") from e
    try:
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        version = digest(path)
        data = load(path)
        before = deepcopy(data)
        yield data
        for key in ("activities","revision_history","identity_history","branch_history"):
            if data.get(key,[])[:len(before.get(key,[]))] != before.get(key,[]):
                raise ValueError("Historical records are append-only: "+key)
        if data != before:
            def snapshot(value):
                return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            journal=data.setdefault("revision_history",[])
            delta=[]
            for kind in KINDS:
                old={x["id"]:x for x in before[kind]}; new={x["id"]:x for x in data[kind]}
                for ident in sorted(old.keys()|new.keys()):
                    if old.get(ident)!=new.get(ident):
                        delta.append({"collection":kind,"id":ident,"before":old.get(ident),
                                      "after_sha256":snapshot(new[ident]) if ident in new else None})
            journal.append({"revision":len(journal)+1,"at":datetime.now(timezone.utc).isoformat(),
                            "operation":operation,"previous_file_sha256":version,"changes":delta,
                            "previous_state_sha256":snapshot(before),
                            "state_sha256":snapshot({k:v for k,v in data.items() if k!="revision_history"})})
        errors = validate(data)
        if errors:
            raise ValueError("\n".join(errors))
        if data != before:
            save(path, data, expected=version)
    finally:
        lock.unlink(missing_ok=True)

def index(data, kind):
    return {x["id"]: x for x in data[kind]}

def next_id(data, prefix):
    taken = {x["id"] for k in KINDS for x in data[k]} | set(data.get("retired_ids", []))
    n = 1
    while f"{prefix}{n:06d}" in taken:
        n += 1
    return f"{prefix}{n:06d}"

def status_of(rel, assertions):
    return assertions.get(rel.get("assertion"), {}).get("status", "unresolved")

def _validate(data):
    """Structural validation; never a certification of historical accuracy."""
    errors = []
    def err(message):
        errors.append(message)
    if not isinstance(data, dict):
        return ["dataset must be an object"]
    if data.get("schema_version") != 1:
        err("unsupported schema_version")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        err("title required")
    interval = data.get("branch_interval")
    if type(interval) is not int or interval < 1:
        err("branch_interval must be a positive integer")
    seen = set()
    for k in KINDS:
        if not isinstance(data.get(k), list):
            err(f"{k} must be a list")
            continue
        for item in data[k]:
            if not isinstance(item, dict):
                err(f"{k}: record must be object")
                continue
            ident = item.get("id")
            if not isinstance(ident, str) or not ID_RE.fullmatch(ident):
                err(f"{k}: invalid identifier {ident!r}")
            elif ident in seen:
                err(f"duplicate identifier {ident}")
            else:
                seen.add(ident)
    retired = data.get("retired_ids", [])
    if not isinstance(retired, list) or not all(isinstance(x, str) and ID_RE.fullmatch(x) for x in retired):
        err("retired_ids must contain valid identifiers")
    elif seen.intersection(retired) or len(set(retired)) != len(retired):
        err("retired IDs must not be duplicated or reused")
    if errors:
        return errors
    ix = {k: index(data, k) for k in KINDS}
    people, assertions, sources = (ix[k] for k in ("people","assertions","sources"))
    if data.get("root") is not None and data["root"] not in people:
        err("root does not reference a person")
    for p in people.values():
        if not isinstance(p.get("name"), str) or not p["name"].strip():
            err(f"{p['id']}: name required")
        if not isinstance(p.get("aliases", []), list) or not all(isinstance(a, str) for a in p.get("aliases", [])):
            err(f"{p['id']}: aliases must be strings")
        if not isinstance(p.get("biography", ""), str):
            err(f"{p['id']}: biography must be text")
    for s in sources.values():
        if s.get("kind") not in EVIDENCE_TYPES or not isinstance(s.get("title"),str) or not s["title"].strip():
            err(f"{s['id']}: source title and recognized kind required")
        h = s.get("sha256")
        if h and not re.fullmatch(r"[a-fA-F0-9]{64}", str(h)):
            err(f"{s['id']}: invalid SHA-256")
        if s.get("object") and (s["object"]!=h or type(s.get("size")) is not int or s["size"]<0 or h!=h.lower()):
            err(f"{s['id']}: inconsistent managed original metadata")
    for a in assertions.values():
        ident = a["id"]
        if a.get("status") not in STATUS:
            err(f"{ident}: invalid evidence status")
        subject = a.get("subject")
        if not isinstance(subject, str) or subject not in seen:
            err(f"{ident}: unknown assertion subject")
        if not a.get("predicate") or "value" not in a:
            err(f"{ident}: predicate and value required")
        if not isinstance(a.get("reason", ""), str) or not a.get("reason", "").strip():
            err(f"{ident}: explicit evidence justification required")
        evidence = a.get("evidence")
        if not isinstance(evidence, list):
            err(f"{ident}: evidence must be a list")
            continue
        support = False
        for e in evidence:
            if not isinstance(e, dict) or e.get("source") not in sources or e.get("role") not in {"supports", "contradicts", "mentions"}:
                err(f"{ident}: invalid evidence reference")
                continue
            support |= e["role"] == "supports"
        if a.get("status") in {"documented", "probable"} and not support:
            err(f"{ident}: accepted/probable claim needs supporting evidence")
        if a.get("status") == "excluded" and not any(isinstance(e, dict) and e.get("role") == "contradicts" for e in evidence):
            err(f"{ident}: excluded claim needs contradicting evidence")
    edges = {}
    relkeys = set()
    for r in ix["relationships"].values():
        ident = r["id"]
        u, v, k = r.get("from"), r.get("to"), r.get("kind")
        if u not in people or v not in people or u == v:
            err(f"{ident}: invalid relationship endpoints")
            continue
        if k not in {"parent", "partner"}:
            err(f"{ident}: kind must be parent or partner")
            continue
        if k == "parent" and r.get("parentage") not in {"biological", "adoptive", "step", "unknown"}:
            err(f"{ident}: specify parentage")
        key = (k, u, v, r.get("parentage")) if k == "parent" else (k, *sorted((u,v)))
        if key in relkeys:
            err(f"{ident}: duplicate relationship")
        relkeys.add(key)
        a = assertions.get(r.get("assertion"), {})
        if a.get("subject") != ident or a.get("predicate") != k or a.get("value") != v:
            err(f"{ident}: missing or mismatched relationship assertion")
        if k == "parent" and status_of(r, assertions) in {"documented", "probable"}:
            edges.setdefault(u, []).append(v)
    # Iterative directed graph traversal avoids recursion limits.
    color = {}
    for start in people:
        if color.get(start):
            continue
        stack = [(start, False)]
        while stack:
            node, exit_node = stack.pop()
            if exit_node:
                color[node] = 2
                continue
            if color.get(node) == 1:
                err(f"ancestral cycle involving {node}")
                continue
            if color.get(node) == 2:
                continue
            color[node] = 1
            stack.append((node, True))
            stack.extend((parent, False) for parent in edges.get(node, []))
    for ev in ix["events"].values():
        if ev.get("person") not in people or not ev.get("kind"):
            err(f"{ev['id']}: invalid event person or kind")
        participants=ev.get("participants",[])
        if not isinstance(participants,list) or any(p not in people for p in participants):
            err(f"{ev['id']}: unknown event participant")
        for field in ("date","place","detail"):
            if field in ev and not isinstance(ev[field], str):
                err(f"{ev['id']}: {field} must preserve literal text")
        a = assertions.get(ev.get("assertion"), {})
        if a.get("subject") != ev["id"] or a.get("predicate") != ev.get("kind"):
            err(f"{ev['id']}: missing matching event assertion")
    for q in ix["questions"].values():
        if q.get("state") not in TASK_STATUS or not all(isinstance(q.get(k),str) and q[k].strip() for k in ("question","next_step")):
            err(f"{q['id']}: invalid research question")
        if not isinstance(q.get("people",[]),list): err(f"{q['id']}: people must be an array")
        for p in q.get("people", []):
            if p not in people:
                err(f"{q['id']}: unknown person {p}")
        if q.get("state") == "in_progress" and not q.get("owner"):
            err(f"{q['id']}: active question needs assignee")
    for a in ix["activities"].values():
        if a.get("question") not in ix["questions"] or not all(a.get(f) for f in ("date","coverage","method","result","next_step")):
            err(f"{a['id']}: incomplete research activity")
    return list(dict.fromkeys(errors))

def warnings(data):
    """Conservative warnings only; ambiguous date expressions are preserved."""
    out = []
    by_person = {}
    assertions = index(data, "assertions")
    for ev in data["events"]:
        if assertions.get(ev.get("assertion"), {}).get("status") != "documented":
            continue
        d = ev.get("date","")
        # Only exact ISO dates are compared; don't guess dates from words.
        try:
            d = date.fromisoformat(d)
        except (TypeError, ValueError):
            continue
        by_person.setdefault(ev["person"], {}).setdefault(ev["kind"], []).append(d)
    for p, events in by_person.items():
        births = events.get("birth", [])
        deaths = events.get("death", [])
        if len(set(births)) > 1 or len(set(deaths)) > 1:
            out.append(f"{p}: conflicting documented dates; review sources")
        if births and deaths and max(births) > min(deaths):
            out.append(f"{p}: birth after death")
    for r in data["relationships"]:
        if r["kind"] == "parent" and status_of(r, assertions) == "documented":
            c = by_person.get(r["from"],{}).get("birth",[])
            p = by_person.get(r["to"],{}).get("birth",[])
            if c and p and max(p) >= min(c):
                out.append(f"{r['id']}: parent born on/after child")
    return out

def validate(data):
    """Return structural diagnostics, including malformed types, instead of crashing."""
    try:
        errors=_validate(data)
        if errors: return errors
        for key in ("revision_history","identity_history","branch_history"):
            if key in data and (not isinstance(data[key],list) or not all(isinstance(x,dict) for x in data[key])):
                errors.append(key+" must be a list of records")
        for i, rev in enumerate(data.get("revision_history",[]),1):
            if rev.get("revision")!=i or not rev.get("operation") or not rev.get("at"):
                errors.append("Invalid revision history sequence")
            for key in ("previous_file_sha256","previous_state_sha256","state_sha256"):
                if not isinstance(rev.get(key),str) or not re.fullmatch(r"[a-f0-9]{64}",rev[key]):
                    errors.append("Invalid revision digest")
        for q in data["questions"]:
            if not isinstance(q.get("manual_requests",[]),list):
                errors.append(q["id"]+": invalid manual requests"); continue
            for m in q.get("manual_requests",[]):
                if not isinstance(m,dict) or not all(isinstance(m.get(k),str) and m[k].strip() for k in ("id","archive","reference","recipient","objective","action","state")):
                    errors.append(q["id"]+": invalid manual request")
                elif m["state"] not in {"prepared","sent","awaiting_response","received","closed","cancelled"}:
                    errors.append(q["id"]+": invalid manual request state")
        aliases=data.get("identity_aliases",{})
        if not isinstance(aliases,dict):
            errors.append("identity_aliases must be a mapping")
        else:
            people=index(data,"people")
            retired=set(data.get("retired_ids",[]))
            for old,new in aliases.items():
                if old not in retired or new not in people:
                    errors.append("Identity alias must map a retired ID to a current person")
        return errors
    except (TypeError,KeyError,AttributeError,ValueError) as exc:
        return ["Malformed dataset field: "+str(exc)]
