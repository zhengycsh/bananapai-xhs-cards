---
name: xhs-card-studio
description: 把长文 Markdown 或草稿拆成 4–8 张纯白极简 3:4 小红书知识图卡（1080×1440 PNG，支持实拍图证 evidence 与上下对比 before_after 版式），并可一键生成双肤色 4 尺寸封面（#CE556C 粉底羽化与纯白极简，含 1:1 转发安全区校验图）和 1.0x 原速 GIF。零生图 API、零中文错别字。当用户需要小红书图卡、一鱼多吃、知识卡片、公众号封面或粉底羽化封面时使用。
---

# xhs-card-studio

不用调生图模型、不用担心中文错别字。把长文提炼成结构化 JSON，先过违禁词与溯源检查，再渲染成高清 `3:4` 图卡和 `4` 尺寸封面。

## 核心工作流

1. **按需读版式选型**：读取 `references/chart_taxonomy.md`，按内容关系选用 `cover`、`points`、`compare`、`flow`、`evidence`（单张真图）、`before_after`（上下真图对比）、`verdict`。
2. **蒸馏草稿为 JSON**：
   ```bash
   python scripts/draft_to_xhs.py assets/sample_article.md -o out/cards.json --handle "@demo"
   ```
3. **过硬门禁自检**（标题 ≤20 字、零 Emoji、零广告法绝对化词、零 AI 连接词、每卡必带 `source_ref`）：
   ```bash
   python scripts/check_xhs_deck.py out/cards.json
   ```
4. **渲染预览 HTML 与 1080×1440 高清 PNG**：
   ```bash
   python scripts/render_xhs_cards.py out/cards.json -o out/preview.html --export-png out/pngs --wechat-cover out/wx_cover.png
   ```
5. **生成 4 尺寸双肤色封面 + 1:1 转发安全区图**：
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
