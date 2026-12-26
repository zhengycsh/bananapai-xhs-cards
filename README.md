<p align="center">
  <img src="./docs/readme-cover.png" alt="小红书图卡与 4 尺寸封面工厂" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v3.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-standard-4B5563?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <strong>中文</strong> · <a href="./README.en.md">English</a> ·
  <a href="#封面与图卡效果">效果预览</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#直接这样用">直接这样用</a> ·
  <a href="#仓库结构">仓库结构</a>
</p>

> 用生图模型直接画中文知识图卡，十张里有八张字是歪的、边角糊成一片。这个仓库不调任何生图接口，直接用排版代码把长文拆成清晰的 3:4 纯白图卡，再顺手生成四尺寸双肤色封面。

无论是长文做「一鱼多吃」发小红书，还是给公众号导出一张不会被微信聊天裁坏文字的 `900×383` 主封面，都可以先跑一遍确定性校验，再出高清 PNG。

<p align="center">
  <img src="./docs/workflow_xhs.gif" alt="图卡与封面生成流程动画" width="100%">
</p>

## 封面与图卡效果

![4 尺寸粉底羽化封面与 1:1 转发安全区校验图](./docs/cover_safe_zone.png)

![四套浅色画报主题对照：绯红杂志白 / 石墨建筑白 / 黛青笔记白 / 米纸画报衬线](./docs/deck_preview.png)

![三套纯白浅色主题对照：绯红杂志白 / 石墨建筑白 / 黛青笔记白](./docs/themes_comparison.png)

## 7 种版式与 4 种封面尺寸

| 模块 | 支持能力 | 解决的具体问题 |
| :--- | :--- | :--- |
| 图卡版式 | `cover` / `points` / `compare` / `flow` / `evidence` / `before_after` / `verdict` | 除了清单和步骤，还能直接放真实界面截图与改前改后上下对比 |
| 中文防孤字 | `balance_cjk_title()` 自动语义断行 + `text-wrap: balance` | 封面最后一行不会孤零零掉一个字 |
| 硬门禁检查 | 标题 ≤20 字、零系统 Emoji、广告法词与高频 AI 连接词拦截、每卡必带 `source_ref` | 少踩违规词，防止蒸馏时凭空编造结论 |
| 封面工厂 | `pink-feather`（`#CE556C` 四边羽化）与 `pure-white` 双皮肤，`900×383` / `200×200` / `1080×1260` / `1080×1920` | 附带 `1:1` 转发安全区叠加图，发群聊不裁主标题 |
| GIF 压制 | 两遍 FFmpeg `1.0x` 原速，`440–480px / 8–10fps` | 给教程图卡或公众号配一张清晰不抽搐的小动图 |

## 快速安装

把这句话发给你的 Agent：

```text
帮我安装这个 skill：https://github.com/zhengycsh/bananapai-xhs-cards
```

或者用 `skills` CLI 安装：

```bash
npx skills add zhengycsh/bananapai-xhs-cards
```

<details>
<summary><strong>实拍图证（evidence / before_after）JSON 示例</strong></summary>

```json
{
  "layout": "before_after",
  "title": "同一段文案改前改后",
  "before_image_url": "./shots/old.png",
  "before_label": "改前",
  "after_image_url": "./shots/new.png",
  "after_label": "改后",
  "source_ref": "第 3 节实测截图"
}
```

</details>

<details>
<summary><strong>可选依赖说明</strong></summary>

- JSON 蒸馏、硬门禁校验和互动 HTML 预览：**零第三方依赖**（只需 Python 3.9+）。
- 导出 PNG 图卡与封面：`pip install playwright && playwright install chromium`。
- 压制 GIF：本机安装 `ffmpeg` 并加入 `PATH`。

</details>

## 直接这样用

| 你说 | 会发生什么 |
| :--- | :--- |
| `把这篇文章拆成 6 张小红书纯白 3:4 图卡，检查完违禁词再给我导出高清图。` | 生成 `cards.json` → 跑 `check_xhs_deck.py` → 输出互动预览 HTML 与 `1080×1440` PNG |
| `做一套粉底羽化封面：1400元账单 / 砍掉4个会员 / 只留这1个，顺便检查 1:1 转发会不会裁字。` | 生成 4 尺寸 PNG 和一张叠加 `383×383` 虚线框的安全区检查图 |

手动运行示例：

```bash
python scripts/draft_to_xhs.py assets/sample_article.md -o out/cards.json --handle "@demo"
python scripts/check_xhs_deck.py out/cards.json
python scripts/render_xhs_cards.py out/cards.json -o out/preview.html --export-png out/pngs --wechat-cover out/wx_cover.png
python scripts/render_cover.py --line "1400元账单" --line "砍掉4个会员" --line "只留这1个" --skin pink-feather --sizes 900x383,200x200,1080x1260,1080x1920 --out-dir out/covers --safe-zone-guide out/cover_safe_zone.png
```

## 已合法整合的上游源码（MIT）

- [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills)（`MIT` · `bf1ff076e2`）：保留 `upstream/baoyu-skills/` 下的 `baoyu-xhs-images/`、`baoyu-cover-image/`、`baoyu-compress-image/` 与原版 `LICENSE`（详见 `upstream/UPSTREAM_MANIFEST.json`）。本仓主流程改为确定性 HTML/SVG→PNG 零生图 API 渲染，并新增 `ivory-serif`、3 肤色 4 尺寸封面安全区与 CTR 钩子打分。

## 常见问题与边界

**它不管什么？**
- 本地违禁词检查只是确定性规则过滤，不能替代小红书或微信平台的官方审核。
- 不内置任何 AI 生图 API，也不提供自动群发或绕过平台风控的脚本。

**本地怎么跑测试？**
```bash
python -m unittest discover -s tests -v
```

## 仓库结构

<details>
<summary><strong>展开查看完整目录</strong></summary>

```text
bananapai-xhs-cards/
├── SKILL.md
├── VERSION / CHANGELOG.md / LICENSE
├── manifest.json / agents/openai.yaml
├── assets/
│   ├── cards.schema.json              # 7 种卡片版式 Schema
│   ├── cards.example.json
│   └── sample_article.md              # 端到端测试样例长文
├── references/
│   ├── chart_taxonomy.md              # 版式选型表
│   ├── card_design_tokens.md
│   ├── xhs_copy_formula.md
│   └── banned_words.md
├── scripts/
│   ├── draft_to_xhs.py                # 长文 Markdown → cards.json
│   ├── check_xhs_deck.py              # 违禁词 / Emoji / 溯源门禁
│   ├── render_xhs_cards.py            # HTML 预览与 1080×1440 PNG 渲染
│   ├── render_cover.py                # 双肤色 4 尺寸封面 + 1:1 安全区图
│   └── gif_compress.py                # 两遍 FFmpeg 1.0x 原速 GIF 压制
├── docs/                              # 封面 SVG、工作流 GIF、安全区与图卡预览
└── tests/test_xhs_cards.py
```

</details>

## 同系列工具与协议

搭配使用：[bananapai-radar](https://github.com/zhengycsh/bananapai-radar)（找选题）· [bananapai-creator-rules](https://github.com/zhengycsh/bananapai-creator-rules)（5 条写作规则与词库）· [bananapai-gzh-writer](https://github.com/zhengycsh/bananapai-gzh-writer)（写公众号）· [bananapai-video-factory](https://github.com/zhengycsh/bananapai-video-factory)（2K 竖屏短视频）· [bananapai-creator-ops](https://github.com/zhengycsh/bananapai-creator-ops)（人设、契约与复盘）。

MIT License · Copyright (c) 2026 zhengycsh。理念参考详见 [ATTRIBUTION.md](./ATTRIBUTION.md)。
