#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency unit tests for bananapai-xhs-cards v2.0."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_xhs_deck  # noqa: E402
import draft_to_xhs  # noqa: E402
import gif_compress  # noqa: E402
import render_cover  # noqa: E402
import render_xhs_cards  # noqa: E402

TINY_PNG_URI = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class TestXhsCardsV2(unittest.TestCase):
    def test_example_deck_passes_zero_error_zero_warn(self):
        deck = json.loads((ROOT / "assets" / "cards.example.json").read_text(encoding="utf-8-sig"))
        errors, warnings = check_xhs_deck.check_deck(deck)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_negative_gate_catches_emoji_ad_law_and_missing_source(self):
        bad = {
            "deck_title": "bad",
            "xhs_title": "全网第一封神标题超过二十个字到底行不行啊哈",
            "theme": "editorial-white",
            "handle": "@demo",
            "cards": [
                {"layout": "cover", "title": "全网最强", "source_ref": ""},
                {"layout": "points", "title": "值得注意的是 🚀", "items": [{"icon": "check", "head": "@demo", "body": "ok"}], "source_ref": "x"},
                {"layout": "points", "title": "t3", "items": [{"icon": "bad", "head": "a", "body": "b"}], "source_ref": "x"},
                {"layout": "verdict", "title": "t4", "quote": "q", "source_ref": "x"},
            ],
        }
        errors, warnings = check_xhs_deck.check_deck(bad)
        self.assertGreaterEqual(len(errors), 6)
        self.assertTrue(any("Emoji" in e for e in errors))
        self.assertTrue(any("source_ref" in e for e in errors))
        self.assertGreaterEqual(len(warnings), 1)

    def test_draft_to_xhs_handles_bom_and_passes_gate(self):
        md = (ROOT / "assets" / "sample_article.md").read_text(encoding="utf-8-sig")
        deck = draft_to_xhs.build_deck(md, "@tester", "sage-note", 6)
        errors, _ = check_xhs_deck.check_deck(deck)
        self.assertEqual(errors, [])

    def test_evidence_and_before_after_layouts_render_and_validate(self):
        deck = {
            "deck_title": "实拍测试",
            "xhs_title": "真图对照测试",
            "theme": "editorial-white",
            "handle": "@demo",
            "cards": [
                {"layout": "cover", "title": "1400元账单：只留1个", "stat": "80%", "stat_label": "省下预算", "source_ref": "第1段"},
                {"layout": "evidence", "title": "真实截图证", "image_url": TINY_PNG_URI, "caption": "一张脱敏扣费截图", "source_ref": "第2段"},
                {
                    "layout": "before_after",
                    "title": "改前改后对比",
                    "before_image_url": TINY_PNG_URI,
                    "before_label": "旧版",
                    "after_image_url": TINY_PNG_URI,
                    "after_label": "新版",
                    "source_ref": "第3段",
                },
                {"layout": "verdict", "title": "一句实话", "quote": "先把顺手的用透。", "source_ref": "第4段"},
            ],
        }
        errs, warns = check_xhs_deck.check_deck(deck)
        self.assertEqual(errs, [], f"Unexpected errors: {errs}")
        self.assertEqual(warns, [], f"Unexpected warnings: {warns}")
        html_out = render_xhs_cards.build_preview_html(deck)
        self.assertIn("c-ev-frame", html_out)
        self.assertIn("c-ba-stack", html_out)
        self.assertIn("<br>", render_xhs_cards.balance_cjk_title("1400元账单：只留1个", max_line=8))

    def test_render_cover_dual_skin_and_safe_zone_geometry(self):
        pink = render_cover.build_cover_html(["1400元账单", "砍掉4个会员", "只留这1个"], skin="pink-feather", width=900, height=383, show_safe_zone=True)
        self.assertIn("#CE556C", pink)
        self.assertIn("1:1 转发安全区", pink)
        self.assertIn("left:258.5px", pink)
        white = render_cover.build_cover_html(["1400元账单"], skin="pure-white", width=1080, height=1920)
        self.assertIn("background:#FFFFFF", white)
        self.assertEqual(set(render_cover.SIZES), {"900x383", "200x200", "1080x1260", "1080x1920"})

    def test_gif_compress_missing_file(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gif_compress.py"), "missing.mp4", "out.gif"], capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(callable(gif_compress.main))

    def test_v2_docs_exist(self):
        for rel in ["VERSION", "CHANGELOG.md", "README.en.md", "agents/openai.yaml", "references/chart_taxonomy.md", "assets/sample_article.md", "docs/readme-cover.svg"]:
            self.assertTrue((ROOT / rel).is_file(), f"Missing {rel}")

    def test_ivory_serif_theme_and_cover_hook_scorer(self):
        deck = json.loads((ROOT / "assets" / "cards.example.json").read_text(encoding="utf-8-sig"))
        html_out = render_xhs_cards.build_preview_html(deck, theme_override="ivory-serif")
        self.assertIn("#FAF8F4", html_out)
        self.assertIn("c-stat-track", html_out)
        hook = check_xhs_deck.score_cover_hook(deck)
        self.assertGreaterEqual(hook["score"], 75)
        cov = render_cover.build_cover_html(["1400元", "砍掉4个", "只留1个"], skin="ivory-editorial", width=900, height=383, show_safe_zone=True)
        self.assertIn("#FAF8F4", cov)
        self.assertIn("1:1 转发安全区", cov)


if __name__ == "__main__":
    unittest.main()
