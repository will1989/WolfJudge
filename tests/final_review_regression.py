from pathlib import Path
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parents[1] / "index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    page = browser.new_page(viewport={"width": 375, "height": 812})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(HTML.as_uri())
    page.wait_for_load_state("networkidle")

    # Critical: 带自定义角色刷新不触发 TDZ、后续脚本全部可用
    page.locator("#nav button[data-sec='board']").click()
    page.locator("#boardSeg button[data-v='custom']").click()
    page.locator("#customChips .trole").first.click()
    page.reload()
    page.wait_for_load_state("networkidle")
    assert not errors, errors
    assert page.locator("#judgeBoard option").count() > 0
    assert page.locator("#customChips .trole.on").count() == 1
    page.locator("#nav button[data-sec='sim']").click()
    assert page.locator("#sec-sim").is_visible()
    page.locator("#nav button[data-sec='judge']").click()
    assert page.locator("#sec-judge").is_visible()

    # Important: 搜索历史按文本渲染，不执行 HTML
    page.evaluate("window.__xss=false")
    page.locator("#nav button[data-sec='dic']").click()
    payload = '<img src=x onerror="window.__xss=true">'
    page.locator("#roleSearch").fill(payload)
    page.locator("#roleSearch").press("Enter")
    page.reload()
    page.wait_for_load_state("networkidle")
    assert page.evaluate("window.__xss !== true")
    assert page.locator("#wolf_role_histBox .schist-chip").first.inner_text() == payload

    # Important: 关闭动画期间立即重开不被旧 done() 吞掉
    page.locator("#nav button[data-sec='judge']").click()
    page.locator("#startNight").click()
    page.locator("#exitStep").click()
    page.locator("#startNight").click()
    page.wait_for_timeout(400)
    assert page.locator("#stepOverlay").evaluate("el => el.open") is True
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('stepOverlay').open")

    # Important: 板子页入口选择落盘
    page.locator("#nav button[data-sec='board']").click()
    page.locator("#boardSeg button[data-v='preset']").click()
    page.locator("#boardGrid .go[data-act='judge']").nth(5).click()
    page.reload()
    page.wait_for_load_state("networkidle")
    assert page.locator("#judgeBoard").input_value() == "5"
    assert not errors, errors
    browser.close()
    print("PASS: final review regression suite")
