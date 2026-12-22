"""Additional research-workspace CLI commands."""
from pathlib import Path
import json
from .model import load,validate
from .workspace import ingest_source,audit_originals,make_backup,verify_backup,restore_backup,filehash,fingerprint
from .records import edit_records,merge_plan,apply_merge
from .branches import ancestry
from .coordination import branch_audit,remap_branch,evidence_report,common_ancestors
from .manual import prepare as prepare_manual, transition as transition_manual
from .agent_workflow import dispatch,proposal_template,review,apply_reviewed,run_adapter,automate_cycle

COMMANDS={"run-cycle","prepare-manual","record-manual","edit-records","record-hash","ingest-source","audit-originals","backup","verify-backup","restore-backup","export-original",
          "evidence-report","common-ancestors","branch-audit","remap-branch","merge-plan","merge-apply",
          "dispatch","proposal-template","review-proposal","apply-proposal","run-adapter"}

def add_parsers(sp):
    p=sp.add_parser("run-cycle");p.add_argument("data");p.add_argument("question");p.add_argument("--scope",required=True);p.add_argument("--config",required=True);p.add_argument("-o","--output",required=True);p.add_argument("--acknowledge-private-data",action="store_true");p.add_argument("--apply",action="store_true")
    p=sp.add_parser("prepare-manual");p.add_argument("data");p.add_argument("question");p.add_argument("metadata")
    p=sp.add_parser("record-manual");p.add_argument("data");p.add_argument("question");p.add_argument("request");p.add_argument("state");p.add_argument("--evidence",required=True)
    p=sp.add_parser("edit-records");p.add_argument("data");p.add_argument("changes")
    p=sp.add_parser("record-hash");p.add_argument("data");p.add_argument("collection");p.add_argument("id")
    p=sp.add_parser("ingest-source");p.add_argument("data");p.add_argument("metadata");p.add_argument("--original")
    p=sp.add_parser("audit-originals");p.add_argument("data")
    p=sp.add_parser("backup");p.add_argument("data");p.add_argument("output")
    p=sp.add_parser("verify-backup");p.add_argument("input")
    p=sp.add_parser("restore-backup");p.add_argument("input");p.add_argument("destination")
    p=sp.add_parser("export-original");p.add_argument("data");p.add_argument("output")
    for cmd in ("evidence-report","branch-audit"):
        p=sp.add_parser(cmd);p.add_argument("data");p.add_argument("-o","--output")
        if cmd=="branch-audit":p.add_argument("--include-probable",action="store_true")
    p=sp.add_parser("common-ancestors");p.add_argument("data");p.add_argument("first");p.add_argument("second");p.add_argument("--include-probable",action="store_true");p.add_argument("--depth",type=int);p.add_argument("-o","--output")
    p=sp.add_parser("remap-branch");p.add_argument("data");p.add_argument("question");p.add_argument("new_branch");p.add_argument("--old");p.add_argument("--reason",required=True);p.add_argument("--include-probable",action="store_true")
    p=sp.add_parser("merge-plan");p.add_argument("data");p.add_argument("retire");p.add_argument("keep");p.add_argument("--reason",required=True);p.add_argument("--source",action="append",required=True);p.add_argument("--reviewer",required=True);p.add_argument("-o","--output",required=True)
    p=sp.add_parser("merge-apply");p.add_argument("data");p.add_argument("plan")
    p=sp.add_parser("dispatch");p.add_argument("data");p.add_argument("question");p.add_argument("--owner",required=True);p.add_argument("--scope",required=True);p.add_argument("-o","--output",required=True)
    p=sp.add_parser("proposal-template");p.add_argument("packet");p.add_argument("-o","--output",required=True)
    p=sp.add_parser("review-proposal");p.add_argument("packet");p.add_argument("proposal");p.add_argument("--reviewer",required=True);p.add_argument("--decision",choices=["accept","revise","reject"],required=True);p.add_argument("--reason",required=True);p.add_argument("-o","--output",required=True)
    p=sp.add_parser("apply-proposal");p.add_argument("data");p.add_argument("packet");p.add_argument("proposal");p.add_argument("review")
    p=sp.add_parser("run-adapter");p.add_argument("packet");p.add_argument("-o","--output",required=True);p.add_argument("--acknowledge-private-data",action="store_true");p.add_argument("--timeout",type=int,default=300);p.add_argument("command",nargs="+")

def print_json(obj,output=None):
    text=json.dumps(obj,ensure_ascii=False,indent=2)+"\n"
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("x",encoding="utf-8") as f:f.write(text)
    else: print(text,end="")

def run(args):
    cmd=args.cmd
    if cmd=="run-cycle":print_json(automate_cycle(args.data,args.question,load(args.scope),load(args.config),args.output,args.acknowledge_private_data,args.apply))
    elif cmd=="prepare-manual":print(prepare_manual(args.data,args.question,load(args.metadata)))
    elif cmd=="record-manual":transition_manual(args.data,args.question,args.request,args.state,args.evidence)
    elif cmd=="edit-records": print_json(edit_records(args.data,load(args.changes)))
    elif cmd=="record-hash":
        d=load(args.data); print(next(fingerprint(r) for r in d[args.collection] if r["id"]==args.id))
    elif cmd=="ingest-source": print(ingest_source(args.data,load(args.metadata),args.original))
    elif cmd=="audit-originals":
        report=audit_originals(args.data);print_json(report);return int(bool(report["errors"]))
    elif cmd=="backup": print_json(make_backup(args.data,args.output))
    elif cmd=="verify-backup": print_json(verify_backup(args.input))
    elif cmd=="restore-backup": print(restore_backup(args.input,args.destination))
    elif cmd=="export-original":
        from shutil import copyfileobj
        p=Path(args.data);d=load(p);original=p.with_name(p.stem+".original.ged")
        expected=d.get("import_original",{}).get("sha256")
        if expected and filehash(original)!=expected: raise ValueError("Original GEDCOM checksum mismatch")
        with original.open("rb") as src,Path(args.output).open("xb") as out:copyfileobj(src,out)
        print("Preserved original exported; not a new export of current relationships.")
    elif cmd in {"evidence-report","branch-audit","common-ancestors","merge-plan"}:
        d=load(args.data);errors=validate(d)
        if errors: raise ValueError("\n".join(errors))
        if cmd=="evidence-report": result=evidence_report(d)
        elif cmd=="branch-audit": result=branch_audit(d,ancestry(d,include_probable=args.include_probable))
        elif cmd=="common-ancestors":result=common_ancestors(d,args.first,args.second,args.include_probable,args.depth)
        else:result=merge_plan(d,args.retire,args.keep,args.reason,args.source,args.reviewer)
        print_json(result,args.output)
    elif cmd=="remap-branch": remap_branch(args.data,args.question,args.new_branch,args.old,args.reason,args.include_probable)
    elif cmd=="merge-apply": print(apply_merge(args.data,load(args.plan)))
    elif cmd=="dispatch":
        # Confirm no accidental overwrite before claiming.
        if Path(args.output).exists():raise ValueError("Packet output already exists")
        print_json(dispatch(args.data,args.question,args.owner,load(args.scope)),args.output)
    elif cmd=="proposal-template":print_json(proposal_template(load(args.packet)),args.output)
    elif cmd=="review-proposal":print_json(review(load(args.packet),load(args.proposal),args.reviewer,args.decision,args.reason),args.output)
    elif cmd=="apply-proposal":print(apply_reviewed(args.data,load(args.packet),load(args.proposal),load(args.review)))
    elif cmd=="run-adapter":
        if Path(args.output).exists():raise ValueError("Proposal output already exists")
        print_json(run_adapter(load(args.packet),args.command,args.acknowledge_private_data,args.timeout),args.output)
    return 0
