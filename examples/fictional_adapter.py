"""A deterministic adapter demonstration, not an AI or real archival researcher.

Never use this adapter on an actual dataset. It explicitly requires the synthetic
source marker, and returns a fictional negative result or review.
"""
import json
import sys
from genealogy_framework.agent_workflow import proposal_template

def main():
    request=json.load(sys.stdin)
    packet=request["packet"] if request.get("format")=="genealogy-review-request-v1" else request
    if packet.get("scope",{}).get("archive")!="Fictional archive":
        raise SystemExit("Synthetic adapter may only use the fictional archive")
    if request.get("format")=="genealogy-review-request-v1":
        p=request["proposal"]
        print(json.dumps({"decision":"accept" if not p["changes"] and p["limitations"] else "reject",
                          "rationale":"Fictional demonstration only; no real evidence or genealogy changes."}))
    else:
        p=proposal_template(packet)
        p["activity"]={"coverage":"Invented interval only","method":"Synthetic fixture","result":"No new record in fictional example","next_step":"Choose another fictional interval","state":"paused"}
        p["limitations"]=["No real archive was accessed."]
        print(json.dumps(p))

if __name__=="__main__":main()
