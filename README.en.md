<p align="center">
  <img src="./docs/readme-cover.png" alt="XHS Card and Cover Studio" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v2.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <a href="./README.md">中文</a> · <strong>English</strong>
</p>

> Turn long-form Chinese Markdown drafts into crisp 3:4 pure-white Xiaohongshu knowledge cards (`1080×1440 PNG`) and dual-skin 4-size covers (`900×383`, `200×200`, `1080×1260`, `1080×1920`) with `1:1` share safe-zone checks — zero image-generation APIs, zero garbled CJK characters.

![Cover Safe Zone](./docs/cover_safe_zone.png)

## Features

- **7 card layouts**: `cover`, `points`, `compare`, `flow`, `evidence` (real screenshots), `before_after` (stacked real comparison), and `verdict`.
- **Balanced CJK wrapping**: `balance_cjk_title()` prevents orphaned single characters on card covers.
- **Dual-skin 4-size cover factory**: `pink-feather` (`#CE556C` feathered radial edges) and `pure-white`, with a `2.35:1 → 1:1` WeChat share safe-zone overlay.
- **Deterministic lint gates**: `≤20`-char title cap, zero system emojis, ad-law and AI-connector bans, mandatory `source_ref` on every card.
- **1.0x GIF compression helper**: two-pass FFmpeg `palettegen`/`paletteuse` (`440–480px`, `8–10fps`).

## Quick Install & Test

```text
Install this skill for me: https://github.com/zhengycsh/bananapai-xhs-cards
```

```bash
python scripts/draft_to_xhs.py assets/sample_article.md -o out/cards.json --handle "@demo"
python scripts/check_xhs_deck.py out/cards.json
python scripts/render_cover.py --line "1400元账单" --line "砍掉4个会员" --line "只留这1个" --skin pink-feather --sizes 900x383,200x200,1080x1260,1080x1920 --out-dir out/covers --safe-zone-guide out/cover_safe_zone.png
python -m unittest discover -s tests -v
```

Core JSON generation, validation, and interactive HTML preview require Python 3.9+ stdlib only. PNG export uses optional Playwright; GIF compression uses optional `ffmpeg`.

MIT License · Copyright (c) 2026 zhengycsh. See [ATTRIBUTION.md](./ATTRIBUTION.md).
