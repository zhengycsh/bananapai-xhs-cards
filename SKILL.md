---
name: xhs-card-studio
description: 把长文 Markdown 或草稿蒸馏成 4–8 张纯白极简 3:4 小红书知识图卡（1080×1440 PNG，支持实拍图证 evidence 与上下对比 before_after 版式），并可一键生成 3 肤色 4 尺寸封面（#CE556C 粉底羽化、ivory-editorial、pure-white，含 1:1 转发安全区校验图）和 1.0x 原速 GIF。零生图 API、零中文错别字。
---

# xhs-card-studio

**核心职责分工**：
- **Agent 负责蒸馏重写**：读完整篇原稿，按 `assets/cards.schema.json` 与 `references/chart_taxonomy.md` **亲手写出高质量 `cards.json`**——每张卡独立成句、零省略号 `…`、明确区分 `cover` / `evidence` / `before_after` / `compare` / `flow` / `points` / `verdict` 信息层级。
- **Python 脚本只管骨架、校验与渲染**：**严禁把 `draft_to_xhs.py` 的正则硬切结果直接当成品交付**；它仅用于生成可编辑空骨架（`--skeleton`）或提取原文锚点，把 Python 的强项留给 `check_xhs_deck.py` 校验和 `render_xhs_cards.py` 像素级渲染。

## 核心工作流

1. **按需读版式选型**：读取 `references/chart_taxonomy.md`，按内容关系选用 `cover`、`points`、`compare`、`flow`、`evidence`（单张真图）、`before_after`（上下真图对比）、`verdict`。
2. **由 Agent 蒸馏 `cards.json`（推荐）**：
   - 如有需要，可先用 `python scripts/draft_to_xhs.py assets/sample_article.md -o out/cards.skeleton.json --skeleton` 提取章节骨架与原文锚点；
   - 再由 Agent 逐张重写每张卡的标题与要点（每句完整、有反差、不带省略号截断、保留 `source_ref` 溯源），保存为 `out/cards.json`。
3. **过硬门禁自检**（标题 ≤20 字、零 Emoji、零广告法绝对化词、零 AI 连接词、每卡必带 `source_ref`、CTR `hook_score`）：
   ```bash
   python scripts/check_xhs_deck.py out/cards.json
   ```
4. **渲染预览 HTML 与 1080×1440 高清 PNG**：
   ```bash
   python scripts/render_xhs_cards.py out/cards.json -o out/preview.html --export-png out/pngs --wechat-cover out/wx_cover.png
   ```
5. **生成 4 尺寸 3 肤色封面 + 1:1 转发安全区图**：
   ```bash
   python scripts/render_cover.py --line "1400元账单" --line "砍掉4个会员" --line "只留这1个" --skin pink-feather --sizes 900x383,200x200,1080x1260,1080x1920 --out-dir out/covers --safe-zone-guide out/cover_safe_zone.png
   ```
6. **压制 1.0x 原速 GIF（如需动图）**：
   ```bash
   python scripts/gif_compress.py demo.mp4 out/demo.gif --start 00:00:02 --duration 2.5 --width 460 --fps 9
   ```

## 参考资料（按需读取）

- 版式选型：`references/chart_taxonomy.md`
- 视觉 Token：`references/card_design_tokens.md`
- 小红书文案公式：`references/xhs_copy_formula.md`
- 违禁词清单：`references/banned_words.md`
- 上游参考归档（已改名为 `UPSTREAM_SKILL.ref.md`）：`upstream/`
