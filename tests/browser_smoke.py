"""Isolated OFFLINE synthetic explorer test; requires optional Playwright browser."""
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from genealogy_framework.cli import main

def run():
    example=Path(__file__).resolve().parents[1]/"examples"/"synthetic.json"
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"explorer.html"
        assert main(["export-html",str(example),"--include-probable","-o",str(target)])==0
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={"width":1280,"height":920},offline=True)
            errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(target.as_uri())
            assert page.locator("#profile h2").inner_text()=="Example Person 01"
            assert page.locator("#view svg").count()==1
            page.get_by_role("button",name="Traditional",exact=True).click()
            nodes=page.locator("#view svg rect.node")
            expanded=nodes.count()
            assert expanded>1
            nodes.nth(1).click()
            assert page.locator("#profile h2").inner_text()!="Example Person 01"
            page.get_by_role("button",name="Collapse ancestry").click()
            assert nodes.count()<expanded
            page.get_by_role("button",name="Expand all").click()
            assert nodes.count()==expanded
            page.get_by_role("button",name="Branches",exact=True).click()
            assert page.locator("#view .branch").count()==8
            page.get_by_role("button",name="Research",exact=True).click()
            assert page.locator("#view .question").count()==1
            page.get_by_role("button",name="Gaps",exact=True).click()
            assert page.locator("#view .branch").count()>0
            page.get_by_role("button",name="Shared ancestors",exact=True).click()
            assert page.locator("#view .branch").count()>0
            page.get_by_role("button",name="Sources",exact=True).click()
            assert page.locator("#view .event").count()>0
            page.get_by_role("button",name="Chronology",exact=True).click()
            # Each event card also contains citation boxes styled as .event.
            assert page.locator("#view > .event").count()==5
            assert page.locator("#view > .event > .event").count()==5
            page.get_by_role("button",name="Places",exact=True).click()
            assert page.locator("#view h3").count()==3
            page.locator("#search").fill("Example Person 08")
            page.locator("#results button").first.click()
            assert page.locator("#profile h2").inner_text()=="Example Person 08"
            page.locator("#notes").fill("Fictional note")
            notes=Path(tmp)/"test.notes.json";notes.write_text('{"P000008":"Imported fictional note"}')
            page.locator("#importNotes").set_input_files(str(notes))
            page.wait_for_function("document.getElementById('noteStatus').textContent.includes('notes imported')")
            assert "Imported fictional note" in page.locator("#notes").input_value()
            page.get_by_role("button",name="Circles",exact=True).click()
            assert page.locator("#view svg").count()==1
            page.set_viewport_size({"width":390,"height":844})
            assert page.locator("#profile h2").is_visible()
            assert not errors,errors
            browser.close()
    print("Offline explorer interaction smoke test passed")
if __name__=="__main__":run()
