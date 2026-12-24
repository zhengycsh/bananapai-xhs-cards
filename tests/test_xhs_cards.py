#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency unit tests for bananapai-xhs-cards v1.2."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_xhs_deck  # noqa: E402
import draft_to_xhs  # noqa: E402
import render_xhs_cards  # noqa: E402


class TestXhsCards(unittest.TestCase):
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
        md = "\ufeff# 普通人用AI省时间的3个习惯\n\n导语内容够长。\n\n## 常见误区 vs 省心做法\n- 乱开年卡\n- 盲追热搜\n- 固定主力\n- 核对出处\n\n## 操作步骤\n- 列账单：查最近扣费\n- 留主力：用满七天\n- 测瓶颈：看真缺口\n"
        deck = draft_to_xhs.build_deck(md, "@tester", "sage-note", 6)
        self.assertEqual(deck["xhs_title"], "普通人用AI省时间的3个习惯")
        errors, _ = check_xhs_deck.check_deck(deck)
        self.assertEqual(errors, [])

    def test_render_html_contains_all_three_themes_and_wechat_cover(self):
        deck = json.loads((ROOT / "assets" / "cards.example.json").read_text(encoding="utf-8-sig"))
        html_out = render_xhs_cards.build_preview_html(deck)
        for tid in ("editorial-white", "slate-graphite", "sage-note"):
            self.assertIn(tid, html_out)
        self.assertIn("wx-cover", html_out)


if __name__ == "__main__":
    unittest.main()
