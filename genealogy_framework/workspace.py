"""Private source vault, integrity checks, provenance and portable backups."""
from __future__ import annotations
import io
import json
import hashlib
import os
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
from .model import edit, load, validate, save, digest, KINDS, index, next_id, EVIDENCE_TYPES

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def filehash(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def private_vault(data_path):
    p=Path(data_path).resolve()
    # Dataset-specific vault avoids collision between adjacent independent projects.
    return p.parent/(p.stem+".originals")

def ingest_source(data_path, metadata, original=None):
    """Deduplicate bytes, not interpretation or independent source identity."""
    if not isinstance(metadata,dict) or metadata.get("kind") not in EVIDENCE_TYPES or not isinstance(metadata.get("title"),str) or not metadata["title"].strip():
        raise ValueError("Source metadata requires a title and recognized kind")
    if set(metadata)&{"id","sha256","object","size"}:
        raise ValueError("Managed source fields are assigned by the tool")
    metadata=dict(metadata)
    with edit(data_path,operation="ingest_source") as data:
        if original:
            file=Path(original)
            if not file.is_file():
                raise ValueError("Original must be a readable regular file")
            h=filehash(file); vault=private_vault(data_path)
            vault.mkdir(parents=True,exist_ok=True)
            blob=vault/h
            if blob.exists():
                if blob.is_symlink() or filehash(blob)!=h:
                    raise ValueError("Integrity error: stored original differs from address")
            else:
                fd,tmp=tempfile.mkstemp(prefix=".incoming-",dir=vault)
                os.close(fd)
                try:
                    shutil.copyfile(file,tmp)
                    if filehash(tmp)!=h:
                        raise ValueError("Original changed during copy")
                    os.replace(tmp,blob)
                finally:
                    Path(tmp).unlink(missing_ok=True)
            metadata.update(sha256=h,object=h,size=blob.stat().st_size,original_filename=file.name)
        # Repeated catalogue entries with same precise locator and artifact are blocked.
        signature=lambda s: (s.get("kind"),s.get("archive"),s.get("reference"),s.get("locator"),s.get("sha256"),s.get("title"))
        for old in data["sources"]:
            if signature(old)==signature(metadata):
                return old["id"]
        metadata["id"]=next_id(data,"S")
        data["sources"].append(metadata)
        return metadata["id"]

def audit_originals(data_path):
    data=load(data_path)
    vault=private_vault(data_path)
    referenced={s["object"] for s in data["sources"] if s.get("object")}
    errors=[]
    for s in data["sources"]:
        name=s.get("object")
        if not name: continue
        if name!=s.get("sha256") or not isinstance(name,str) or len(name)!=64 or any(c not in "0123456789abcdef" for c in name):
            errors.append(f"{s['id']}: invalid managed original reference")
            continue
        blob=vault/name
        if not blob.is_file() or blob.is_symlink():
            errors.append(f"{s['id']}: missing original")
        elif filehash(blob)!=name or blob.stat().st_size!=s.get("size"):
            errors.append(f"{s['id']}: original checksum or size mismatch")
    present={p.name for p in vault.iterdir()} if vault.exists() else set()
    return {"errors":errors,"referenced_objects":len(referenced),"unreferenced_objects":sorted(present-referenced)}

def make_backup(data_path, output):
    """Create a self-contained, private ZIP; never overwrite existing backups."""
    p=Path(data_path); dest=Path(output)
    if dest.exists():
        raise ValueError("Backup destination already exists")
    data=load(p)
    errors=validate(data)
    if errors: raise ValueError("\n".join(errors))
    report=audit_originals(p)
    if report["errors"]: raise ValueError("\n".join(report["errors"]))
    members={"dataset.json":p}
    original=p.with_name(p.stem+".original.ged")
    if original.is_file():
        expected=data.get("import_original",{}).get("sha256")
        if expected and filehash(original)!=expected: raise ValueError("Original GEDCOM checksum mismatch")
        members["import/original.ged"]=original
    elif data.get("import_original"): raise ValueError("Missing original GEDCOM")
    for s in data["sources"]:
        if s.get("object"): members["originals/"+s["object"]]=private_vault(p)/s["object"]
    hashes={name:filehash(path) for name,path in members.items()}
    manifest={"format":"genealogy-framework-backup-v1","created":datetime.now(timezone.utc).isoformat(),"sha256":hashes}
    dest.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".backup-",dir=dest.parent); os.close(fd)
    try:
        with zipfile.ZipFile(tmp,"w",compression=zipfile.ZIP_DEFLATED) as z:
            for name,path in sorted(members.items()): z.write(path,name)
            z.writestr("manifest.json",json.dumps(manifest,indent=2))
        verify_backup(tmp)
        if dest.exists(): raise ValueError("Backup destination already exists")
        os.replace(tmp,dest)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return manifest

def verify_backup(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(set(names))!=len(names) or "manifest.json" not in names:
            raise ValueError("Duplicate members or missing manifest")
        for info in z.infolist():
            pp=PurePosixPath(info.filename)
            if pp.is_absolute() or ".." in pp.parts or "\\" in info.filename or info.is_dir() or stat.S_ISLNK(info.external_attr>>16):
                raise ValueError("Unsafe ZIP member")
        manifest=json.loads(z.read("manifest.json"))
        if manifest.get("format")!="genealogy-framework-backup-v1":
            raise ValueError("Unknown backup format")
        checks=manifest.get("sha256",{})
        if "dataset.json" not in checks or set(names)!=(set(checks)|{"manifest.json"}):
            raise ValueError("Backup manifest does not cover every member")
        for name,expected in checks.items():
            if name!="dataset.json" and name!="import/original.ged" and not (name.startswith("originals/") and name.split("/")[-1]==expected):
                raise ValueError("Unexpected archive path")
            h=hashlib.sha256()
            with z.open(name) as f:
                for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
            if h.hexdigest()!=expected:
                raise ValueError("Checksum mismatch: "+name)
        d=json.loads(z.read("dataset.json"))
        errors=validate(d)
        if errors: raise ValueError("\n".join(errors))
        if d.get("import_original") and checks.get("import/original.ged")!=d["import_original"].get("sha256"):
            raise ValueError("Missing or altered original GEDCOM")
        for s in d["sources"]:
            if s.get("object") and checks.get("originals/"+s["object"])!=s.get("sha256"):
                raise ValueError("Missing or incorrect original in archive: "+s["id"])
    return manifest

def restore_backup(path,destination):
    """Restore only to a new directory, with all members verified first."""
    verify_backup(path); dest=Path(destination)
    if dest.exists(): raise ValueError("Restore destination must be new")
    dest.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".restore-",dir=dest.parent))
    try:
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if name=="manifest.json": continue
                target=stage/("project.json" if name=="dataset.json" else "project.original.ged" if name=="import/original.ged" else "project.originals/"+name.split("/")[-1])
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(name) as src,target.open("wb") as out: shutil.copyfileobj(src,out)
        if audit_originals(stage/"project.json")["errors"]: raise ValueError("Restored originals failed audit")
        if dest.exists(): raise ValueError("Restore destination must be new")
        stage.rename(dest)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return dest/"project.json"
