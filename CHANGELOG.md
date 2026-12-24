# Changelog

## v2.0.0 (2026-12-24)

- **4 尺寸双肤色封面工厂**：新增 `scripts/render_cover.py`，支持 `pink-feather`（`#CE556C` 四边羽化无边框三行高对比大字）与 `pure-white`（纯白杂志极简）双皮肤，一键输出 `900×383`、`200×200`、`1080×1260`、`1080×1920` 四种尺寸及 `2.35:1 → 1:1` 转发安全区校验图。
- **实拍图证新布局**：`render_xhs_cards.py`、`check_xhs_deck.py` 与 `cards.schema.json` 新增 `evidence`（单张真图实证卡）和 `before_after`（上下实拍对比卡）两种版式，并加入中文标题均衡换行防孤字。
- **1.0x 原速 GIF 压制**：新增 `scripts/gif_compress.py`（两遍 FFmpeg `palettegen`/`paletteuse`，`440–480px / 8–10fps / 1.0x`）。
- **文档与样例补齐**：新增 `references/chart_taxonomy.md`、`assets/sample_article.md`、`README.en.md`、封面 SVG、动画流程图 `docs/workflow_xhs.gif` 与 `docs/cover_safe_zone.png`。

## v1.5.0 (2026-12-22)

- 初始纯白 3:4 知识图卡工厂，支持 3 套浅白主题、5 种布局、`source_ref` 溯源门禁与违禁词自检。
