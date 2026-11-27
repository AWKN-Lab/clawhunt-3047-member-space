# ACCEPTANCE-EVIDENCE.md

ClawHunt #3047（S4-SITE-014）验收证据。平台 AC 原文（2026-11-27 curl 实读）：

1. 设置筛选后刷新页面，筛选条件与结果保持不变（端到端测试）
2. 从详情页点击「预约参观」后，/visit 页面已预选对应空间（端到端测试）
3. 空状态截图中可见「清除筛选」按钮，点击后恢复全部结果

## 实测结果

- 环境：Python 3.12.3，pytest（见 `evidence/pytest-20261127.log`），Playwright 1.65.2 + 本机缓存 Chromium 1248（Google Chrome for Testing 156.0.8078.4，直连启动，未下载浏览器）
- pytest：**9 passed in 11.22s**（生成器测试 5 项 + 端到端测试 4 项），日志 `evidence/pytest-20261127.log`
- 变异自证：**MUTATION CHECK: PASS**，日志 `evidence/mutation-check-20261127.log`（A 相 9 passed in 8.99s；B 相删掉 `web/spaces.js` 的 URL 写回后 AC1 端到端测试 exit 1 变红；C 相恢复原样后 9 passed in 7.92s；`web/spaces.js` SHA256 变异前后一致 `03bbe6cc365af8ee84df4ca53eb17328765cd24503915cb182ead09c4314beba`）
- setup.sh：**SELFTEST: PASS**，日志 `evidence/selftest-setup-sh-20261127.log`

## 逐条对照

| AC | 测试 | 结果 | 截图 |
|----|------|------|------|
| 1 筛选刷新保持 | `test_ac1_filter_persists_after_reload`（选 会议室 + 11–30 → 仅 白鹭会议室，URL 含 `capacity=11-30`，刷新后勾选/下拉/结果均不变） | 通过 | `evidence/screenshot-filtered.png` |
| 2 预约跳转预选 | `test_ac2_book_visit_preselects_space`（详情页点「预约参观」→ `/visit/?space_slug=bailu-meeting`，下拉框值与显示名均为 白鹭会议室） | 通过 | `evidence/screenshot-detail.png` |
| 3 空状态清除恢复 | `test_ac3_empty_state_clear_restores_all`（培训室 + 100以上 → 0 结果，空状态可见「清除筛选」按钮，点后恢复 6 张卡片） | 通过 | `evidence/screenshot-empty.png` |
| 列表全貌 | `test_list_screenshot`（6 张卡片） | 通过 | `evidence/screenshot-list.png` |

另：生成器测试断言澜庭路演厅（4 个设施）卡片最多显示 3 个设施图标，通过。

## 诚实边界

见 README「诚实边界」：本样品是零依赖静态实现，不是 React + TypeScript + TDesign 构建产物；未接真实后端与 S1-PROTO 原型，接口先用 mock；图集缩略图与封面为占位色块。
