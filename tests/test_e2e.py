"""端到端测试（Playwright + Chromium headless），逐条对应平台 AC。

AC1：设置筛选后刷新页面，筛选条件与结果保持不变
AC2：从详情页点击「预约参观」后，/visit 页面已预选对应空间
AC3：空状态截图中可见「清除筛选」按钮，点击后恢复全部结果
截图存 evidence/（列表、筛选后、空状态、详情），供提案与验收核对。
"""
from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"


def card_names(page: Page) -> list[str]:
    return page.locator(".space-card .space-name").all_inner_texts()


@pytest.fixture
def page(browser, site_url):
    ctx = browser.new_context()
    pg = ctx.new_page()
    yield pg
    ctx.close()


@pytest.fixture(scope="session")
def browser():
    """用本机已缓存的 Chromium 直连启动（executable_path），不下载浏览器。
    候选路径按新到旧；都不存在时回退到 Playwright 默认启动。"""
    import os

    from playwright.sync_api import sync_playwright

    cache = Path.home() / ".cache" / "ms-playwright"
    candidates = [
        cache / "chromium-1248" / "chrome-linux64" / "chrome",
        cache / "chromium-1243" / "chrome-linux64" / "chrome",
        cache / "chromium-1223" / "chrome-linux64" / "chrome",
    ]
    exe = next((str(c) for c in candidates if c.exists()), None)
    if exe is None and os.environ.get("PLAYWRIGHT_CHROMIUM_PATH"):
        exe = os.environ["PLAYWRIGHT_CHROMIUM_PATH"]
    with sync_playwright() as p:
        if exe:
            b = p.chromium.launch(headless=True, executable_path=exe)
        else:
            b = p.chromium.launch(headless=True)
        yield b
        b.close()


def test_ac1_filter_persists_after_reload(page: Page, site_url):
    page.goto(site_url + "/spaces/")
    expect(page.locator(".space-card")).to_have_count(6)
    page.locator('input[name="space-type"][value="会议室"]').check()
    page.locator("#capacity-select").select_option("11-30")
    expect(page.locator(".space-card")).to_have_count(1)
    assert card_names(page) == ["白鹭会议室"]
    assert "type=%E4%BC%9A%E8%AE%AE%E5%AE%A4" in page.url or "type=" in page.url
    assert "capacity=11-30" in page.url
    page.screenshot(path=str(EVIDENCE / "screenshot-filtered.png"))
    page.reload()
    expect(page.locator("#capacity-select")).to_have_value("11-30")
    assert page.locator('input[name="space-type"][value="会议室"]').is_checked()
    expect(page.locator(".space-card")).to_have_count(1)
    assert card_names(page) == ["白鹭会议室"]


def test_ac2_book_visit_preselects_space(page: Page, site_url):
    page.goto(site_url + "/spaces/bailu-meeting/")
    page.screenshot(path=str(EVIDENCE / "screenshot-detail.png"))
    page.locator("#book-visit").click()
    expect(page).to_have_url(site_url + "/visit/?space_slug=bailu-meeting")
    expect(page.locator("#space-select")).to_have_value("bailu-meeting")
    assert "白鹭会议室" in page.locator("#selected-space-name").inner_text()


def test_ac3_empty_state_clear_restores_all(page: Page, site_url):
    page.goto(site_url + "/spaces/")
    page.locator('input[name="space-type"][value="培训室"]').check()
    page.locator("#capacity-select").select_option("100+")
    expect(page.locator(".space-card")).to_have_count(0)
    empty = page.locator("#empty-state")
    assert empty.is_visible()
    expect(empty.locator("#clear-filters")).to_be_visible()
    page.screenshot(path=str(EVIDENCE / "screenshot-empty.png"))
    page.locator("#clear-filters").click()
    expect(page.locator(".space-card")).to_have_count(6)
    assert page.url.rstrip("/") == site_url + "/spaces" or "type=" not in page.url


def test_list_screenshot(page: Page, site_url):
    page.goto(site_url + "/spaces/")
    expect(page.locator(".space-card")).to_have_count(6)
    page.screenshot(path=str(EVIDENCE / "screenshot-list.png"), full_page=True)
