"""Command line interface. Always use an explicit private data path."""
import argparse
import csv
import json
import sys
import shutil
import hashlib
import subprocess
from . import commands
from pathlib import Path
from importlib.resources import files
from .model import blank, load, save, validate, warnings, edit
from .branches import ancestry
from .gedcom import import_text, export_text
from .research import claim, log, recommend
from .dossiers import write_dossiers

def output(path, payload):
    if path:
        p=Path(path)
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(payload,encoding="utf-8")
    else:
        print(payload)

def graph_options(p):
    p.add_argument("--root")
    p.add_argument("--interval",type=int)
    p.add_argument("--depth",type=int)
    p.add_argument("--include-probable",action="store_true")
    p.add_argument("--limit",type=int,default=100000)

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sp=parser.add_subparsers(dest="cmd",required=True)
    p=sp.add_parser("init"); p.add_argument("data"); p.add_argument("--title",default="Untitled genealogy")
    p=sp.add_parser("import-gedcom"); p.add_argument("input"); p.add_argument("data"); p.add_argument("--root-xref"); p.add_argument("--title",default="Imported genealogy")
    p=sp.add_parser("set-root"); p.add_argument("data"); p.add_argument("person")
    p=sp.add_parser("validate"); p.add_argument("data")
    for cmd in ("branches","export-html","export-csv","export-research","next-questions"):
        p=sp.add_parser(cmd); p.add_argument("data"); p.add_argument("-o","--output",required=cmd not in {"branches","next-questions"}); graph_options(p)
    p=sp.add_parser("export-gedcom"); p.add_argument("data"); p.add_argument("-o","--output",required=True); p.add_argument("--include-probable",action="store_true")
    p=sp.add_parser("claim"); p.add_argument("data"); p.add_argument("question"); p.add_argument("--owner",required=True); p.add_argument("--scope",required=True)
    p=sp.add_parser("log"); p.add_argument("data"); p.add_argument("question");
    for key in ("owner","coverage","method","result","next-step","state"):
        p.add_argument("--"+key,required=True)
    commands.add_parsers(sp)
    args=parser.parse_args(argv)
    try:
        if args.cmd in commands.COMMANDS:
            return commands.run(args)
        if args.cmd=="init":
            if Path(args.data).exists():
                raise ValueError("Refusing to overwrite existing dataset")
            save(args.data,blank(args.title))
        elif args.cmd=="import-gedcom":
            target=Path(args.data)
            archive=target.with_name(target.stem+".original.ged")
            if target.exists() or archive.exists():
                raise ValueError("Refusing to overwrite existing dataset or original")
            raw=Path(args.input).read_bytes()
            data=import_text(raw.decode("utf-8-sig"),args.title,args.root_xref)
            data["import_original"]={"sha256":hashlib.sha256(raw).hexdigest(),"size":len(raw)}
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.open("xb") as stream:stream.write(raw)
            save(target,data)
            print("Original preserved:",archive,"; imported assertions remain probable.")
        elif args.cmd=="set-root":
            with edit(args.data) as data:
                data["root"]=args.person
        elif args.cmd=="claim":
            print(claim(args.data,args.question,args.owner,args.scope))
        elif args.cmd=="log":
            print(log(args.data,args.question,args.owner,args.coverage,args.method,args.result,args.next_step,args.state))
        else:
            data=load(args.data)
            errors=validate(data)
            if errors:
                raise ValueError("\n".join(errors))
            if args.cmd=="validate":
                print("Structural validation passed.")
                for warning in warnings(data):
                    print("WARNING:",warning)
                return 0
            if args.cmd=="export-gedcom":
                output(args.output,export_text(data,args.include_probable))
                return 0
            graph=ancestry(data,args.root,args.interval,args.include_probable,args.depth,args.limit)
            if args.cmd=="branches":
                output(args.output,json.dumps(graph,ensure_ascii=False,indent=2))
            elif args.cmd=="export-research":
                write_dossiers(data,graph,args.output)
            elif args.cmd=="next-questions":
                output(args.output,json.dumps(recommend(data,graph),ensure_ascii=False,indent=2))
            elif args.cmd=="export-csv":
                with open(args.output,"w",encoding="utf-8",newline="") as stream:
                    writer=csv.writer(stream)
                    writer.writerow(["occurrence","person","generation","branch","provisional","path"])
                    writer.writerows([[o["id"],o["person"],o["generation"],o["branch"],o["provisional"]," / ".join(o["path"])] for o in graph["occurrences"]])
            elif args.cmd=="export-html":
                # JSON escapes '<' to prevent closing the inert script element.
                payload=json.dumps({"dataset":data,"graph":graph},ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
                html=files("genealogy_framework").joinpath("assets/explorer.html").read_text(encoding="utf-8")
                output(args.output,html.replace("__GENEALOGY_PAYLOAD__",payload,1))
        return 0
    except (OSError,ValueError,TypeError,KeyError,StopIteration,subprocess.SubprocessError) as e:
        print("Error:",e,file=sys.stderr)
        return 1

if __name__=="__main__":
    sys.exit(main())
