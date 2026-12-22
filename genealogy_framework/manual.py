"""Track human-only archival requests; this module never sends messages."""
from datetime import datetime, timezone
from .model import edit,index
from .workspace import fingerprint

STATES={"prepared","sent","awaiting_response","received","closed","cancelled"}

def prepare(path,question,record):
    required=("archive","objective","reference","recipient","action")
    if not isinstance(record,dict) or not all(isinstance(record.get(k),str) and record[k].strip() for k in required):
        raise ValueError("Manual request requires archive, reference, objective, recipient and action")
    if record.get("state") not in (None,"prepared"):
        raise ValueError("New request must be prepared, not marked sent")
    with edit(path,operation="prepare_manual_request") as data:
        q=index(data,"questions")[question]
        key=tuple(record[k].strip().casefold() for k in ("archive","reference","objective"))
        for other in data["questions"]:
            for req in other.get("manual_requests",[]):
                if tuple(req[k].strip().casefold() for k in ("archive","reference","objective"))==key:
                    raise ValueError("Existing manual consultation: "+other["id"]+" / "+req["id"])
        req=dict(record)
        req.update(id="M"+fingerprint({"question":question,"key":key})[:16],state="prepared",
                   history=[{"state":"prepared","at":datetime.now(timezone.utc).isoformat()}])
        q.setdefault("manual_requests",[]).append(req)
        return req["id"]

def transition(path,question,request,state,evidence):
    if state not in STATES or not evidence.strip():raise ValueError("Recognized state and actual action evidence required")
    with edit(path,operation="manual_request_status") as data:
        q=index(data,"questions")[question]
        req=next((x for x in q.get("manual_requests",[]) if x["id"]==request),None)
        if not req:raise ValueError("Unknown manual consultation")
        allowed={"prepared":{"sent","cancelled"},"sent":{"awaiting_response","received","cancelled"},
                 "awaiting_response":{"received","cancelled"},"received":{"closed"},"closed":set(),"cancelled":set()}
        if state not in allowed[req["state"]]:raise ValueError("Invalid manual request transition")
        req["state"]=state
        req["history"].append({"state":state,"at":datetime.now(timezone.utc).isoformat(),"evidence":evidence})
