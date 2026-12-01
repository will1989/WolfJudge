from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    context = browser.new_context(service_workers="allow")
    page = context.new_page()
    page.goto("http://127.0.0.1:4173/index.html", wait_until="domcontentloaded")
    page.wait_for_function("navigator.serviceWorker.controller!==null", timeout=15000)
    assets = page.evaluate("caches.open('wolf-guide-v4').then(c=>c.keys()).then(r=>r.map(x=>new URL(x.url).pathname))")
    assert "/vendor/pdf-lib.min.js" in assets, assets
    assert "/vendor/html2canvas.min.js" in assets, assets
    context.set_offline(True)
    page.reload(wait_until="domcontentloaded")
    assert page.title().startswith("狼人杀畅玩指南")
    assert page.locator("#roleList .card").count() > 0
    browser.close()
    print("PASS: offline pwa")
