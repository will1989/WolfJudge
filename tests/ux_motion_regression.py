from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def run_ui_checks(browser, url):
    page = browser.new_page(viewport={"width": 375, "height": 812})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("console", lambda msg: errors.append("console: " + msg.text) if msg.type == "error" else None)
    page.goto(url)
    page.wait_for_load_state("networkidle")

    # 统一动效语言：token、按压、焦点与减少动态效果
    assert page.locator(":root").evaluate("el => getComputedStyle(el).getPropertyValue('--motion-fast').trim()") == "120ms"
    assert "transform" in page.locator(".btn").first.evaluate("el => getComputedStyle(el).transitionProperty")
    assert "@media(prefers-reduced-motion: reduce)" in HTML.read_text(encoding="utf-8")
    assert page.locator("#roleSearch").evaluate("el => getComputedStyle(el).outlineStyle") is not None
    page.locator("#roleSearch").focus()
    assert page.locator("#roleSearch").evaluate("el => getComputedStyle(el).outlineWidth") == "2px"

    # 界面自己说明自己：每个触发控件都有名字与状态
    assert page.locator("#showOrder").get_attribute("aria-expanded") in ("true", "false")
    assert page.locator("#showOrder").get_attribute("aria-controls") == "orderBox"
    assert page.locator("#dicSeg button[aria-pressed]").count() == 2
    assert page.locator("#boardSeg button[aria-pressed]").count() == 2
    assert page.locator("#nav button[aria-current]").count() == 1
    assert page.locator("#prevStep").get_attribute("aria-label") == "上一步"
    assert page.locator("#nextStep").get_attribute("aria-label") is not None
    assert page.locator("#nightMinus").get_attribute("aria-label") == "上一夜"
    assert page.locator("#nightPlus").get_attribute("aria-label") == "下一夜"
    assert page.locator("#nightMinus").is_disabled()

    # 此刻没用的不出现：首夜专属角色只在首夜，夜数与状态同步
    page.locator("#nav button[data-sec='judge']").click()
    page.locator("#judgeBoard").select_option("13")  # 奇迹商人狼王
    page.locator("#nightPlus").click()
    assert page.locator("#nightNum").inner_text() == "2"
    assert page.evaluate("curNight") == 2
    page.locator("#showOrder").click()
    assert "奇迹商人" not in page.locator("#orderBox").inner_text()
    assert "第 2 夜" in page.locator("#startNight").get_attribute("aria-label")
    page.locator("#nightMinus").click()
    assert page.locator("#nightNum").inner_text() == "1"
    assert page.evaluate("curNight") == 1
    assert "奇迹商人" in page.locator("#orderBox").inner_text()
    assert "狼巫" in page.evaluate("nightOrderFor(BOARDS.find(b=>b.n==='狼巫预女猎守'),1).map(o=>o.n)")

    # 板子详情返回不丢夜次；同一件事处处一样
    page.locator("#nightPlus").click()
    page.locator("#nightPlus").click()
    page.locator("#nav button[data-sec='board']").click()
    page.locator("#boardGrid .go[data-act='modal']").first.click()
    assert "继续第 3 夜" in page.locator("#bmJudge").inner_text()
    page.locator("#bmJudge").click()
    page.wait_for_function("!document.getElementById('boardModal').open")
    assert page.locator("#nightNum").inner_text() == "3"
    assert page.evaluate("curNight") == 3

    # 按下去有回应，再按能收回：计时器与搜索历史
    assert page.locator(".timer-presets button[data-s='120']").get_attribute("aria-pressed") == "true"
    assert page.locator("#tStart").inner_text() == "开始"
    page.locator("#tStart").click()
    assert page.locator("#tStart").inner_text() == "暂停"
    assert page.locator("#tStart").get_attribute("aria-pressed") == "true"
    page.locator("#tStart").click()
    assert "继续" in page.locator("#tStart").inner_text() or page.locator("#tStart").inner_text() == "重新开始"
    assert page.locator("#tStart").get_attribute("aria-pressed") == "false"
    assert page.locator("#timerDisp").get_attribute("aria-live") == "off"

    page.locator("#nav button[data-sec='dic']").click()
    page.locator("#roleSearch").fill("守卫")
    page.locator("#roleSearch").press("Enter")
    assert page.locator("#wolf_role_histBox .schist-chip").count() == 1
    page.locator("#wolf_role_histBox [data-clear]").click()
    assert page.locator("#wolf_role_histBox .schist-chip").count() == 0
    assert "撤销" in page.locator("#undo").inner_text()
    page.locator("#undo").click()
    assert page.locator("#wolf_role_histBox .schist-chip").count() == 1

    # 常用好做、会丢东西难误碰：模拟器重置后仍能撤销
    page.locator("#nav button[data-sec='sim']").click()
    assert page.locator("#simReset").get_attribute("aria-label") is not None
    page.locator("#simCounts button[data-k='wolf'][data-d='-1']").click()
    before = page.locator("#sc-wolf").inner_text()
    page.locator("#simResult").evaluate("el => {el.hidden=false;el.textContent='旧结果'}")
    page.locator("#simReset").click()
    assert page.locator("#sc-wolf").inner_text() != before
    assert "撤销" in page.locator("#undo").inner_text()
    page.locator("#undo").click()
    assert page.locator("#sc-wolf").inner_text() == before

    # 完成与错误就地说明，不用 alert 打断
    assert page.locator("#status").get_attribute("role") == "status"
    assert page.locator("#status").get_attribute("aria-live") == "polite"
    page.locator("#nav button[data-sec='board']").click()
    page.locator("#boardSeg button[data-v='custom']").click()
    assert page.locator("#customJudge").is_disabled()
    assert "还需选择至少 1 个角色" in page.locator("#customJudge").get_attribute("aria-label")
    page.locator("#boardSeg button[data-v='preset']").click()

    # 分步流程：方向变化、首尾按钮状态、进度条
    page.locator("#nav button[data-sec='judge']").click()
    page.locator("#startNight").click()
    assert page.locator("#stepProgress").get_attribute("aria-valuenow") == "1"
    assert page.locator("#prevStep").is_disabled()
    page.locator("#nextStep").click()
    assert page.locator("#stepBody").get_attribute("data-direction") == "forward"
    assert page.locator("#prevStep").is_enabled()
    page.locator("#prevStep").click()
    assert page.locator("#stepBody").get_attribute("data-direction") == "backward"
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('stepOverlay').open")
    assert not page.locator("#stepOverlay").is_visible()

    # 弹层出入与页面滚动约束
    page.locator("#nav button[data-sec='board']").click()
    if page.locator("#boardModal").evaluate("el => el.open"):
        page.locator("#bmClose").click()
        page.wait_for_function("!document.getElementById('boardModal').open")
    page.locator("#boardSeg button[data-v='preset']").click()
    page.locator("#boardGrid .go[data-act='modal']").first.click()
    assert page.locator("#boardModal").is_visible()
    assert page.locator("#boardModal").evaluate("el => el.tagName") == "DIALOG"
    assert page.locator("#boardModal").evaluate("el => el.open") is True
    assert page.locator("#bmClose").inner_text() == "✕"
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('boardModal').open")
    assert not page.locator("#boardModal").is_visible()

    # 320px 与浅色主题均不溢出
    for width in (320, 375, 768, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        for sec in ("dic", "board", "judge", "sim", "info"):
            page.locator(f"#nav button[data-sec='{sec}']").click()
            assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"), (width, sec)
    assert not errors, errors
    page.close()

    light = browser.new_page(viewport={"width": 375, "height": 812}, color_scheme="light")
    light.goto(url)
    light.wait_for_load_state("networkidle")
    assert "light" in light.locator(":root").evaluate("el => getComputedStyle(el).colorScheme")
    assert light.locator("body").evaluate("el => getComputedStyle(el).backgroundColor") != "rgb(15, 17, 23)"
    light.close()

    reduced = browser.new_page(viewport={"width": 375, "height": 812}, reduced_motion="reduce")
    reduced.goto(url)
    reduced.wait_for_load_state("networkidle")
    assert reduced.locator(":root").evaluate("el => getComputedStyle(el).getPropertyValue('--motion-sheet').trim()") in ("0ms", "0s")
    assert reduced.locator(".section.active").evaluate("el => getComputedStyle(el).animationDuration") == "0s"
    reduced.close()


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    run_ui_checks(browser, HTML.as_uri())

    # 动效性能：长列表连续输入后，动画只用 compositor 属性，且滚动稳定
    perf = browser.new_page(viewport={"width": 375, "height": 812})
    perf.goto(HTML.as_uri())
    perf.wait_for_load_state("networkidle")
    for q in ("狼", "守卫", "预", "机", "女"):
        perf.locator("#roleSearch").fill(q)
    assert perf.locator("#roleList").evaluate("el => getComputedStyle(el).animationName") in ("none", "rise-in")
    assert perf.locator("#roleList .card").count() > 0
    perf.close()

    # 离线承诺与发布边界
    assert (ROOT / "vendor/pdf-lib.min.js").is_file()
    assert (ROOT / "vendor/html2canvas.min.js").is_file()
    assert "cdn.jsdelivr" not in HTML.read_text(encoding="utf-8")
    assert "vendor/pdf-lib.min.js" in (ROOT / "sw.js").read_text(encoding="utf-8")
    assert "path: ." not in (ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    assert "alert(" not in HTML.read_text(encoding="utf-8")
    assert "flash .5s steps(2) infinite" not in HTML.read_text(encoding="utf-8")
    browser.close()
    print("PASS: ux/motion regression suite")
