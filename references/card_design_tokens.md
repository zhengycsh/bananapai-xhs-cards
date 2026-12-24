# 纯白极简卡片设计规范与 Token（`card_design_tokens.md`）

> 原则：**一眼扫完、克制高级、手机竖屏 3:4 呼吸感优先**。画布固定 `1080×1440 px`（导出默认 `device_scale_factor=2` 或 `1080×1440` 清晰矢量字体），安全边距统一 `76px` 左右、`72px` 上、`64px` 下。

## 一、 3 套受控主题（零渐变 / 零紫绿霓虹 / 单强调色）

| 主题 ID | 适用内容 | 背景 `--bg` | 卡片底 `--surface` | 主墨 `--ink` | 副灰 `--muted` | 细线 `--line` | 单强调色 `--accent` | 浅强调底 `--accent-soft` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `editorial-white`（默认） | AI/科技热点、反差观点、评测避坑 | `#FFFFFF` | `#F9FAFB` | `#111827` | `#4B5563` | `#E5E7EB` | `#DC2626` | `#FEF2F2` |
| `slate-graphite` | 商业拆解、方法论、衔接公众号石墨极简 | `#FFFFFF` | `#F4F4F5` | `#09090B` | `#52525B` | `#E4E4E7` | `#18181B` | `#F4F4F5` |
| `sage-note` | 实操教程、工具清单、效率步骤卡 | `#FFFFFF` | `#F8FAFC` | `#0F172A` | `#475569` | `#E2E8F0` | `#0F766E` | `#F0FDFA` |

## 二、 字体与层级（全部本地系统安全字体，零外链 CDN）

- **中文无衬线栈**：`"PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans SC", system-ui, sans-serif`
- **等宽数字栈（角标 / 编号 / 大数字）**：`"DIN Alternate", "Inter", "SF Pro Display", "Segoe UI", ui-sans-serif, sans-serif`（`font-variant-numeric: tabular-nums`）
- **禁止**：花体艺术字、描边霓虹字、外部 Google Fonts（防止离线导出白屏或字形回退）。

## 三、 5 种确定性布局与硬性字数预算

| `layout` | 必填字段 | 视觉上限 / 预算 | 图标与留白约束 |
| :--- | :--- | :--- | :--- |
| `cover`（仅第 01 页） | `eyebrow`, `title`, `subtitle`, `stat`, `stat_label`, `handle`, `source_ref` | `title ≤ 18` 字（`96px` 粗体），`subtitle ≤ 28` 字，`stat ≤ 10` 字符 | **账号名 `handle` 仅在本页左下出现一次**；底部留足 `≥ 160px` 干净视觉空间 |
| `points` | `eyebrow`, `title`, `items`（3–5 条）, `source_ref` | `title ≤ 16` 字（`64px`），每条 `head ≤ 10` 字 + `body ≤ 34` 字 | 每条配 1 个 24px 线性 SVG 图标（仅用内置 icon 白名单） |
| `compare` | `eyebrow`, `title`, `left_label`, `left_items`, `right_label`, `right_items`, `verdict_stat`, `source_ref` | 上旧下新各 `2–3` 条（单条 `≤ 26` 字），`verdict_stat ≤ 22` 字 | 旧块淡灰底 + `x` SVG；新块纯白细框 + 强调色左竖条 + `check` SVG |
| `flow` | `eyebrow`, `title`, `steps`（3–4 步）, `source_ref` | 每步 `title ≤ 10` 字、`detail ≤ 30` 字、`output ≤ 8` 字 | 竖向 `2px` 细线时间轴连接实心圆数字节点，每步带浅底交付物角标 |
| `verdict`（末页推荐） | `eyebrow`, `title`, `quote`, `takeaways`（2 条）, `cta`, `source_ref` | `quote ≤ 38` 字，每条 `takeaway` `≤ 22` 字，`cta ≤ 28` 字 | 克制引述左竖条 + 双列网格 + 底部安静提问句，禁求三连话术 |

## 四、 内置线性 SVG 图标白名单（零 Emoji）

`shield` / `clock` / `wallet` / `check` / `x` / `zap` / `layers` / `compass` / `search` / `alert` / `target` / `book` / `trending` / `sparkles` / `cpu` / `arrow-right`

所有图标均为 `24×24` 单色描边（`stroke-width="1.85"`, `stroke-linecap="round"`, `stroke-linejoin="round"`），严禁混入系统彩色 Emoji。

## 五、 公众号 `900×383` 衍生封面规范

当传递 `--wechat-cover` 时，渲染器自动复用第 01 张 `cover` 数据，以 `2.35:1`（`900×383 px`）安全区导出：**主标题居左大字两行 + 右侧核心反差数字框 + 左下角细线品牌标记**，零额外改稿。
