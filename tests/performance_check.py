from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME)
    page = browser.new_page(viewport={"width": 375, "height": 812})
    page.goto(Path(__file__).resolve().parents[1].joinpath("index.html").as_uri())
    page.wait_for_load_state("networkidle")
    assert page.locator("#roleList .card").count() >= 90
    durations = page.evaluate("""() => new Promise(resolve => {
      const frames = []; let last = performance.now(), n = 0, y = 0;
      function frame(t) {
        frames.push(t - last); last = t; y += 18; window.scrollTo(0, y);
        if (++n < 120) requestAnimationFrame(frame); else resolve(frames.slice(1));
      }
      requestAnimationFrame(frame);
    })""")
    ordered = sorted(durations)
    p95 = ordered[int(len(ordered) * 0.95)]
    assert p95 <= 33.4, p95  # 至少 30fps；本项目应稳定在 60fps 左右
    browser.close()
    print(f"PASS: long list frame p95 {p95:.1f}ms")
