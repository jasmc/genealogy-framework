import copy
import json
import re
import tempfile
import unittest
from pathlib import Path
from genealogy_framework.model import blank, load, save, validate, warnings, edit, next_id
from genealogy_framework.branches import ancestry
from genealogy_framework.gedcom import import_text, export_text
from genealogy_framework.research import claim, log, recommend
from genealogy_framework.dossiers import write_dossiers
from genealogy_framework.cli import main

EXAMPLE = Path(__file__).resolve().parents[1]/"examples"/"synthetic.json"
SYNTHETIC_GED = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Example /Child/
1 BIRT
2 DATE ABT 1900
2 PLAC Fictional Place
1 FAMC @F1@
0 @I2@ INDI
1 NAME Example /Parent/
0 @F1@ FAM
1 HUSB @I2@
1 CHIL @I1@
0 TRLR
"""

class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.data=load(EXAMPLE)

    def test_synthetic_valid(self):
        self.assertEqual(validate(self.data),[])

    def test_recursive_three_generations_pedigree_collapse(self):
        g=ancestry(self.data)
        g3=next(x for x in g["generations"] if x["generation"]==3)
        self.assertEqual((g3["positions"],g3["unique_people"]),(8,7))
        branches=[b for b in g["branches"] if b["generation"]==3]
        self.assertEqual(len(branches),7)
        shared=next(b for b in branches if b["person"]=="P000008")
        self.assertEqual(len(shared["occurrences"]),2)
        self.assertEqual(len(g["repeated_ancestors"]["P000008"]),2)
        self.assertEqual(len(g["repeated_ancestors"]["P000015"]),2)

    def test_provisional_opt_in(self):
        confirmed=ancestry(self.data)
        tentative=ancestry(self.data,include_probable=True)
        self.assertNotIn("P000016",{o["person"] for o in confirmed["occurrences"]})
        match=next(o for o in tentative["occurrences"] if o["person"]=="P000016")
        self.assertTrue(match["provisional"])

    def test_branch_root_recenter(self):
        g=ancestry(self.data,root="P000008",interval=1)
        self.assertEqual(g["root"],"P000008")
        self.assertEqual(g["branches"][1]["person"],"P000015")

    def test_missing_ancestors_are_gaps(self):
        g=ancestry(self.data)
        self.assertTrue(g["gaps"])
        self.assertEqual(len(self.data["people"]),16)
        self.assertTrue(all(o["person"] in {p["id"] for p in self.data["people"]} for o in g["occurrences"]))

    def test_limit_errors(self):
        with self.assertRaises(ValueError):
            ancestry(self.data,limit=1)

    def test_depth_limit(self):
        g=ancestry(self.data,max_depth=2)
        self.assertEqual(len(g["occurrences"]),7)
        self.assertEqual(len(g["branches"]),1)

    def test_duplicate_identity_rejected(self):
        self.data["people"].append(copy.deepcopy(self.data["people"][0]))
        self.assertIn("duplicate identifier",str(validate(self.data)))

    def test_retired_identity_rejected(self):
        self.data["retired_ids"]=["P000001"]
        self.assertTrue(validate(self.data))
        self.data["retired_ids"]=["P000017"]
        self.assertEqual(next_id(self.data,"P"),"P000018")

    def test_missing_source_rejected(self):
        self.data["assertions"][0]["evidence"][0]["source"]="Smissing"
        self.assertTrue(validate(self.data))

    def test_mismatched_target_rejected(self):
        self.data["assertions"][0]["value"]="P000003"
        self.assertTrue(validate(self.data))

    def test_unjustified_claim_rejected(self):
        self.data["assertions"][0]["evidence"]=[]
        self.assertTrue(validate(self.data))

    def test_cycle_rejected(self):
        self.data["relationships"].append({"id":"Rcycle","from":"P000008","to":"P000001","kind":"parent","parentage":"biological","assertion":"Acycle"})
        self.data["assertions"].append({"id":"Acycle","subject":"Rcycle","predicate":"parent","value":"P000001","status":"documented","reason":"Synthetic contradiction","evidence":[{"source":"S000001","role":"supports"}]})
        self.assertIn("cycle",str(validate(self.data)))

    def test_unresolved_not_traversed(self):
        self.data["assertions"][0]["status"]="unresolved"
        self.assertNotIn("P000002",{o["person"] for o in ancestry(self.data,include_probable=True)["occurrences"]})

    def test_import_conservative_root_and_dates(self):
        d=import_text(SYNTHETIC_GED,root_xref="@I1@")
        self.assertEqual(validate(d),[])
        self.assertEqual(d["events"][0]["date"],"ABT 1900")
        self.assertEqual(len(ancestry(d)["occurrences"]),1)
        self.assertEqual(len(ancestry(d,include_probable=True)["occurrences"]),2)
        self.assertTrue(all(a["status"]=="probable" for a in d["assertions"]))

    def test_import_no_implicit_root(self):
        self.assertIsNone(import_text(SYNTHETIC_GED)["root"])

    def test_duplicate_gedcom_xrefs_rejected(self):
        with self.assertRaises(ValueError):
            import_text(SYNTHETIC_GED+"0 @I1@ INDI\n1 NAME Duplicate\n")

    def test_gedcom_export_reimport(self):
        d=import_text(SYNTHETIC_GED,root_xref="@I1@")
        exported=export_text(d,include_probable=True)
        self.assertIn("ABT 1900",exported)
        self.assertNotIn("ABT 1900",export_text(d))
        reimport=import_text(exported,root_xref="@I1@")
        self.assertEqual(validate(reimport),[])
        self.assertEqual(len(reimport["people"]),2)
        self.assertEqual(len(ancestry(reimport,include_probable=True)["occurrences"]),2)

    def test_research_lock_and_negative_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project.json"; save(p,self.data)
            claim(p,"Q000001","researcher-a","fictional volume, pages 1-10")
            with self.assertRaises(ValueError):
                claim(p,"Q000001","researcher-b","fictional volume, pages 1-10")
            with self.assertRaises(ValueError):
                log(p,"Q000001","researcher-b","pages 1–10","image","Not found","page 11","paused")
            log(p,"Q000001","researcher-a","pages 1–10","image","Not located in covered pages","resume page 11","paused")
            d=load(p)
            self.assertEqual(d["activities"][0]["next_step"],"resume page 11")
            self.assertEqual(d["questions"][0]["state"],"paused")
            self.assertTrue(recommend(d,ancestry(d)))

    def test_cooperative_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project.json";save(p,self.data)
            with edit(p) as d:
                with self.assertRaises(ValueError):
                    with edit(p):
                        pass
                d["title"]="Changed"
            self.assertEqual(load(p)["title"],"Changed")

    def test_dossier_export_canonical_people(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"dossiers";g=ancestry(self.data)
            write_dossiers(self.data,g,p)
            self.assertEqual(len(list((p/"people").glob("*.md"))),16)
            self.assertEqual(len(list((p/"branches").glob("*/Summary.md"))),8)
            self.assertIn("P000008",(p/"people"/"P000008.md").read_text())
            with self.assertRaises(ValueError):
                write_dossiers(self.data,g,p)

    def test_safe_html_data_escaping(self):
        self.data["people"][0]["biography"]="</script><script>alert('test')</script>"
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"project.json"; h=Path(tmp)/"explorer.html"
            save(p,self.data)
            self.assertEqual(main(["export-html",str(p),"-o",str(h)]),0)
            text=h.read_text()
            self.assertNotIn("</script><script>alert",text)
            payload=re.search(r'<script id="data" type="application/json">(.*?)</script>',text,re.S).group(1)
            self.assertEqual(json.loads(payload)["dataset"]["people"][0]["biography"],self.data["people"][0]["biography"])

    def test_cli_original_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"synthetic.ged";out=Path(tmp)/"project.json"
            src.write_bytes(SYNTHETIC_GED.encode())
            self.assertEqual(main(["import-gedcom",str(src),str(out),"--root-xref","@I1@"]),0)
            self.assertEqual((Path(tmp)/"project.original.ged").read_bytes(),src.read_bytes())
            self.assertEqual(main(["import-gedcom",str(src),str(out)]),1)

    def test_explicit_chronology_warning(self):
        for i,k,date in [(1,"birth","2020-01-01"),(2,"death","2010-01-01")]:
            eid=f"Etest{i}";aid=f"Atest{i}"
            self.data["events"].append({"id":eid,"person":"P000001","kind":k,"date":date,"assertion":aid})
            self.data["assertions"].append({"id":aid,"subject":eid,"predicate":k,"value":{"date":date},"status":"documented","reason":"Synthetic conflict","evidence":[{"source":"S000001","role":"supports"}]})
        self.assertTrue(any("birth after death" in x for x in warnings(self.data)))

if __name__=="__main__":
    unittest.main()
