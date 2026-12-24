# bananapai-xhs-cards

> **小红书纯白极简知识图卡工厂（Skill ID: `xhs-card-studio` · v1.0.0 · MIT）**
>
> **1 篇长文 → 4–8 张 `1080×1440` 高清纯白 3:4 知识图卡 + 可编辑 `cards.json` + 小红书文案 + 违禁词/去 AI 味门禁 + 可选 `900×383` 公众号封面**。
> **零生图 API · 零中文错别字 · 零系统 Emoji · 零重依赖核心。**

![bananapai-xhs-cards 6 张纯白 3:4 图卡与公众号封面实测预览](docs/deck_preview.png)

---

## 为什么做这个二开？（直击痛点）

市面上的小红书图卡 Skill 通常有两个毛病：**要么强制调用生图模型画中文（错字多、字体漂移、改一个字要重抽），要么拆成十几个子 Skill + 62 种花哨模板（Token 暴涨、审美翻车）**。

`bananapai-xhs-cards` 在调研 [`JimLiu/baoyu-skills`](https://github.com/JimLiu/baoyu-skills) 与 [`SpaceZephyr/creator-buddy`](https://github.com/SpaceZephyr/creator-buddy) 后进行了聚焦重构（零拷贝任何第三方源码，详见 [ATTRIBUTION.md](ATTRIBUTION.md)）：

| 维度 | 上游常见方案 | `bananapai-xhs-cards`（本二开） |
| :--- | :--- | :--- |
| **出图引擎** | 强制 AI 生图 API / 内置 `image_gen` | **确定性 HTML/SVG → Playwright `1080×1440` PNG**（零 API、零错字、秒级重出） |
| **可编辑性** | 位图成品，改错别字只能重抽 | **`cards.json` 全结构可编辑**，改字秒刷新全部主题与封面 |
| **视觉审美** | 12 种卡通涂鸦 / 紫绿霓虹 / 62 套混杂风格 | **3 套纯白 `#FFFFFF` 杂志极简主题**（绯红 / 石墨 / 黛青），无渐变、无 Emoji、线性 SVG 图标 |
| **Skill 复杂度** | 拆碎成 8–10 个子 Skill 或 900+ 文件大仓 | **1 个聚焦 Skill + 3 个清晰脚本**，一鱼多吃闭环 |
| **质量门禁** | 仅靠 Prompt 提醒 | **`check_xhs_deck.py` 硬拦截**：标题 ≤20 字、广告法/极限词、AI 连接词、黑话、0 Emoji、原文 `source_ref` 溯源 |
| **跨平台复用** | 只服务单平台 | 支持 `--wechat-cover` **同一份 JSON 同步导出 `900×383` 公众号封面** |

## 目录结构

```text
bananapai-xhs-cards/
├── SKILL.md                         # 总控入口：触发边界、5 条硬铁律、4 步流水线
├── manifest.json                    # Agent Skills / WorkBuddy / OpenClaw 兼容清单
├── ATTRIBUTION.md                   # 完整二开溯源（借鉴 / 砍掉 / 新增）
├── references/
│   ├── card_design_tokens.md        # 3 套纯白主题 Token + 5 种卡片布局规范
│   ├── xhs_copy_formula.md          # 小红书标题/正文/标签与去 AI 味公式
│   └── banned_words.md              # 广告法/平台敏感词/AI 连接词/工程师黑话表
├── assets/
│   ├── cards.example.json           # 6 张泛科技大众主题示范 JSON（可直接试跑）
│   └── cards.schema.json            # 严格 JSON Schema
└── scripts/
    ├── draft_to_xhs.py              # 长文 Markdown → cards.json + caption.md 骨架
    ├── check_xhs_deck.py            # 零依赖硬门禁质检（0 ERROR 才放行）
    └── render_xhs_cards.py          # 生成纯白预览 HTML + 可选批量导出 PNG / 公众号封面
```

## 快速开始（30 秒跑通示范组图）

```bash
# 1. 质检示范 JSON
python scripts/check_xhs_deck.py assets/cards.example.json

# 2. 零依赖生成互动纯白 HTML 预览页（浏览器打开即可实时切换 3 套主题）
python scripts/render_xhs_cards.py assets/cards.example.json -o out/preview_xhs.html

# 3. 批量导出 1080×1440 高清 PNG + 900×383 公众号封面（需 Playwright）
pip install playwright && playwright install chromium
python scripts/render_xhs_cards.py assets/cards.example.json -o out/preview_xhs.html \
  --export-png out/png --wechat-cover out/wechat_cover_900x383.png
```

把自己的长文 Markdown 转成小红书图卡：

```bash
python scripts/draft_to_xhs.py my_article.md -o out/cards.json --caption-out out/caption.md \
  --handle "@你的账号名" --theme editorial-white
python scripts/check_xhs_deck.py out/cards.json --caption out/caption.md
python scripts/render_xhs_cards.py out/cards.json --caption out/caption.md \
  -o out/preview_xhs.html --export-png out/png
```

## 5 种内置纯白卡片布局

| `layout` | 适用页面 | 视觉结构 |
| :--- | :--- | :--- |
| `cover` | 第 01 张封面钩子 | 角标 + 巨型标题（≤18 字）+ 一句话副标 + 核心反差大数字 + 账号名（仅首页） |
| `points` | 要点 / 清单 / 避坑 | 页码 + 标题 + 3–5 条编号清单（线性 SVG 图标 + 粗体短词 + 一句话解释） |
| `compare` | 误区 vs 真相 / 横评 | 上下双块强反差（旧做法灰底 `×` vs 新做法白底单色 accent `✓`）+ 底部结论数字条 |
| `flow` | 操作步骤 / 工作流 | 竖向时间轴节点 `1 → 2 → 3 → 4` + 动作标题 + 交付物标签 + 一句说明 |
| `verdict` | 末页收口 / 收藏卡 | 醒目金句引述框 + 2 列行动速查格 + 克制互动收口句 |

## 3 套纯白主题（拒绝花哨）

![3 套纯白主题并排对比：editorial-white / slate-graphite / sage-note](docs/themes_comparison.png)

- `editorial-white`（默认）：纯白 `#FFFFFF` + 墨黑 `#111827` + 绯红 `#DC2626` 杂志感单色强调
- `slate-graphite`：纯白 `#FFFFFF` + 深岩 `#0F172A` + 石墨 `#18181B` 建筑感纯黑白（无缝衔接公众号石墨极简）
- `sage-note`：纯白 `#FFFFFF` + 墨黑 `#111827` + 黛青 `#0F766E` 清爽教程笔记风

## 安装到你的 Agent

将本目录克隆或复制到 Agent 的 `skills/` 目录（如 `~/.agents/skills/xhs-card-studio` 或 `.claude/skills/xhs-card-studio`）即可自动识别触发。

## 协议

MIT License · Copyright (c) 2026 zhengycsh。详见 [LICENSE](LICENSE) 与 [ATTRIBUTION.md](ATTRIBUTION.md)。
