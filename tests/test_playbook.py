"""Local sanity tests for the portable research playbook; no hosted automation."""
import re
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
HEADER=re.compile(r"\A---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n",re.M)

class PlaybookTests(unittest.TestCase):
    def test_skill_metadata(self):
        files=sorted((ROOT/"skills").glob("*/SKILL.md"))
        self.assertEqual(len(files),13)
        names=set()
        for f in files:
            text=f.read_text(encoding="utf-8")
            m=HEADER.match(text)
            self.assertIsNotNone(m,f)
            name,desc=m.groups()
            self.assertEqual(name,f.parent.name)
            self.assertLessEqual(len(name),64)
            self.assertNotIn(name,names)
            self.assertTrue(desc.strip())
            self.assertLess(len(text.splitlines()),500)
            names.add(name)

    def test_role_prompts(self):
        roles=[f for f in (ROOT/"agents").glob("*.md") if f.name not in {"README.md","ROLES.md"}]
        self.assertEqual(len(roles),9)
        for f in roles:
            self.assertIsNotNone(HEADER.match(f.read_text(encoding="utf-8")),f)

    def test_references_resolve(self):
        for f in ROOT.rglob("*.md"):
            if any(p in {".git","build",".venv","__pycache__"} or p.endswith(".egg-info") for p in f.relative_to(ROOT).parts):
                continue
            for target in re.findall(r"\]\(([^)]+)\)",f.read_text(encoding="utf-8")):
                if target.startswith(("https://","http://","#","mailto:")):
                    continue
                rel=target.split("#")[0]
                self.assertTrue((f.parent/rel).resolve().exists(),f"{f.relative_to(ROOT)} links to missing {target}")

    def test_no_hosted_automation(self):
        self.assertFalse(any((ROOT/".github"/"workflows").glob("*")))

if __name__=="__main__":
    unittest.main()
