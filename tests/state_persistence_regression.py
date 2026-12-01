from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    page = browser.new_page(viewport={"width": 375, "height": 812})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(Path(__file__).resolve().parents[1].joinpath("index.html").as_uri())
    page.wait_for_load_state("networkidle")
    page.evaluate("localStorage.setItem('wolf_role_hist',JSON.stringify(['守卫','狼人']))")
    page.reload()
    page.locator("#roleSearch").fill("守卫")
    page.locator("#roleSearch").press("Enter")
    page.locator("#wolf_role_histBox [data-clear]").click()
    assert page.locator("#wolf_role_histBox .schist-chip").count() == 0
    page.locator("#undo").click()
    assert page.locator("#wolf_role_histBox .schist-chip").count() > 0
    page.locator("#nav button[data-sec='judge']").click()
    page.locator("#nightPlus").click()
    page.reload()
    assert page.locator("#nightNum").inner_text() == "2"
    assert page.evaluate("curNight") == 2
    page.locator("#nav button[data-sec='board']").click()
    page.reload()
    page.locator("#nav button[data-sec='board']").click()
    page.locator("#boardSeg button[data-v='custom']").click()
    page.locator("#customChips .trole").first.click()
    assert page.locator("#customChips .trole.on").count() == 1
    assert page.locator("#judgeBoard option[value='custom']").count() == 1
    assert not errors, errors
    browser.close()
    print("PASS: state persistence")
