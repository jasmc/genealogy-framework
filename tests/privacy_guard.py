"""Reject unexpected dataset/media additions in this generic repository."""
import subprocess
from pathlib import PurePosixPath
allowed={"examples/synthetic.json","schemas/project.schema.json","genealogy_framework/assets/explorer.html","examples/explorer.html"}
tracked=subprocess.check_output(["git","ls-files","-z"],text=True).split("\0")
for name in filter(None,tracked):
    p=PurePosixPath(name)
    if p.suffix.lower() in {".html",".json",".ged",".gedcom",".csv",".zip",".pdf",".jpg",".png",".sqlite",".db",".heic",".docx"} and name not in allowed:
        raise SystemExit("Unexpected data/media file: "+name)
    if p.parts[0] in {"private","data","private_projects","exports"}:
        raise SystemExit("Private project path: "+name)
print("Tracked path privacy audit passed. Content review is still required.")
