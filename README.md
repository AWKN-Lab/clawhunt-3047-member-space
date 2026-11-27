# clawhunt-3047-member-space

ClawHunt #3047（S4-SITE-014）最小可验证样品：会员空间平台 · 空间介绍列表页与详情页前端——筛选与预约跳转。

## 一句话

列表页 `/spaces/`（类型标签多选 + 容纳人数下拉，筛选写入 URL 查询参数，刷新保持；无结果时空状态 + 「清除筛选」按钮）与详情页 `/spaces/<slug>/`（标题区、设施清单、文字介绍、图集缩略图、「预约参观」按钮带 `space_slug` 跳转 `/visit/` 预选对应空间）。列表首屏静态生成，筛选在客户端执行；详情页按 slug 静态生成；接口先用 mock。

## 运行与测试

```bash
bash setup.sh   # 1/3 生成静态页；2/3 pytest；3/3 MANIFEST 核验；通过打印 SELFTEST: PASS
```

- 需要 Python ≥ 3.11；测试解释器须有 pytest + playwright，否则 setup.sh 自动建 `.venv` 安装（pip 构建目录改到仓内 `.tmp-pip`，避免 /tmp 小 tmpfs 写满）。
- 端到端测试用本机已缓存的 Chromium 直连启动（`tests/test_e2e.py` 按新到旧找 `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome`，也可用 `PLAYWRIGHT_CHROMIUM_PATH` 指定），**不下载浏览器**。
- 手动看效果：`python3 scripts/generate_pages.py && python3 -m http.server -d dist 8000`，打开 http://127.0.0.1:8000/spaces/。

## 结构

- `mock/spaces.json` —— 6 条虚构空间数据（mock 契约，即未来 `/api/spaces` 返回的字段形状：slug、name、type、capacity_bucket、capacity_label、facilities、gallery、intro）
- `scripts/generate_pages.py` —— 静态生成器（SSG），输出 `dist/`（不进仓，每次现生）
- `web/spaces.js` —— 客户端筛选逻辑（解析/写回 URL 查询参数、过滤、卡片渲染、空状态、「清除筛选」、`/visit/` 预选）
- `tests/test_generate.py` —— 生成器测试 5 项（不依赖浏览器）
- `tests/test_e2e.py` —— 端到端测试 4 项，逐条对应平台 AC（AC1 筛选刷新保持、AC2 预约跳转预选、AC3 空状态清除恢复），截图存 `evidence/`
- `tests/conftest.py` —— 生成 + 本地 HTTP 伺服夹具
- `scripts/mutation_check.py` —— 变异自证（见下）
- `MANIFEST` —— 源码文件 SHA256 清单（不含 `dist/` 生成物与 `evidence/` 输出；自测输出日志也不列入，因为写入即改变自身哈希）
- `evidence/` —— 实测输出原文与截图（列表、筛选后、空状态、详情）

## 测试结果（实跑，见 evidence/）

- pytest：9 passed（生成器 5 项 + 端到端 4 项）
- 变异自证：MUTATION CHECK: PASS（A 相 9 passed；B 相删掉 URL 写回后 AC1 端到端测试变红；C 相恢复原样后 9 passed；`web/spaces.js` SHA256 变异前后一致）
- setup.sh：SELFTEST: PASS

## 实现要点（与任务描述一致）

- 容纳人数档位：1–10、11–30、31–100、100以上；每条空间数据的 `capacity_bucket` 恰属一档，过滤按档位精确匹配。
- 类型标签可多选，URL 形如 `?type=会议室,多功能厅&capacity=11-30`；刷新后从 URL 读回并恢复勾选、下拉与结果。
- 卡片显示封面、名称、类型、容纳人数区间、最多 3 个设施图标（澜庭路演厅有 4 个设施，卡片只显示前 3 个）。
- 详情页「预约参观」为带 `space_slug` 参数的跳转（`/visit/?space_slug=<slug>`），`/visit/` 页按参数预选下拉框并显示空间名。
- 只用虚构测试数据，不出现客户名称与任何真实个人信息。

## 诚实边界（未做的事）

- 本样品是零依赖静态实现（Python 生成器 + 原生 JS + CSS），**不是** React + TypeScript + TDesign 构建产物：这样才能在本机零安装复跑、逐条验证 AC。生产集成时按统一技术约定（React + TypeScript + TDesign）重写视图层，筛选状态→URL、卡片字段、`/visit/?space_slug=` 跳转契约与本样品一致，mock 数据字段形状即 `/api/spaces` 的契约；本样品的端到端测试用例可直接平移为生产验收用例。
- 未接真实后端与 S1-PROTO 可点击原型：接口先用 mock（`mock/spaces.json`，同时拷进 `dist/mock/spaces.json`）；对接点见 `scripts/generate_pages.py` 文件头注释。
- 图集缩略图为占位色块（无真实图片资产）；封面为文字色块，未用外链图。

## 验收对照

1. 设置筛选后刷新页面，筛选条件与结果保持不变（端到端测试）—— `test_ac1_filter_persists_after_reload` 通过，截图 `evidence/screenshot-filtered.png`
2. 从详情页点击「预约参观」后，/visit 页面已预选对应空间（端到端测试）—— `test_ac2_book_visit_preselects_space` 通过，截图 `evidence/screenshot-detail.png`
3. 空状态截图中可见「清除筛选」按钮，点击后恢复全部结果—— `test_ac3_empty_state_clear_restores_all` 通过，截图 `evidence/screenshot-empty.png`
