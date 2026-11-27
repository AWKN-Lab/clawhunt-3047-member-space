"""生成器测试（不依赖浏览器）：页面存在、内容完整、mock 数据合法。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUCKETS = {"1-10", "11-30", "31-100", "100+"}


def test_mock_data_valid():
    data = json.loads((ROOT / "mock" / "spaces.json").read_text(encoding="utf-8"))
    spaces = data["spaces"]
    assert len(spaces) == 6
    slugs = [sp["slug"] for sp in spaces]
    assert len(set(slugs)) == 6
    for sp in spaces:
        assert sp["capacity_bucket"] in BUCKETS
        assert sp["facilities"], sp["slug"]
        assert sp["gallery"], sp["slug"]
        assert sp["intro"] and sp["name"] and sp["type"]


def test_list_page_contains_all_cards():
    html = (ROOT / "dist" / "spaces" / "index.html").read_text(encoding="utf-8")
    data = json.loads((ROOT / "mock" / "spaces.json").read_text(encoding="utf-8"))
    for sp in data["spaces"]:
        assert sp["name"] in html
        assert f'/spaces/{sp["slug"]}/' in html
    assert 'id="clear-filters"' in html
    assert "清除筛选" in html
    assert 'id="capacity-select"' in html
    for label in ("1–10人", "11–30人", "31–100人", "100人以上"):
        assert label in html


def test_detail_pages_have_book_button():
    data = json.loads((ROOT / "mock" / "spaces.json").read_text(encoding="utf-8"))
    for sp in data["spaces"]:
        html = (ROOT / "dist" / "spaces" / sp["slug"] / "index.html").read_text(
            encoding="utf-8"
        )
        assert sp["name"] in html
        assert "预约参观" in html
        assert f"/visit/?space_slug={sp['slug']}" in html
        for f in sp["facilities"]:
            assert f in html
        for g in sp["gallery"]:
            assert g in html


def test_visit_page_has_space_select():
    html = (ROOT / "dist" / "visit" / "index.html").read_text(encoding="utf-8")
    assert 'id="space-select"' in html
    data = json.loads((ROOT / "mock" / "spaces.json").read_text(encoding="utf-8"))
    for sp in data["spaces"]:
        assert f'value="{sp["slug"]}"' in html


def test_card_shows_at_most_three_facility_icons():
    """澜庭路演厅有 4 个设施，卡片最多显示 3 个图标。"""
    html = (ROOT / "dist" / "spaces" / "index.html").read_text(encoding="utf-8")
    assert "直播设备" not in html.split("澜庭路演厅")[1].split("</article>")[0]
    assert html.count('class="facility-icon"') <= 6 * 3
