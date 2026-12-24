---
name: xhs-card-studio
description: 将长文 Markdown、公众号爆款稿或笔记草稿一键蒸馏为 4–8 张纯白极简 3:4 小红书知识图卡（1080×1440 PNG）与互动预览 HTML，零生图 API、零中文错别字，内置小红书标题 ≤20 字、违禁词、去 AI 味与「80% 普通人 1 秒懂」可读性硬门禁，可选同步导出 900×383 公众号封面。当用户提到"小红书图卡"、"小红书图文"、"一鱼多吃"、"长文转小红书"、"做知识卡片"或 xhs-card-studio 时触发。
---

# xhs-card-studio · 小红书纯白极简知识图卡工厂

> **核心定位（MIT 二开）**：在 `baoyu-xhs-images` 布局分类学与 `space-xhs-buddy` 溯源控字规范基础上，**砍掉付费生图 API / 卡通乱风 / 10 个碎片子 Skill**，改用 **确定性 HTML/SVG → Playwright `1080×1440` PNG**，做到 **0 错别字、100% 可编辑 JSON、纯白杂志高级感、1 个 Skill 闭环「一鱼多吃」**。

## 何时触发 / 不触发

- **触发**：把公众号文章/Markdown/要点笔记做成小红书 3:4 图卡、知识卡片、对比卡、清单卡、纯白排版图卡，或要求同步生成 `900×383` 公众号封面。
- **不触发**：需要写实摄影/角色插画等位图（不调用任何生图模型）；需要自动化代发/爬取私域笔记数据；长篇公众号正文写作（转交 `gzh-viral-review-writer`）。

## 五条硬铁律（交付前逐条核验）

1. **80% 普通大众 1 秒听懂**：严禁堆砌工程黑话（如 `tokenizer`、`JSON schema`、`routing`、`PR`、`AGENTS.md`）。先讲普通人能感受到的省钱、避坑、效率或反常识结论。
2. **纯白极简克制美学**：画布固定 `#FFFFFF`，零渐变、零紫绿霓虹、零彩虹徽章、**零系统 Emoji**；只选 3 套受控主题之一（`editorial-white` 绯红 / `slate-graphite` 石墨 / `sage-note` 黛青），统一使用内置线性 SVG 图标。
3. **零生图幻觉 & 100% 原文溯源**：禁止调用生图模型画中文卡片。每张内页卡片必须在 `cards.json` 的 `source_ref` 字段注明对应原文段落/观点；禁止编造原文没有的数字或案例。
4. **账号名仅放封面**：`handle` 只在第 01 张 `cover` 页角标出现一次，内页保持纯净，不重复刷存在感。
5. **标题与字数红线**：小红书笔记标题 `≤ 20` 汉字；封面主标题 `≤ 18` 汉字；单张内页聚焦 **1 个核心任务**，正文克制留白，确保手机端一眼扫完不憋屈。

## 按需深读（渐进式加载）

- 设计规范、3 套主题 Token、5 种卡片布局与字数上限 → `references/card_design_tokens.md`
- 小红书爆款标题/正文/话题标签配方与防 AI 味规则 → `references/xhs_copy_formula.md`
- 广告法极限词、平台敏感词、AI 连接词与圈内黑话表 → `references/banned_words.md`

## 四步闭环流水线

### STEP 1 · 读全文 & 蒸馏骨架（`draft_to_xhs.py`）

若用户提供 Markdown / 公众号长文文件，先运行草稿提取器得到初版 `cards.json` 与 `caption.md` 骨架：

```bash
python scripts/draft_to_xhs.py input_article.md -o out/cards.json --caption-out out/caption.md --handle "@你的账号名" --theme editorial-white
```

**人工/模型精修要求**（脚本只做结构提取，必须由你二次打磨 `cards.json` 的文案锐度）：
- 页数默认 **6 张**（短清单 4–5 张，完整教程 6–8 张）：
  - `01` `cover`（点击钩子 + 反差数字 + 账号名）
  - `02` `compare` 或 `points`（戳破常见误区 / 总览框架）
  - `03–05` `points` / `flow` / `compare`（一步一卡，带具体动作与结论）
  - `06` `verdict`（金句结论 + 可执行下一步 + 轻量互动提问）
- 每一张卡片的文案必须回对原文，填写 `source_ref`。
- 配套输出 `caption.md`：小红书标题（`≤20` 字）+ 开头 2 行钩子 + 短分段正文 + 5–8 个精准标签。

### STEP 2 · 门禁质检（`check_xhs_deck.py`）

```bash
python scripts/check_xhs_deck.py out/cards.json --caption out/caption.md
```

必须达到 **`0 ERROR`** 才允许进入渲染。脚本会自动拦截：
- 小红书标题超 20 字 / 封面标题超 18 字 / 单卡文字过密
- 广告法极限词（第一、最全、100%有效、稳赚等）与廉价营销词（封神、炸翻全网、连夜抄等）
- 高频 AI 连接词（值得注意的是、综上所述、不仅如此、总而言之、此外等）
- 程序员圈内黑话（`PR`、`tokenizer`、`routing`、`schema` 等）
- 系统 Emoji 字符混入
- 内页缺失 `source_ref` 原文溯源或重复挂账号名

若报错，**直接修改 `cards.json` 或 `caption.md` 后重跑**，严禁跳过。

### STEP 3 · 渲染纯白预览页 & 高清 3:4 PNG（`render_xhs_cards.py`）

```bash
# 1) 零依赖生成互动纯白 HTML 预览台（含主题实时切换 + 复制小红书文案）
python scripts/render_xhs_cards.py out/cards.json --caption out/caption.md -o out/preview_xhs.html

# 2) 一键导出 1080×1440 高清 3:4 PNG 组图（需本机安装 playwright；可选加 --wechat-cover 同步导出 900×383 公众号封面）
python scripts/render_xhs_cards.py out/cards.json --caption out/caption.md -o out/preview_xhs.html --export-png out/png --wechat-cover out/wechat_cover_900x383.png
```

### STEP 4 · 视觉抽检 & 交付

- 导出的每张 `1080×1440` PNG 必须确认：**无文字溢出截断、留白呼吸感充足、标题层级一眼突出、对比色克制、零错别字**。
- 最终交付给用户：可打开的 `preview_xhs.html` + `png/card_01.png ... card_NN.png` + `caption.md`（若加了 `--wechat-cover` 一并附 `wechat_cover_900x383.png`），并简要汇报 `check_xhs_deck.py` 质检结果。

## 常见避坑

- **禁止把整篇长文塞进一张卡**：单卡要点超过 5 条就拆页，宁多一页也别做成密密麻麻的 PPT。
- **禁止给用户裸 JSON 当成品**：必须至少交付可点击打开的纯白预览 HTML（推荐同时导出 PNG 组图）。
- **无 Playwright 环境怎么办**：HTML 预览页依然完全可用（零依赖），浏览器打开即可切换 3 套主题、按卡片一键查看/截屏或安装 `pip install playwright && playwright install chromium` 后启用批量导出。
