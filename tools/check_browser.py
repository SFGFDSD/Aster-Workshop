#!/usr/bin/env python3
"""Offline self-check of the teaching pages in a *host* Chromium.

Optional tool for a trusted local checkout. Requires Playwright and its browser.
No external navigation, uploads, server, real user profile or Aster installation.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parents[1] / "browser"
SAMPLE = BASE / "图 片"
TEXT = "Fold 窗沿\n测试中文\na20"


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


def run(browser):
    ctx = browser.new_context(locale="zh-CN", viewport={"width": 1280, "height": 800}, offline=True)
    page = ctx.new_page()
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda _: errors.append("script error"))
    page.on("request", lambda r: errors.append("network request") if r.url.startswith("http") else None)
    page.route("http**/*", lambda r: r.abort())

    def open_file(name):
        page.goto((BASE / name).as_uri())
        page.wait_for_load_state("load")

    def inside(selector, phrase):
        page.wait_for_function(
            "a => document.querySelector(a[0]).textContent.includes(a[1])", arg=[selector, phrase]
        )

    for name in ["index.html", "Input.html", "Wheel.html"]:
        open_file(name)
        for w in (1280, 820, 600, 390, 320):
            page.set_viewport_size({"width": w, "height": 860})
            need(page.evaluate("document.body.scrollWidth") <= w, (name, "overflow", w))
    page.set_viewport_size({"width": 1280, "height": 800})
    open_file("index.html")
    need(page.locator(".row").count() == 6, "missing exercise")
    need(page.evaluate("Array.from(document.images).every(x=>x.naturalWidth>200)"), "cover samples")
    for value, phrase, state in [
        (BASE / "expected/Pair.txt", "61 B", "pass"),
        (BASE / "records/tab/1-Pair.txt", "单图参考", "pass"),
        (BASE / "records/app/Pair.txt", "旧失败", "warn"),
        (BASE / "Pair.html", "长度", "warn"),
        (dict(name="test.txt", mimeType="text/plain", buffer=b"!" * 61), "字节不同", "warn"),
    ]:
        page.locator("#file").set_input_files(value)
        inside("#result", phrase)
        need(page.locator("#result").get_attribute("class") == state, "wrong comparison")

    open_file("Pair.html")
    for mode, names, receipt in [
        ("many", ["2.jpg", "10.jpg"], "expected/Pair.txt"),
        ("one", ["10.jpg"], "records/app/1-Pair.txt"),
    ]:
        with page.expect_file_chooser() as selected:
            page.locator("#pick" if mode == "many" else "#control").click()
        need(selected.value.is_multiple() == (mode == "many"), "chooser mode")
        selected.value.set_files([SAMPLE / n for n in names])
        page.wait_for_function("() => !document.getElementById('save').disabled")
        with page.expect_download() as download:
            page.locator("#save").click()
        data = download.value.path().read_bytes()
        need(data == (BASE / receipt).read_bytes(), "wrong receipt")
        print(mode, len(data), "B match")
    changed = bytearray((SAMPLE / "2.jpg").read_bytes())
    changed[48] ^= 1
    # Go through the user-facing button: it invalidates the previous receipt.
    with page.expect_file_chooser() as selected:
        page.locator("#pick").click()
    need(page.locator("#save").is_disabled(), "stale receipt before selection")
    selected.value.set_files(dict(name="2.jpg", mimeType="image/jpeg", buffer=bytes(changed)))
    inside("#files", "未匹配")
    need(page.locator("#save").is_disabled(), "accepted changed image")

    open_file("Input.html")
    pad = page.locator("#pad")
    pad.fill(TEXT)
    pad.press("Control+a")
    pad.press("Control+c")
    pad.press("Control+x")
    need(not pad.input_value(), "cut failed")
    page.locator("#decline").check()
    pad.press("Control+v")
    inside("#blocked", "拒绝")
    need(not pad.input_value() and not page.locator("#decline").is_checked(), "wrong preventDefault")
    pad.press("Control+v")
    inside("#count", "28 B")
    need(pad.input_value() == TEXT and "a20" not in page.locator("#log").inner_text(), "input")
    page.locator("#clear").click()
    need(not pad.input_value(), "reset field")

    open_file("Wheel.html")
    page.mouse.move(660, 490)
    for index, delta in enumerate((80, 80, 80, -80), 1):
        page.mouse.wheel(0, delta)
        inside("#events", str(index))
    inside("#both", "3/1")
    page.keyboard.press("PageDown")
    page.wait_for_function("() => scrollY>260")
    need(page.locator("#events").inner_text() == "4", "Page Down counted as wheel")
    page.locator("#reset").click()
    page.wait_for_function("() => scrollY===0 && document.querySelector('#events').textContent==='0'")
    open_file("Window.html")
    page.locator("textarea").fill(TEXT)
    page.set_viewport_size({"width": 980, "height": 760})
    inside("#hist", "980x760")
    with page.expect_download() as d:
        page.locator("#download").click()
    lines = d.value.path().read_text(encoding="utf8")
    need("980x760" in lines and "a20" not in lines, "size export")
    open_file("IndexedDB.html")
    page.locator("input,textarea").first.fill("Workshop 718")
    page.locator("#save").click()
    page.wait_for_function("() => document.body.innerText.includes('已提交并读回')")
    page.reload()
    page.wait_for_function("() => document.body.innerText.includes('Workshop 718')")
    need(not errors, errors)
    ctx.close()
    print("Host only: receipts, damaged JPEG, input veto, scroll, size, IndexedDB reload. Not an Aster test.")


if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-dev-shm-usage", "--disable-gpu"])
        try:
            print("Host Chromium", b.version)
            run(b)
        finally:
            b.close()
