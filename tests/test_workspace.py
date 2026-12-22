import copy
import hashlib
import json
import tempfile
import sys
import unittest
import zipfile
from pathlib import Path
from genealogy_framework.model import load,save,edit,validate,blank
from genealogy_framework.workspace import ingest_source,audit_originals,make_backup,verify_backup,restore_backup,private_vault,fingerprint
from genealogy_framework.records import edit_records,merge_plan,apply_merge
from genealogy_framework.coordination import overlaps,prior_coverage,branch_audit,remap_branch,evidence_report,date_range,common_ancestors
from genealogy_framework.agent_workflow import dispatch,proposal_template,review,apply_reviewed,run_adapter,automate_cycle
from genealogy_framework.manual import prepare,transition
from genealogy_framework.branches import ancestry
from genealogy_framework.gedcom import import_text,export_text
from genealogy_framework.cli import main
from genealogy_framework.research import claim,log

EXAMPLE=Path(__file__).resolve().parents[1]/"examples"/"synthetic.json"
SCOPE={"archive":"Synthetic archive","series":"Invented book","start":1,"end":10,"objective":"Hypothetical parent"}
META={"title":"Fictional page","kind":"image","archive":"Synthetic archive","reference":"Demo A","locator":"page 1"}

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.path=self.base/"project.json"
        save(self.path,load(EXAMPLE))
    def tearDown(self):
        self.temp.cleanup()
    def test_batch_and_revision_history(self):
        record={"id":"Pnew","name":"Fictional newcomer","aliases":[],"biography":""}
        self.assertEqual(edit_records(self.path,[{"collection":"people","op":"add","record":record}]),["Pnew"])
        d=load(self.path)
        self.assertEqual(d["revision_history"][0]["operation"],"record_batch")
        before=fingerprint(record)
        record["name"]="Corrected fictional name"
        edit_records(self.path,[{"collection":"people","op":"replace","record":record,"expected":before}])
        d=load(self.path)
        self.assertEqual(d["revision_history"][-1]["changes"][0]["before"]["name"],"Fictional newcomer")
        with self.assertRaises(ValueError):
            edit_records(self.path,[{"collection":"people","op":"replace","record":record,"expected":before}])
    def test_batch_atomic_invalid_reference(self):
        original=self.path.read_bytes()
        with self.assertRaises(ValueError):
            edit_records(self.path,[{"op":"add","collection":"people","record":{"name":"Synthetic"}},{"op":"add","collection":"relationships","record":{"id":"Rmissing","from":"Pno","to":"P000001","kind":"parent"}}])
        self.assertEqual(self.path.read_bytes(),original)
    def test_append_activity_guard(self):
        claim(self.path,"Q000001","investigator","demo scope")
        log(self.path,"Q000001","investigator","pages 1–2","read","Not found","resume 3","paused")
        with self.assertRaises(ValueError):
            with edit(self.path) as d:d["activities"][0]["result"]="Altered"
    def test_ingest_deduplicates_bytes(self):
        original=self.base/"invented.txt";original.write_bytes(b"synthetic document")
        first=ingest_source(self.path,META,original)
        second=ingest_source(self.path,META,original)
        self.assertEqual(first,second)
        other=ingest_source(self.path,{**META,"title":"Other catalogue view"},original)
        self.assertNotEqual(first,other)
        self.assertEqual(audit_originals(self.path)["referenced_objects"],1)
        self.assertEqual(len(list(private_vault(self.path).iterdir())),1)
        self.assertEqual(original.read_bytes(),b"synthetic document")
    def test_tampering_detected(self):
        p=self.base/"demo.txt";p.write_text("invented")
        ingest_source(self.path,META,p)
        next(private_vault(self.path).iterdir()).write_text("changed")
        self.assertTrue(audit_originals(self.path)["errors"])
        with self.assertRaises(ValueError):make_backup(self.path,self.base/"bad.zip")
    def test_backup_restore(self):
        p=self.base/"demo.txt";p.write_text("invented")
        ingest_source(self.path,META,p)
        z=self.base/"backup.zip";make_backup(self.path,z)
        self.assertEqual(verify_backup(z)["format"],"genealogy-framework-backup-v1")
        restored=restore_backup(z,self.base/"restored")
        self.assertEqual(load(restored),load(self.path))
        self.assertFalse(audit_originals(restored)["errors"])
        with self.assertRaises(ValueError):restore_backup(z,self.base/"restored")
    def test_backup_refuses_unsafe_zip(self):
        p=self.base/"malicious.zip"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("../outside","bad");z.writestr("manifest.json","{}")
        with self.assertRaises(ValueError):verify_backup(p)
    def test_scope_overlap(self):
        self.assertTrue(overlaps(SCOPE,{**SCOPE,"start":10,"end":12}))
        self.assertFalse(overlaps(SCOPE,{**SCOPE,"start":11,"end":20}))
        self.assertFalse(overlaps(SCOPE,{**SCOPE,"series":"Other fictional book"}))
        with edit(self.path) as d:d["questions"].append({"id":"Qnew","question":"Synthetic overlap","state":"open","next_step":"Read","people":["P000001"]})
        dispatch(self.path,"Q000001","researcher A",SCOPE)
        with self.assertRaises(ValueError):dispatch(self.path,"Qnew","researcher B",{**SCOPE,"start":9,"end":20})
    def test_reviewed_negative_result(self):
        packet=dispatch(self.path,"Q000001","researcher A",SCOPE)
        proposal=proposal_template(packet)
        proposal["activity"]={"coverage":"pages 1–10","method":"image review","result":"Not located in covered pages","next_step":"resume page 11","state":"paused"}
        approval=review(packet,proposal,"researcher B","accept","Negative search is bounded and documented")
        ident=apply_reviewed(self.path,packet,proposal,approval)
        d=load(self.path)
        self.assertEqual(d["activities"][-1]["id"],ident)
        self.assertEqual(d["questions"][0]["state"],"paused")
        self.assertEqual(len(prior_coverage(d,SCOPE)),1)
        with self.assertRaises(ValueError):apply_reviewed(self.path,packet,proposal,approval)
    def test_independent_review_and_stale_records(self):
        packet=dispatch(self.path,"Q000001","researcher A",SCOPE)
        result=proposal_template(packet)
        result["activity"]={"coverage":"pages 1–10","method":"image","result":"No result","next_step":"continue","state":"completed"}
        with self.assertRaises(ValueError):review(packet,result,"researcher A","accept","same reviewer")
        approval=review(packet,result,"researcher B","accept","Reviewed")
        with edit(self.path) as d:next(x for x in d["people"] if x["id"]=="P000009")["biography"]="Updated separately"
        with self.assertRaises(ValueError):apply_reviewed(self.path,packet,result,approval)
    def test_reviewed_changes_concurrent_unrelated(self):
        packet=dispatch(self.path,"Q000001","researcher A",SCOPE)
        result=proposal_template(packet)
        result["changes"]=[{"op":"add","collection":"people","record":{"id":"Pcandidate","name":"Fictional candidate","biography":""}}]
        result["activity"]={"coverage":"pages 1–10","method":"image","result":"New candidate, unlinked","next_step":"Verify","state":"paused"}
        approval=review(packet,result,"researcher B","accept","Candidate remains unlinked")
        with edit(self.path) as d:d["title"]="Changed unrelated metadata"
        apply_reviewed(self.path,packet,result,approval)
        self.assertIn("Pcandidate",{p["id"] for p in load(self.path)["people"]})
    def test_automated_review_cycle(self):
        scope={**SCOPE,"archive":"Fictional archive"}
        command=[sys.executable,"-m","examples.fictional_adapter"]
        config={"researcher":{"name":"fictional investigator","command":command},"reviewer":{"name":"fictional reviewer","command":command},"timeout":10}
        result=automate_cycle(self.path,"Q000001",scope,config,self.base/"run",acknowledged=True,apply=True)
        self.assertEqual(result["decision"],"accept")
        self.assertTrue(result["applied_activity"])
        self.assertTrue((self.base/"run"/"work.review.json").exists())
        self.assertEqual(load(self.path)["questions"][0]["state"],"paused")
    def test_adapter_requires_acknowledgement(self):
        packet=dispatch(self.path,"Q000001","researcher A",SCOPE)
        with self.assertRaises(ValueError):run_adapter(packet,["not-a-command"])
    def test_change_packet_invalid_hash(self):
        packet=dispatch(self.path,"Q000001","researcher A",SCOPE)
        packet["owner"]="changed"
        with self.assertRaises(ValueError):proposal_template(packet)
    def test_identity_merge_preserves_retired_and_history(self):
        edit_records(self.path,[{"op":"add","collection":"people","record":{"id":"Pcandidate","name":"Fictional variant","biography":"Earlier notes"}}])
        plan=merge_plan(load(self.path),"Pcandidate","P000001","Synthetic confirmed identification",["S000001"],"independent reviewer")
        apply_merge(self.path,plan)
        d=load(self.path)
        self.assertEqual(d["identity_aliases"]["Pcandidate"],"P000001")
        self.assertIn("Earlier notes",d["people"][0]["biography"])
        self.assertEqual(d["identity_history"][-1]["retired_record"]["name"],"Fictional variant")
        with self.assertRaises(ValueError):apply_merge(self.path,plan)
    def test_identity_conflict_refused(self):
        with self.assertRaises(ValueError):merge_plan(load(self.path),"P000002","P000001","Synthetic","S000001".split(),"reviewer")
    def test_branch_reconciliation(self):
        with edit(self.path) as d:d["questions"][0]["branch"]="B:obsolete"
        d=load(self.path);g=ancestry(d);report=branch_audit(d,g)
        self.assertEqual(report[0]["question"],"Q000001")
        remap_branch(self.path,"Q000001",g["branches"][0]["id"],"B:obsolete","Scope changed")
        self.assertFalse(branch_audit(load(self.path),g))
    def test_date_range_no_arbitrary_approximation(self):
        self.assertEqual(date_range("ABT 1900"),(None,None))
        self.assertEqual(str(date_range("BEF 1900")[1]),"1899-12-31")
        self.assertEqual(str(date_range("BET 1900 AND 1910")[0]),"1900-01-01")
    def test_shared_ancestors_and_evidence_report(self):
        d=load(self.path)
        pairs=common_ancestors(d,"P000004","P000007")
        self.assertIn("P000008",{x["person"] for x in pairs})
        self.assertEqual(evidence_report(d)["conditional_relationships"][0]["status"],"probable")
    def test_manual_request_not_sent_automatically(self):
        req=prepare(self.path,"Q000001",{"archive":"Synthetic archive","reference":"Invented book","objective":"Get test record","recipient":"Hypothetical archive desk","action":"Request scan"})
        d=load(self.path);self.assertEqual(d["questions"][0]["manual_requests"][0]["state"],"prepared")
        with self.assertRaises(ValueError):transition(self.path,"Q000001",req,"received","Imaginary response")
        transition(self.path,"Q000001",req,"sent","Explicit test receipt")
        transition(self.path,"Q000001",req,"received","Explicit test response")
        self.assertEqual(load(self.path)["questions"][0]["manual_requests"][0]["state"],"received")
    def test_gedcom_family_event_and_adoptive_round_trip(self):
        text="""0 HEAD
0 @I1@ INDI
1 NAME Fictional /Child/
1 FAMC @F1@
2 PEDI adopted
0 @I2@ INDI
1 NAME Fictional /Parent A/
0 @I3@ INDI
1 NAME Fictional /Parent B/
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
1 MARR
2 DATE 1900
0 TRLR
"""
        data=import_text(text,root_xref="@I1@")
        self.assertEqual(len([r for r in data["relationships"] if r.get("parentage")=="adoptive"]),2)
        self.assertEqual(data["events"][0]["kind"],"marriage")
        export=export_text(data,include_probable=True)
        self.assertIn("2 PEDI adopted",export)
        self.assertIn("1 MARR",export)
        imported=import_text(export,root_xref="@I1@")
        self.assertEqual(validate(imported),[])
        self.assertEqual(set(x["id"] for x in imported["people"]),set(x["id"] for x in data["people"]))
    def test_exact_gedcom_original(self):
        source=self.base/"fictitious.ged";source.write_bytes(b"0 HEAD\r\n0 @I1@ INDI\r\n1 NAME Fictional /Person/\r\n0 TRLR\r\n")
        dest=self.base/"imported.json";out=self.base/"original-copy.ged"
        self.assertEqual(main(["import-gedcom",str(source),str(dest),"--root-xref","@I1@"]),0)
        self.assertEqual(main(["export-original",str(dest),str(out)]),0)
        self.assertEqual(out.read_bytes(),source.read_bytes())
        self.assertEqual(load(dest)["import_original"]["sha256"],hashlib.sha256(source.read_bytes()).hexdigest())

if __name__=="__main__":unittest.main()
