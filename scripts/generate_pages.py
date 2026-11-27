#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""静态生成（SSG）空间列表页 /spaces/、详情页 /spaces/<slug>/ 与预约页 /visit/。

输入：mock/spaces.json（虚构测试数据）
输出：dist/（可直接用 python3 -m http.server 伺服）
列表首屏静态生成（含全部卡片），筛选在客户端按 URL 查询参数执行（web/spaces.js）。
详情页按 slug 静态生成；「预约参观」按钮带 space_slug 参数跳转 /visit/。
接口先用 mock：mock/spaces.json 同时拷到 dist/mock/spaces.json，
即未来 /api/spaces 的 mock 契约（字段与本生成器消费的字段一致）。
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOCK = ROOT / "mock" / "spaces.json"
WEB_JS = ROOT / "web" / "spaces.js"
DIST = ROOT / "dist"

TYPES = ["会议室", "洽谈室", "多功能厅", "培训室", "共享办公"]
CAPACITY_OPTIONS = [
    ("", "全部人数"),
    ("1-10", "1–10人"),
    ("11-30", "11–30人"),
    ("31-100", "31–100人"),
    ("100+", "100人以上"),
]

STYLE = """<style>
body{font-family:sans-serif;margin:0 auto;max-width:960px;padding:24px;color:#222}
.space-card{border:1px solid #ddd;border-radius:8px;padding:16px;margin:12px 0}
.space-cover{background:#e8eef7;border-radius:6px;padding:28px 12px;text-align:center;font-weight:700}
.facility-icon{display:inline-block;border:1px solid #999;border-radius:12px;padding:2px 10px;margin:2px;font-size:13px}
.gallery-thumb{display:inline-block;width:180px;height:110px;background:#e8eef7;border-radius:6px;margin:6px;line-height:110px;text-align:center}
#empty-state{border:1px dashed #999;border-radius:8px;padding:32px;text-align:center;margin:16px 0}
button{padding:8px 18px;cursor:pointer}
.filters label{margin-right:12px}
</style>"""


def card_html(sp: dict) -> str:
    icons = "".join(
        f'<span class="facility-icon">{f}</span>' for f in sp["facilities"][:3]
    )
    return (
        f'<article class="space-card" data-slug="{sp["slug"]}">'
        f'<div class="space-cover">{sp["name"]}</div>'
        f'<h3 class="space-name"><a href="/spaces/{sp["slug"]}/">{sp["name"]}</a></h3>'
        f'<p class="space-meta">{sp["type"]} · 容纳人数：{sp["capacity_label"]}</p>'
        f'<p class="space-facilities">{icons}</p>'
        "</article>"
    )


def list_page(spaces: list[dict], data_json: str) -> str:
    type_boxes = "".join(
        f'<label><input type="checkbox" name="space-type" value="{t}"> {t}</label>'
        for t in TYPES
    )
    capacity_opts = "".join(
        f'<option value="{v}">{label}</option>' for v, label in CAPACITY_OPTIONS
    )
    cards = "".join(card_html(sp) for sp in spaces)
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>空间介绍</title>{STYLE}</head>
<body>
<h1>空间介绍</h1>
<div class="filters">
<div>空间类型（可多选）：{type_boxes}</div>
<div><label>容纳人数：<select id="capacity-select">{capacity_opts}</select></label></div>
</div>
<div id="space-list">{cards}</div>
<div id="empty-state" hidden>
<p>没有符合条件的空间</p>
<button id="clear-filters" type="button">清除筛选</button>
</div>
<script type="application/json" id="spaces-data">{data_json}</script>
<script src="/web/spaces.js"></script>
</body></html>
"""


def detail_page(sp: dict, data_json: str) -> str:
    facilities = "".join(f"<li>{f}</li>" for f in sp["facilities"])
    gallery = "".join(
        f'<div class="gallery-thumb">{g}</div>' for g in sp["gallery"]
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>{sp["name"]} · 空间介绍</title>{STYLE}</head>
<body>
<h1>{sp["name"]}</h1>
<p>{sp["type"]} · 容纳人数：{sp["capacity_label"]}</p>
<h2>设施清单</h2>
<ul>{facilities}</ul>
<h2>介绍</h2>
<p>{sp["intro"]}</p>
<h2>图集</h2>
<div>{gallery}</div>
<p><a id="book-visit" href="/visit/?space_slug={sp["slug"]}">预约参观</a></p>
<script type="application/json" id="spaces-data">{data_json}</script>
<script src="/web/spaces.js"></script>
</body></html>
"""


def visit_page(spaces: list[dict]) -> str:
    options = "".join(
        f'<option value="{sp["slug"]}">{sp["name"]}</option>' for sp in spaces
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>预约参观</title>{STYLE}</head>
<body>
<h1>预约参观</h1>
<label>空间：<select id="space-select"><option value="">请选择</option>{options}</select></label>
<p>已选空间：<span id="selected-space-name"></span></p>
<script src="/web/spaces.js"></script>
</body></html>
"""


def main() -> None:
    data = json.loads(MOCK.read_text(encoding="utf-8"))
    spaces = data["spaces"]
    data_json = json.dumps(data, ensure_ascii=False)
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "spaces").mkdir(parents=True)
    (DIST / "visit").mkdir(parents=True)
    (DIST / "web").mkdir(parents=True)
    (DIST / "mock").mkdir(parents=True)
    (DIST / "spaces" / "index.html").write_text(list_page(spaces, data_json), encoding="utf-8")
    for sp in spaces:
        slug_dir = DIST / "spaces" / sp["slug"]
        slug_dir.mkdir(parents=True)
        (slug_dir / "index.html").write_text(detail_page(sp, data_json), encoding="utf-8")
    (DIST / "visit" / "index.html").write_text(visit_page(spaces), encoding="utf-8")
    shutil.copy2(WEB_JS, DIST / "web" / "spaces.js")
    shutil.copy2(MOCK, DIST / "mock" / "spaces.json")
    print(f"GENERATE: OK spaces={len(spaces)} pages={len(spaces) + 2} dist={DIST}")


if __name__ == "__main__":
    main()
