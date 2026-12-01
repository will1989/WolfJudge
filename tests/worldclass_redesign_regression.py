from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def no_hscroll(page, width, label=""):
    page.set_viewport_size({"width": width, "height": 900})
    assert page.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), (label, width)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    page = browser.new_page(viewport={"width": 390, "height": 844}, color_scheme="dark")
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(HTML.as_uri())
    page.wait_for_load_state("networkidle")

    # 设计系统：tokens、字体、圆角、层级
    assert "oklch" in page.locator(":root").evaluate("el => getComputedStyle(el).getPropertyValue('--bg')")
    assert page.locator(":root").evaluate("el => getComputedStyle(el).getPropertyValue('--r-md').trim()") == "12px"
    assert "ui-sans-serif" in page.locator("body").evaluate("el => getComputedStyle(el).fontFamily")
    assert page.locator(".app-shell").count() == 1

    # 每个工作区自己说明自己
    assert page.locator(".section-intro").count() == 5
    assert "主持一局" in page.locator("header p").inner_text()
    for sec, hint in (
        ("dic", "查角色"), ("board", "选一个板子"), ("judge", "按顺序唤醒"),
        ("sim", "填今夜事件"), ("info", "屠边规则")
    ):
        assert hint in page.locator(f"#sec-{sec} .section-intro").inner_text(), sec

    # 去 emoji：UI chrome 不能再用表情符号
    visible = page.evaluate("""() => [...document.querySelectorAll('header,nav,.section-intro,.btn,.seg,#boardModal,#stepOverlay')].map(e=>e.innerText).join(' ')""")
    forbidden = "🐺🎭🗣️🔍⚖️📋⏱▶❓🎯👨⚠️🌙🏆🖨⬇️📖🎲🧮✋🤙"
    assert not any(ch in visible for ch in forbidden), visible
    assert page.locator("svg.icon-sprite symbol").count() >= 12
    assert page.locator("nav .ic").first.evaluate("el => el.tagName") == "svg"
    assert page.locator("nav .ic").first.get_attribute("aria-hidden") == "true"
    assert page.locator("nav button").first.evaluate("el => el.innerText.trim().length") > 0
    assert page.locator(".app-shell").evaluate("el => getComputedStyle(el).minHeight").endswith("px")
    assert page.locator("html").evaluate("el => getComputedStyle(el).scrollBehavior") == "smooth"
    assert page.locator(".card").first.evaluate("el => getComputedStyle(el).boxShadow") != "none"

    # 搜索、select、step 的精密仪器感
    assert page.locator("#roleSearch").evaluate("el => !!el.closest('.search-field')")
    assert page.locator("#judgeBoard").evaluate("el => getComputedStyle(el).appearance") == "none"
    assert page.locator("#judgeBoard").evaluate("el => getComputedStyle(el).backgroundImage").startswith("url(")
    assert page.locator("#boardModal").get_attribute("aria-labelledby") == "bmName"
    assert page.locator("#stepOverlay").get_attribute("aria-labelledby") == "stepRole"
    assert page.locator("#boardModal").get_attribute("role") is None
    assert page.locator("#stepOverlay").get_attribute("aria-modal") is None
    assert page.locator("#nextStep").get_attribute("autofocus") is not None
    # 主按钮文字必须真的可见，不能靠 font-size:0 隐藏
    assert page.locator("#tStart").evaluate("el => parseFloat(getComputedStyle(el).fontSize)") > 0
    assert page.locator("#nextStep").evaluate("el => parseFloat(getComputedStyle(el).fontSize)") > 0
    # 动态生成的界面 chrome 也不能退回表情图标或感叹号
    page.locator("#nav button[data-sec='board']").click()
    assert "板子详情" in page.locator("#boardGrid .go[data-act='modal']").first.inner_text()
    assert "📋" not in page.locator("#boardGrid").inner_text()
    assert "⚖️" not in page.locator("#boardGrid").inner_text()
    page.locator("#nav button[data-sec='sim']").click()
    page.locator("#simRun").click()
    assert "！" not in page.locator("#simResult").inner_text()
    assert "🏆" not in page.locator("#simResult").inner_text()
    # 两个 dialog 都在 app-shell 内但仍在 body 顶层；native focus 落在主操作上
    assert page.locator(".app-shell > nav").count() == 1
    assert page.locator("#stepOverlay").evaluate("el => el.parentElement.className") == "app-shell"

    # rail 当前页与内容上下文同步
    page.set_viewport_size({"width": 1280, "height": 900})
    for sec in ("dic", "board", "judge", "sim", "info"):
        page.locator(f"#nav button[data-sec='{sec}']").click()
        assert page.locator(f"#nav button[data-sec='{sec}']").get_attribute("aria-current") == "page"
        assert page.locator("#railMeta").inner_text().strip() != ""
        assert page.locator("#nav .on").count() == 1

    # 桌面 rail + canvas，移动 bottom nav
    assert page.locator(".app-shell").evaluate("el => getComputedStyle(el).gridTemplateColumns").split()[0].endswith("px")
    assert page.locator("nav").evaluate("el => getComputedStyle(el).position") == "sticky"
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator("nav").evaluate("el => getComputedStyle(el).position") == "fixed"

    # 动效克制：键入不淡入；夜次有方向；数值只在变化时 bump
    assert page.evaluate("typeof window.renderRoles") == "function"
    assert "@keyframes press-pop" not in HTML.read_text(encoding="utf-8")
    assert "ring-once 600ms var(--motion-out) 3" not in HTML.read_text(encoding="utf-8")
    assert page.locator(".timer-display.ring").count() == 0

    # 状态反馈不抢焦点
    focus_before = page.evaluate("document.activeElement.id")
    page.evaluate("showStatus('测试状态')")
    assert page.evaluate("document.activeElement.id") == focus_before
    assert page.locator("#status").get_attribute("role") == "status"

    # 深浅色、减少动态、五档宽度
    for width in (320, 375, 768, 1280, 1440):
        no_hscroll(page, width, "dark")
    assert not errors, errors
    page.close()

    light = browser.new_page(viewport={"width": 1280, "height": 900}, color_scheme="light")
    light.goto(HTML.as_uri())
    light.wait_for_load_state("networkidle")
    assert "light" in light.locator(":root").evaluate("el => getComputedStyle(el).colorScheme")
    assert light.locator("body").evaluate("el => getComputedStyle(el).backgroundColor") != "rgb(15, 17, 23)"
    for width in (320, 375, 768, 1280, 1440):
        no_hscroll(light, width, "light")
    light.close()

    reduced = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    reduced.goto(HTML.as_uri())
    reduced.wait_for_load_state("networkidle")
    assert reduced.locator(":root").evaluate("el => getComputedStyle(el).getPropertyValue('--motion-normal').trim()") in ("0ms", "0s")
    reduced.close()

    # 离线与发布边界不回退
    assert "wolf-guide-v4" in (ROOT / "sw.js").read_text(encoding="utf-8")
    assert "theme_colors" in (ROOT / "manifest.webmanifest").read_text(encoding="utf-8")
    assert "cdn.jsdelivr" not in HTML.read_text(encoding="utf-8")
    assert "alert(" not in HTML.read_text(encoding="utf-8")
    assert ".pi/" in (ROOT / ".gitignore").read_text(encoding="utf-8")
    browser.close()
    print("PASS: world-class redesign regression")
