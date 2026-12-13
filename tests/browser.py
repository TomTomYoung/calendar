"""python -m pip install playwright PyYAML && playwright install chromium"""
import csv
import io
import json
import os
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(locale="ja-JP", timezone_id="Asia/Tokyo")
    page.set_default_timeout(3000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    year = page.locator("#yearInput")
    page.select_option("#algorithmSelect", "dateApi")
    year.fill("2024")
    # Trigger directly, before the change event fires.
    page.evaluate("document.getElementById('export').click()")
    output = page.locator("#exportOutput")
    data = json.loads(output.input_value())
    assert data["year"] == 2024 and data["calendarAlgorithm"] == "dateApi"
    assert data["months"][1]["days"][28]["weekday"] == 4
    page.click("#exportYamlButton")
    assert yaml.safe_load(output.input_value()) == data
    page.click("#exportCsvButton")
    with page.expect_download() as saved:
        page.click("#download")
    assert saved.value.suggested_filename == "calendar-2024.csv"
    content = saved.value.path().read_text(encoding="utf-8-sig")
    rows = list(csv.reader(io.StringIO(content)))
    assert len(rows) == 367 and rows[60][:4] == ["2024","2","29","4"]
    page.click("#close")
    for invalid in ["", "1.2", "0", "10000"]:
        year.fill(invalid)
        page.click("#export")
        assert not page.is_visible("#output") and page.inner_text("#error")
    year.fill("2024")
    page.select_option("#month", "2")
    page.select_option("#firstDay", "1")
    assert page.locator("th").first.inner_text() == "月"
    page.click('[data-day="29"]')
    assert "60日目" in page.inner_text("#elapsed")
    page.keyboard.press("ArrowRight")
    assert page.inner_text("#chosen") == "2024年3月1日"
    page.keyboard.press("ArrowLeft")
    assert page.inner_text("#chosen") == "2024年2月29日"
    year.fill("2023")
    year.press("Enter")
    assert page.inner_text("#chosen") == "2023年2月28日"
    for number, month, disabled in [("1","1","#prev"),("9999","12","#next")]:
        year.fill(number)
        page.select_option("#month",month)
        assert page.is_disabled(disabled)
    page.click("#stylePanel summary")
    page.fill("#styleJsonInput", '{"cell":{"width":-20}}')
    page.click("#applyStyleButton")
    assert "変更できません" in page.inner_text("#styleMessage")
    page.click("#resetStyle")
    page.click("#stylePanel summary")
    year.fill("2024")
    for mode in ["grid","row","column","month"]:
        page.select_option("#viewSelect", mode)
        assert page.locator(".calendar-view-day").count() == (31 if mode == "month" else 366)
        for width in [320, 375, 768, 1280]:
            page.set_viewport_size({"width":width,"height":780})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (mode,width)
        page.emulate_media(media="print")
        assert not page.is_visible("aside")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.emulate_media(media="screen")
    assert not errors, errors
    browser.close()
    print("Calendar browser checks passed")
