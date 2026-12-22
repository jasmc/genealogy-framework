"""End-to-end fictional walkthrough. All artifacts stay in a new private directory."""
from pathlib import Path
import argparse
import sys
import json
from genealogy_framework.model import load,save
from genealogy_framework.workspace import ingest_source,make_backup,verify_backup,restore_backup
from genealogy_framework.agent_workflow import dispatch,proposal_template,review,apply_reviewed
from genealogy_framework.cli import main as cli
from genealogy_framework.coordination import evidence_report

def run(destination):
    directory=Path(destination)
    directory.mkdir(parents=True,exist_ok=False)
    data=directory/"project.json"
    save(data,load(Path(__file__).with_name("synthetic.json")))
    original=directory/"fictional-original.txt"
    original.write_text("Invented demonstration text. No real person or document.",encoding="utf-8")
    source=ingest_source(data,{"title":"Additional synthetic evidence","kind":"transcription","archive":"Fictional archive","reference":"Example volume","locator":"page 1"},original)
    scope={"archive":"Fictional archive","series":"Example volume","start":1,"end":10,"objective":"Evaluate invented candidate"}
    packet=dispatch(data,"Q000001","fictional investigator",scope)
    proposal=proposal_template(packet)
    proposal["changes"]=[{"op":"add","collection":"assertions","record":{"id":"Asynthetic-extra","subject":"P000009","predicate":"research_note","value":"Invented candidate remains unresolved",
        "status":"unresolved","reason":"Synthetic example does not establish a real identity.","evidence":[{"source":source,"role":"mentions","locator":"page 1"}]}}]
    proposal["activity"]={"coverage":"Invented pages 1–10","method":"Synthetic fixture examination","result":"Unresolved candidate; no additional confirmed relationship","next_step":"Compare second invented document","state":"paused"}
    proposal["limitations"]=["This is an entirely fictional workflow demonstration."]
    approval=review(packet,proposal,"fictional independent reviewer","accept","Candidate remains unresolved and coverage is explicit.")
    activity=apply_reviewed(data,packet,proposal,approval)
    for name,obj in [("work.packet.json",packet),("work.proposal.json",proposal),("work.review.json",approval),("evidence-report.json",evidence_report(load(data)))]:
        (directory/name).write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
    assert cli(["export-html",str(data),"--include-probable","-o",str(directory/"explorer.html")])==0
    assert cli(["export-research",str(data),"--include-probable","-o",str(directory/"dossiers")])==0
    archive=directory/"verified.backup.zip"
    make_backup(data,archive);verify_backup(archive)
    restored=restore_backup(archive,directory/"restored")
    assert load(restored)==load(data)
    print("Fictional workflow completed; activity",activity)
    print("Private demonstration output:",directory)
    return 0

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("destination")
    sys.exit(run(parser.parse_args().destination))
