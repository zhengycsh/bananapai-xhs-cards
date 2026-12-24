# 二开溯源与协议声明（ATTRIBUTION）

`bananapai-xhs-cards`（Skill ID: `xhs-card-studio`）是一个面向大众创作者的**独立原创 MIT 二开项目**：在设计阶段系统拆解并借鉴了两个高星开源项目的工作流思想，但**未复制任何第三方源代码**；全部文档、模板、JSON Schema、SVG 图标与 Python 脚本均从零原创编写，以 MIT 协议发布。

## 上游灵感来源（已核实仓库与 Commit）

| 上游项目 | 声明协议 / Star（调研快照 2026-12） | 参考 Commit | 借鉴（保留）的核心思想 | 刻意砍掉的冗余与痛点 | 本项目新增的原创二开能力 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[`JimLiu/baoyu-skills`](https://github.com/JimLiu/baoyu-skills)** (`baoyu-xhs-images`) | `MIT` · `28,683★` | `bf1ff076e2` | `SKILL.md + references/ + scripts/` 渐进披露骨架；卡片布局分类学（`sparse` / `list` / `comparison` / `flow` / `summary`）与叙事递进节奏 | 砍掉 12 种卡通/手绘/粉笔风（`cute` / `pop` / `retro` 等）；取消 **`⛔ Raster only` 强制生图**与依赖付费 API / `codex-imagegen`（避免中文错别字与不可编辑位图） | 改为**零生图 API、零错别字 HTML/SVG → Playwright `1080×1440` PNG** 确定性渲染；收束为 **3 套纯白极简杂志风主题**（`editorial-white` / `slate-graphite` / `sage-note`）；无 Emoji，全部原创线性 SVG 图标 |
| **[`SpaceZephyr/creator-buddy`](https://github.com/SpaceZephyr/creator-buddy)** (`space-xhs-buddy` / `space-xhs-image`) | README 声明 `MIT` · `2,134★`（注：仓根目录无独立 `LICENSE` 文件，故本项目零源码拷贝） | `edf46c567f` | **「原文依据 → 页面文案」溯源映射**（防幻觉改写）；**账号名仅放封面第 1 张**；封面/内页差异化字号层级；一页只承担一个中心任务 | 砍掉拆碎成 10 个子 Skill（定位/热点/标题/正文/62风格HTML/生图/复盘…）带来的高 Token 与跳转负担；砍掉紫绿薰衣草风与 62 种主题选择困难症 | **1 个 Skill 跑通「一鱼多吃」**：长文 Markdown 一键蒸馏 `cards.json` + **硬门禁质检脚本**（小红书 `≤20` 字标题、广告法极限词、AI 连接词、工程师黑话、0 Emoji、原文溯源校验）+ **同步导出 `900×383` 公众号封面** |

## 合规说明

- **协议安全**：零复制任何 `AGPL-3.0`、`GPL-3.0`、`BSL 1.1` 或 `PolyForm Noncommercial` 代码；仅吸收公开可溯源的 MIT 理念。
- **零外部密钥 / 零隐私**：运行核心脚本 `draft_to_xhs.py`、`check_xhs_deck.py`、`render_xhs_cards.py`（HTML 模式）均无需联网、无需任何 API Key、零第三方依赖。
- **违禁词校验声明**：`references/banned_words.md` 与 `check_xhs_deck.py` 为基于公开平台规范与广告法常识整理的**本地启发式预检工具**，用于发稿前自查，不代表平台官方审核结果保证。
