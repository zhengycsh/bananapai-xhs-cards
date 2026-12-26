#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render pure-white 3:4 Xiaohongshu knowledge cards as an interactive HTML deck preview,
and optionally export crisp 1080x1440 PNG cards + a 900x383 WeChat cover via Playwright.

HTML generation is 100% zero-dependency (stdlib only).
Zero AI image generation. Zero external CDNs. Zero system emojis.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Dict, List, Optional


THEMES: Dict[str, Dict[str, str]] = {
    "editorial-white": {
        "label": "绯红杂志白",
        "bg": "#FFFFFF",
        "surface": "#F8FAFC",
        "surface_alt": "#F4F4F5",
        "ink": "#111827",
        "ink_soft": "#374151",
        "muted": "#6B7280",
        "line": "#E5E7EB",
        "line_strong": "#111827",
        "accent": "#DC2626",
        "accent_soft": "#FEF2F2",
        "accent_ink": "#FFFFFF",
    },
    "slate-graphite": {
        "label": "石墨建筑白",
        "bg": "#FFFFFF",
        "surface": "#F4F4F5",
        "surface_alt": "#FAFAFA",
        "ink": "#09090B",
        "ink_soft": "#27272A",
        "muted": "#71717A",
        "line": "#E4E4E7",
        "line_strong": "#09090B",
        "accent": "#18181B",
        "accent_soft": "#F4F4F5",
        "accent_ink": "#FFFFFF",
    },
    "sage-note": {
        "label": "黛青笔记白",
        "bg": "#FFFFFF",
        "surface": "#F8FAFC",
        "surface_alt": "#F1F5F9",
        "ink": "#0F172A",
        "ink_soft": "#334155",
        "muted": "#64748B",
        "line": "#E2E8F0",
        "line_strong": "#0F172A",
        "accent": "#0F766E",
        "accent_soft": "#F0FDFA",
        "accent_ink": "#FFFFFF",
    },
    "ivory-serif": {
        "label": "米纸画报衬线",
        "bg": "#FAF8F4",
        "surface": "#F3EFE8",
        "surface_alt": "#FFFFFF",
        "ink": "#141413",
        "ink_soft": "#3D3C38",
        "muted": "#7A776F",
        "line": "#E3DED4",
        "line_strong": "#141413",
        "accent": "#B91C1C",
        "accent_soft": "#FCF2F2",
        "accent_ink": "#FFFFFF",
    },
}

ICONS: Dict[str, str] = {
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "wallet": '<path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "trending": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "sparkles": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
    "arrow-right": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "arrow-down": '<line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
}


def svg_icon(name: str, size: int = 28, stroke: str = "currentColor", width: float = 1.9) -> str:
    body = ICONS.get(name, ICONS["check"])
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{body}</svg>'
    )


def e(val: object) -> str:
    return html.escape(str(val or ""))


def balance_cjk_title(raw: object, max_line: int = 10) -> str:
    """Insert natural soft break to prevent orphan 1-char last lines in Chinese card titles."""
    txt = str(raw or "").strip()
    if len(txt) <= max_line or "\n" in txt:
        return e(txt)
    # Prefer breaking at Chinese punctuation near the middle
    mid = len(txt) // 2
    best = -1
    for i in range(max(2, mid - 3), min(len(txt) - 2, mid + 4)):
        if txt[i] in "：，、！？；":
            best = i + 1
            break
    if best == -1 and len(txt) > max_line + 1:
        best = mid
    if best > 0 and len(txt) - best >= 2:
        return f"{e(txt[:best])}<br>{e(txt[best:])}"
    return e(txt)


def render_card_html(card: Dict[str, object], idx: int, total: int, deck: Dict[str, object]) -> str:
    layout = str(card.get("layout", "points"))
    eyebrow = e(card.get("eyebrow", ""))
    title = e(card.get("title", ""))
    deck_title = e(deck.get("deck_title", ""))
    handle = e(deck.get("handle", ""))
    footer_note = e(deck.get("footer_note", "收藏备用，按需对照执行"))
    pg = f"{idx:02d} / {total:02d}"

    masthead = (
        '<div class="c-top">'
        f'  <span class="c-eyebrow"><span class="c-dot"></span>{eyebrow}</span>'
        f'  <span class="c-page">{pg}</span>'
        '</div>'
    )

    if layout == "cover":
        subtitle = e(card.get("subtitle", ""))
        stat = e(card.get("stat", ""))
        stat_label = e(card.get("stat_label", ""))
        note = e(card.get("note", "滑看完整清单"))
        stat_block = ""
        if stat:
            # Architectural hairline editorial metric block with crisp proportional fill bar
            stat_block = (
                '<div class="c-hero-stat">'
                '  <div class="c-stat-top">'
                f'    <div class="c-stat-num">{stat}</div>'
                f'    <div class="c-stat-right">'
                f'      <div class="c-stat-label">{stat_label}</div>'
                f'      <div class="c-stat-note">{note}</div>'
                '    </div>'
                '  </div>'
                '  <div class="c-stat-track"><div class="c-stat-fill"></div></div>'
                '</div>'
            )
        # Handle appears ONLY on card 01
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-handle">{handle}</span>'
            f'  <span class="c-swipe">左滑阅读 {svg_icon("arrow-right", 22, "currentColor", 2.1)}</span>'
            '</div>'
        )
        title_len = len(str(card.get("title", "")))
        t_cls = "c-cover-title c-cover-title-sm" if title_len >= 13 else "c-cover-title"
        balanced_t = balance_cjk_title(card.get("title", ""), max_line=8 if title_len < 13 else 10)
        body = (
            '<div class="c-body c-cover-body">'
            '  <div class="c-cover-rule"></div>'
            f'  <h1 class="{t_cls}">{balanced_t}</h1>'
            f'  <p class="c-cover-sub">{subtitle}</p>'
            f'  {stat_block}'
            '</div>'
        )
    elif layout == "points":
        items = list(card.get("items") or [])  # type: ignore[arg-type]
        rows = []
        for j, it in enumerate(items, start=1):
            ic = str(it.get("icon", "check"))
            rows.append(
                '<div class="c-point-row">'
                f'  <div class="c-icon-box">{svg_icon(ic, 32, "var(--accent)", 1.9)}</div>'
                '  <div class="c-point-copy">'
                f'    <div class="c-point-head"><span class="c-pnum">0{j}</span>{e(it.get("head", ""))}</div>'
                f'    <div class="c-point-body">{e(it.get("body", ""))}</div>'
                '  </div>'
                '</div>'
            )
        body = (
            '<div class="c-body">'
            f'  <h2 class="c-title{" c-title-compact" if len(items) >= 5 else ""}">{title}</h2>'
            f'  <div class="c-point-list{" c-point-list-compact" if len(items) >= 5 else ""}">{"".join(rows)}</div>'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{deck_title}</span>'
            f'  <span class="c-swipe">{svg_icon("arrow-right", 22, "currentColor", 2.0)}</span>'
            '</div>'
        )
    elif layout == "compare":
        left_items = "".join(
            f'<li><span class="c-li-ic c-li-bad">{svg_icon("x", 22, "#6B7280", 2.2)}</span><span>{e(x)}</span></li>'
            for x in (card.get("left_items") or [])  # type: ignore[arg-type]
        )
        right_items = "".join(
            f'<li><span class="c-li-ic c-li-good">{svg_icon("check", 22, "var(--accent)", 2.4)}</span><span>{e(x)}</span></li>'
            for x in (card.get("right_items") or [])  # type: ignore[arg-type]
        )
        verdict = e(card.get("verdict_stat", ""))
        verdict_html = f'<div class="c-cmp-verdict">{verdict}</div>' if verdict else ""
        body = (
            '<div class="c-body">'
            f'  <h2 class="c-title">{title}</h2>'
            '  <div class="c-cmp-stack">'
            '    <div class="c-cmp-box c-cmp-old">'
            f'      <div class="c-cmp-label">{e(card.get("left_label", "常见误区"))}</div>'
            f'      <ul>{left_items}</ul>'
            '    </div>'
            f'    <div class="c-cmp-arrow">{svg_icon("arrow-down", 28, "var(--accent)", 2.2)}</div>'
            '    <div class="c-cmp-box c-cmp-new">'
            f'      <div class="c-cmp-label c-cmp-label-new">{e(card.get("right_label", "推荐做法"))}</div>'
            f'      <ul>{right_items}</ul>'
            '    </div>'
            f'    {verdict_html}'
            '  </div>'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{deck_title}</span>'
            f'  <span class="c-swipe">{svg_icon("arrow-right", 22, "currentColor", 2.0)}</span>'
            '</div>'
        )
    elif layout == "flow":
        steps = list(card.get("steps") or [])  # type: ignore[arg-type]
        rows = []
        for j, st in enumerate(steps, start=1):
            out = e(st.get("output", ""))
            pill = f'<span class="c-step-pill">{out}</span>' if out else ""
            is_last = " c-step-last" if j == len(steps) else ""
            rows.append(
                f'<div class="c-step{is_last}">'
                f'  <div class="c-step-rail"><span class="c-step-dot">{j}</span><span class="c-step-line"></span></div>'
                '  <div class="c-step-card">'
                f'    <div class="c-step-top"><span class="c-step-title">{e(st.get("title", ""))}</span>{pill}</div>'
                f'    <div class="c-step-detail">{e(st.get("detail", ""))}</div>'
                '  </div>'
                '</div>'
            )
        body = (
            '<div class="c-body">'
            f'  <h2 class="c-title">{title}</h2>'
            f'  <div class="c-flow-list">{"".join(rows)}</div>'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{deck_title}</span>'
            f'  <span class="c-swipe">{svg_icon("arrow-right", 22, "currentColor", 2.0)}</span>'
            '</div>'
        )
    elif layout == "evidence":
        img_url = e(card.get("image_url", ""))
        cap = e(card.get("caption", ""))
        note = e(card.get("note", ""))
        note_html = f'<div class="c-ev-note">{note}</div>' if note else ""
        body = (
            '<div class="c-body">'
            f'  <h2 class="c-title">{title}</h2>'
            '  <div class="c-ev-frame">'
            f'    <img src="{img_url}" alt="{cap or title}" />'
            '  </div>'
            f'  <p class="c-ev-cap">{cap}</p>'
            f'  {note_html}'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{deck_title}</span>'
            f'  <span class="c-swipe">{svg_icon("arrow-right", 22, "currentColor", 2.0)}</span>'
            '</div>'
        )
    elif layout == "before_after":
        b_url = e(card.get("before_image_url", ""))
        a_url = e(card.get("after_image_url", ""))
        b_lbl = e(card.get("before_label", "改前"))
        a_lbl = e(card.get("after_label", "改后"))
        note = e(card.get("note", ""))
        note_html = f'<div class="c-ev-note">{note}</div>' if note else ""
        body = (
            '<div class="c-body">'
            f'  <h2 class="c-title c-title-compact">{title}</h2>'
            '  <div class="c-ba-stack">'
            '    <div class="c-ba-card c-ba-before">'
            f'      <div class="c-ba-tag">{b_lbl}</div>'
            f'      <img src="{b_url}" alt="{b_lbl}" />'
            '    </div>'
            f'    <div class="c-cmp-arrow">{svg_icon("arrow-down", 26, "var(--accent)", 2.2)}</div>'
            '    <div class="c-ba-card c-ba-after">'
            f'      <div class="c-ba-tag c-ba-tag-after">{a_lbl}</div>'
            f'      <img src="{a_url}" alt="{a_lbl}" />'
            '    </div>'
            '  </div>'
            f'  {note_html}'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{deck_title}</span>'
            f'  <span class="c-swipe">{svg_icon("arrow-right", 22, "currentColor", 2.0)}</span>'
            '</div>'
        )
    else:  # verdict
        quote = e(card.get("quote", ""))
        takeaways = list(card.get("takeaways") or [])  # type: ignore[arg-type]
        tk_html = "".join(
            '<div class="c-tk-col">'
            f'  <div class="c-tk-head">{e(t.get("head", ""))}</div>'
            f'  <div class="c-tk-body">{e(t.get("body", ""))}</div>'
            '</div>'
            for t in takeaways[:2]
        )
        cta = e(card.get("cta", ""))
        cta_html = (
            '<div class="c-cta-box">'
            f'  <span class="c-cta-ic">{svg_icon("message", 28, "var(--accent)", 1.9)}</span>'
            f'  <span>{cta}</span>'
            '</div>'
        ) if cta else ""
        body = (
            '<div class="c-body c-verdict-body">'
            f'  <h2 class="c-title">{title}</h2>'
            f'  <div class="c-quote-block"><p>{quote}</p></div>'
            f'  <div class="c-tk-grid">{tk_html}</div>'
            f'  {cta_html}'
            '</div>'
        )
        footer = (
            '<div class="c-foot">'
            f'  <span class="c-meta">{footer_note}</span>'
            '  <span class="c-end-mark">END</span>'
            '</div>'
        )

    return (
        f'<article class="xhs-card" data-idx="{idx}" data-layout="{layout}">'
        f'  {masthead}'
        f'  {body}'
        f'  {footer}'
        '</article>'
    )


def render_wechat_cover_html(deck: Dict[str, object]) -> str:
    c0 = (deck.get("cards") or [{}])[0]  # type: ignore[index]
    eyebrow = e(c0.get("eyebrow", "精选指南"))
    title = e(c0.get("title", deck.get("deck_title", "")))
    subtitle = e(c0.get("subtitle", ""))
    stat = e(c0.get("stat", ""))
    stat_label = e(c0.get("stat_label", ""))
    handle = e(deck.get("handle", ""))
    return (
        '<div class="wx-cover" id="wx-cover">'
        '  <div class="wx-left">'
        f'    <div class="wx-eyebrow"><span class="c-dot"></span>{eyebrow}</div>'
        f'    <div class="wx-title">{title}</div>'
        f'    <div class="wx-sub">{subtitle}</div>'
        f'    <div class="wx-handle">{handle}</div>'
        '  </div>'
        '  <div class="wx-right">'
        f'    <div class="wx-stat">{stat}</div>'
        f'    <div class="wx-stat-label">{stat_label}</div>'
        '  </div>'
        '</div>'
    )


CARD_CSS = r"""
.xhs-card {
  width: 1080px;
  height: 1440px;
  background: var(--bg);
  color: var(--ink);
  display: flex;
  flex-direction: column;
  padding: 64px 76px 52px;
  box-sizing: border-box;
  font-family: "PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans SC", system-ui, sans-serif;
  position: relative;
  overflow: hidden;
  border: 1px solid var(--line);
}
.xhs-card::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 8px;
  background: var(--accent);
}
.c-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 26px;
  border-bottom: 1.5px solid var(--line);
  flex-shrink: 0;
}
.c-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--ink_soft);
}
.c-dot {
  width: 12px; height: 12px;
  background: var(--accent);
  display: inline-block;
  border-radius: 2px;
}
.c-page {
  font-family: "DIN Alternate", "Inter", "SF Pro Display", "Segoe UI", ui-sans-serif, sans-serif;
  font-variant-numeric: tabular-nums;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--muted);
}
.c-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  padding: 58px 0 36px;
  min-height: 0;
}
.c-cover-body {
  justify-content: center;
  padding-top: 24px;
}
.c-cover-rule {
  width: 96px;
  height: 8px;
  background: var(--accent);
  margin-bottom: 44px;
}
.c-cover-title {
  font-family: Georgia, "Noto Serif SC", "Songti SC", "PingFang SC", serif;
  font-size: 98px;
  font-weight: 900;
  line-height: 1.15;
  letter-spacing: -0.025em;
  margin: 0 0 36px;
  color: var(--ink);
  word-break: keep-all;
  overflow-wrap: break-word;
}
.c-cover-title-sm {
  font-size: 74px;
  line-height: 1.22;
}
.c-cover-sub {
  font-size: 35px;
  line-height: 1.6;
  color: var(--ink_soft);
  margin: 0 0 92px;
  font-weight: 400;
  max-width: 860px;
}
.c-hero-stat {
  display: flex;
  flex-direction: column;
  gap: 26px;
  background: transparent;
  border-top: 2px solid var(--line_strong);
  border-bottom: 1.5px solid var(--line);
  padding: 40px 0 36px;
}
.c-stat-top {
  display: flex;
  align-items: center;
  gap: 40px;
}
.c-stat-num {
  font-family: Georgia, "DIN Alternate", "Inter", serif;
  font-variant-numeric: tabular-nums;
  font-size: 94px;
  font-weight: 900;
  color: var(--accent);
  line-height: 0.96;
  white-space: nowrap;
  letter-spacing: -0.035em;
}
.c-stat-track {
  width: 100%;
  height: 8px;
  background: var(--line);
  border-radius: 99px;
  overflow: hidden;
}
.c-stat-fill {
  width: 78%;
  height: 100%;
  background: var(--accent);
  border-radius: 99px;
}
.c-stat-right {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.c-stat-label {
  font-size: 30px;
  font-weight: 700;
  color: var(--ink);
}
.c-stat-note {
  font-size: 24px;
  color: var(--muted);
}
.c-title {
  font-size: 62px;
  font-weight: 900;
  line-height: 1.2;
  letter-spacing: -0.025em;
  margin: 0 0 54px;
  color: var(--ink);
}
.c-point-list {
  display: flex;
  flex-direction: column;
  flex: 1;
  justify-content: space-evenly;
}
.c-title-compact { font-size: 52px; margin-bottom: 30px; }
.c-point-list-compact .c-point-row { padding: 20px 0; }
.c-point-list-compact .c-point-head { font-size: 29px; margin-bottom: 6px; }
.c-point-list-compact .c-point-body { font-size: 24px; line-height: 1.45; }
.c-point-row {
  display: flex;
  align-items: flex-start;
  gap: 30px;
  padding: 34px 0;
  border-top: 1.5px solid var(--line);
}
.c-point-row:last-child {
  border-bottom: 1.5px solid var(--line);
}
.c-icon-box {
  width: 66px;
  height: 66px;
  border: 1.5px solid var(--line);
  background: var(--accent_soft);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 4px;
}
.c-point-copy {
  flex: 1;
  min-width: 0;
}
.c-point-head {
  font-size: 34px;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 12px;
  display: flex;
  align-items: baseline;
  gap: 14px;
}
.c-pnum {
  font-family: "DIN Alternate", "Inter", sans-serif;
  font-variant-numeric: tabular-nums;
  font-size: 26px;
  font-weight: 800;
  color: var(--accent);
}
.c-point-body {
  font-size: 28px;
  line-height: 1.55;
  color: var(--ink_soft);
}
.c-cmp-stack {
  display: flex;
  flex-direction: column;
  gap: 20px;
  flex: 1;
  justify-content: center;
}
.c-cmp-box {
  padding: 38px 42px;
  border-radius: 10px;
}
.c-cmp-old {
  background: var(--surface);
  border: 1.5px solid var(--line);
}
.c-cmp-new {
  background: var(--bg);
  border: 2px solid var(--line_strong);
  border-left: 8px solid var(--accent);
}
.c-cmp-label {
  font-size: 24px;
  font-weight: 800;
  letter-spacing: 0.06em;
  color: var(--muted);
  margin-bottom: 24px;
}
.c-cmp-label-new {
  color: var(--accent);
}
.c-cmp-box ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.c-cmp-box li {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  font-size: 28px;
  line-height: 1.48;
  color: var(--ink_soft);
}
.c-cmp-new li {
  color: var(--ink);
  font-weight: 600;
}
.c-li-ic {
  margin-top: 7px;
  flex-shrink: 0;
  display: flex;
}
.c-cmp-arrow {
  display: flex;
  justify-content: center;
  padding: 4px 0;
}
.c-cmp-verdict {
  margin-top: 18px;
  background: var(--accent_soft);
  border: 1.5px solid var(--line);
  border-radius: 8px;
  padding: 24px 30px;
  font-size: 27px;
  font-weight: 800;
  color: var(--accent);
  text-align: center;
}
.c-flow-list {
  display: flex;
  flex-direction: column;
  flex: 1;
  justify-content: space-between;
  padding-top: 8px;
}
.c-step {
  display: flex;
  gap: 30px;
  flex: 1;
  min-height: 0;
}
.c-step-rail {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
  width: 56px;
}
.c-step-dot {
  width: 56px;
  height: 56px;
  border-radius: 999px;
  background: var(--ink);
  color: #FFFFFF;
  font-family: "DIN Alternate", "Inter", sans-serif;
  font-size: 28px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.c-step:first-child .c-step-dot {
  background: var(--accent);
}
.c-step-line {
  width: 2.5px;
  flex: 1;
  background: var(--line);
  margin: 12px 0;
}
.c-step-last .c-step-line {
  display: none;
}
.c-step-card {
  flex: 1;
  padding: 6px 0 38px;
  border-bottom: 1px dashed var(--line);
}
.c-step-last .c-step-card {
  border-bottom: none;
  padding-bottom: 0;
}
.c-step-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 14px;
}
.c-step-title {
  font-size: 36px;
  font-weight: 800;
  color: var(--ink);
}
.c-step-pill {
  font-size: 21px;
  font-weight: 700;
  color: var(--accent);
  background: var(--accent_soft);
  border: 1.5px solid var(--line);
  padding: 7px 16px;
  border-radius: 999px;
  white-space: nowrap;
}
.c-step-detail {
  font-size: 28px;
  line-height: 1.55;
  color: var(--ink_soft);
}
.c-verdict-body {
  justify-content: center;
  gap: 54px;
}
.c-verdict-body .c-title {
  margin-bottom: 0;
}
.c-quote-block {
  border-left: 8px solid var(--accent);
  padding: 16px 0 16px 40px;
}
.c-quote-block p {
  font-family: Georgia, "Noto Serif SC", "Songti SC", "PingFang SC", serif;
  font-size: 48px;
  font-weight: 800;
  line-height: 1.5;
  letter-spacing: -0.015em;
  color: var(--ink);
  margin: 0;
}
.c-tk-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 36px;
}
.c-tk-col {
  border-top: 3px solid var(--ink);
  padding-top: 24px;
}
.c-tk-head {
  font-size: 26px;
  font-weight: 800;
  color: var(--accent);
  margin-bottom: 14px;
  letter-spacing: 0.04em;
}
.c-tk-body {
  font-size: 28px;
  line-height: 1.55;
  color: var(--ink_soft);
}
.c-cta-box {
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--surface);
  border: 1.5px solid var(--line);
  padding: 30px 34px;
  border-radius: 10px;
  font-size: 28px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.45;
}
.c-cta-ic {
  display: flex;
  flex-shrink: 0;
}
.c-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 26px;
  border-top: 1.5px solid var(--line);
  flex-shrink: 0;
}
.c-handle {
  font-size: 26px;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: 0.02em;
}
.c-meta {
  font-size: 22px;
  font-weight: 500;
  color: var(--muted);
}
.c-swipe {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 22px;
  font-weight: 700;
  color: var(--ink_soft);
}
.c-end-mark {
  font-family: "DIN Alternate", "Inter", sans-serif;
  font-size: 22px;
  font-weight: 800;
  letter-spacing: 0.16em;
  color: var(--accent);
}
/* 900x383 WeChat Cover */
.wx-cover {
  width: 900px;
  height: 383px;
  background: var(--bg);
  color: var(--ink);
  display: flex;
  box-sizing: border-box;
  border: 1px solid var(--line);
  position: relative;
  overflow: hidden;
  font-family: "PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans SC", system-ui, sans-serif;
}
.wx-cover::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 6px;
  background: var(--accent);
}
.wx-left {
  flex: 1;
  padding: 40px 44px 34px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.wx-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--muted);
  margin-bottom: 18px;
}
.wx-eyebrow .c-dot { width: 9px; height: 9px; }
.wx-title {
  font-size: 50px;
  font-weight: 900;
  line-height: 1.15;
  letter-spacing: -0.025em;
  color: var(--ink);
  margin-bottom: 14px;
}
.wx-sub {
  font-size: 19px;
  line-height: 1.48;
  color: var(--ink_soft);
  max-width: 500px;
}
.wx-handle {
  margin-top: 22px;
  font-size: 15px;
  font-weight: 700;
  color: var(--muted);
}
.wx-right {
  width: 280px;
  background: var(--surface);
  border-left: 1.5px solid var(--line);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 28px;
  text-align: center;
}
.wx-stat {
  font-family: "DIN Alternate", "Inter", "PingFang SC", sans-serif;
  font-variant-numeric: tabular-nums;
  font-size: 62px;
  font-weight: 900;
  color: var(--accent);
  line-height: 1;
  margin-bottom: 12px;
}
.wx-stat-label {
  font-size: 17px;
  font-weight: 700;
  color: var(--ink_soft);
  line-height: 1.4;
}
.c-cover-title, .c-title { text-wrap: balance; }
.c-ev-frame {
  background: var(--surface);
  border: 1.5px solid var(--line);
  border-radius: 12px;
  padding: 18px;
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.c-ev-frame img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 6px;
}
.c-ev-cap {
  margin: 26px 0 0;
  font-size: 30px;
  font-weight: 700;
  line-height: 1.48;
  color: var(--ink);
}
.c-ev-note {
  margin-top: 16px;
  background: var(--accent_soft);
  border-left: 6px solid var(--accent);
  padding: 18px 24px;
  font-size: 25px;
  color: var(--ink_soft);
  line-height: 1.45;
}
.c-ba-stack {
  display: flex;
  flex-direction: column;
  gap: 14px;
  flex: 1;
  min-height: 0;
}
.c-ba-card {
  flex: 1;
  min-height: 0;
  border: 1.5px solid var(--line);
  border-radius: 12px;
  padding: 14px;
  background: var(--surface);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.c-ba-after {
  background: var(--bg);
  border: 2px solid var(--line_strong);
}
.c-ba-card img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 6px;
}
.c-ba-tag {
  position: absolute;
  top: 14px;
  left: 14px;
  background: var(--ink_soft);
  color: #FFFFFF;
  font-size: 20px;
  font-weight: 800;
  padding: 5px 14px;
  border-radius: 6px;
}
.c-ba-tag-after {
  background: var(--accent);
}
"""


def theme_css_vars(theme_id: str) -> str:
    t = THEMES.get(theme_id, THEMES["editorial-white"])
    return ";".join(f"--{k}:{v}" for k, v in t.items() if k != "label")


def build_preview_html(deck: Dict[str, object], caption: str = "", theme_override: str = "") -> str:
    theme_id = theme_override or str(deck.get("theme", "editorial-white"))
    if theme_id not in THEMES:
        theme_id = "editorial-white"
    cards = list(deck.get("cards") or [])  # type: ignore[arg-type]
    total = len(cards)
    wx_markup = render_wechat_cover_html(deck)

    theme_buttons = "".join(
        f'<button class="t-btn{" active" if tid == theme_id else ""}" data-theme="{tid}">'
        f'<span class="t-swatch" style="background:{THEMES[tid]["accent"]}"></span>{THEMES[tid]["label"]}</button>'
        for tid in THEMES
    )
    trace_rows = "".join(
        f'<tr><td>{i:02d}</td><td><code>{e(c.get("layout",""))}</code></td>'
        f'<td>{e(c.get("title",""))}</td><td>{e(c.get("source_ref",""))}</td></tr>'
        for i, c in enumerate(cards, start=1)
    )
    caption_section = ""
    if caption.strip():
        caption_section = (
            '<section class="panel">'
            '  <div class="panel-head"><h2>配套小红书配文</h2>'
            '  <button class="act-btn" id="copy-caption">一键复制配文</button></div>'
            f'  <pre id="caption-text" class="cap-box">{e(caption.strip())}</pre>'
            '</section>'
        )

    themes_json = json.dumps(THEMES, ensure_ascii=False)
    deck_json_esc = html.escape(json.dumps(deck, ensure_ascii=False, indent=2))
    xhs_title = e(deck.get("xhs_title", deck.get("deck_title", "")))

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{xhs_title} — 小红书纯白极简图卡预览</title>
<style>
:root {{
  {theme_css_vars(theme_id)};
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: #F8FAFC;
  color: #111827;
  font-family: "PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei UI", "Microsoft YaHei", system-ui, sans-serif;
}}
header {{
  background: #FFFFFF;
  border-bottom: 1px solid #E5E7EB;
  padding: 20px 32px;
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}}
.hd-left h1 {{
  margin: 0 0 4px;
  font-size: 20px;
  font-weight: 800;
  color: #111827;
}}
.hd-sub {{
  font-size: 13px;
  color: #6B7280;
}}
.hd-tools {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}}
.t-btn, .act-btn {{
  appearance: none;
  background: #FFFFFF;
  border: 1px solid #D1D5DB;
  color: #111827;
  padding: 7px 14px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 7px;
}}
.t-btn.active {{
  border-color: #111827;
  background: #111827;
  color: #FFFFFF;
}}
.t-swatch {{
  width: 9px; height: 9px; border-radius: 2px; display: inline-block;
}}
main {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 28px 32px 64px;
  display: flex;
  flex-direction: column;
  gap: 28px;
}}
.grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 24px;
}}
.card-slot {{
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.slot-meta {{
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #6B7280;
  font-weight: 600;
}}
.card-scale {{
  width: 360px;
  height: 480px;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 2px 14px rgba(15, 23, 42, 0.06);
  background: #FFFFFF;
}}
.card-scale .xhs-card {{
  transform: scale(0.333333);
  transform-origin: top left;
}}
.panel {{
  background: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 10px;
  padding: 22px 26px;
}}
.panel-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}}
.panel h2 {{
  margin: 0;
  font-size: 16px;
  font-weight: 800;
  color: #111827;
}}
.wx-wrap {{
  overflow-x: auto;
  padding-bottom: 4px;
}}
.wx-wrap .wx-cover {{
  box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
  border-radius: 6px;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}}
th, td {{
  text-align: left;
  padding: 10px 12px;
  border-bottom: 1px solid #F1F5F9;
}}
th {{
  color: #6B7280;
  font-weight: 700;
  background: #F8FAFC;
}}
code {{
  background: #F3F4F6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}}
.cap-box {{
  margin: 0;
  white-space: pre-wrap;
  line-height: 1.7;
  font-size: 14px;
  background: #F8FAFC;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  padding: 16px 18px;
  font-family: inherit;
}}
.toast {{
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: #111827;
  color: #FFFFFF;
  padding: 10px 16px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.2s ease;
}}
.toast.show {{ opacity: 1; }}
{CARD_CSS}
</style>
</head>
<body>
<header>
  <div class="hd-left">
    <h1>{xhs_title}</h1>
    <div class="hd-sub">共 {total} 张 3:4 图卡（1080×1440）· 纯白极简 · 零生图 API · 同步预览 900×383 公众号封面</div>
  </div>
  <div class="hd-tools">
    {theme_buttons}
    <button class="act-btn" id="copy-json">复制 cards.json</button>
  </div>
</header>
<main>
  <section class="grid">
    {"".join(
        f'<div class="card-slot"><div class="slot-meta"><span>卡片 {i:02d} · {e(c.get("layout",""))}</span><span>1080 × 1440 px</span></div>'
        f'<div class="card-scale">{render_card_html(c, i, total, deck)}</div></div>'
        for i, c in enumerate(cards, start=1)
    )}
  </section>

  <section class="panel">
    <div class="panel-head"><h2>一鱼多吃：同步衍生公众号封面（900 × 383）</h2></div>
    <div class="wx-wrap">{wx_markup}</div>
  </section>

  {caption_section}

  <section class="panel">
    <div class="panel-head"><h2>原文溯源对照表（防幻觉核验）</h2></div>
    <table>
      <thead><tr><th>页码</th><th>布局</th><th>卡片标题</th><th>原文依据（source_ref）</th></tr></thead>
      <tbody>{trace_rows}</tbody>
    </table>
  </section>
</main>
<textarea id="raw-json" hidden>{deck_json_esc}</textarea>
<div class="toast" id="toast">已复制</div>
<script>
const THEMES = {themes_json};
const root = document.documentElement;
const toast = (msg) => {{
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 1600);
}};
document.querySelectorAll('.t-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const id = btn.dataset.theme;
    const t = THEMES[id];
    if (!t) return;
    Object.entries(t).forEach(([k, v]) => {{
      if (k !== 'label') root.style.setProperty('--' + k, v);
    }});
    document.querySelectorAll('.t-btn').forEach(b => b.classList.toggle('active', b === btn));
    toast('已切换主题：' + t.label);
  }});
}});
document.getElementById('copy-json').addEventListener('click', async () => {{
  await navigator.clipboard.writeText(document.getElementById('raw-json').value);
  toast('已复制 cards.json');
}});
const capBtn = document.getElementById('copy-caption');
if (capBtn) {{
  capBtn.addEventListener('click', async () => {{
    await navigator.clipboard.writeText(document.getElementById('caption-text').textContent);
    toast('已复制小红书配文');
  }});
}}
</script>
</body>
</html>
"""


def build_isolated_doc(inner_html: str, theme_id: str, width: int, height: int) -> str:
    return (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        f'<style>:root{{{theme_css_vars(theme_id)};}}'
        f'html,body{{margin:0;padding:0;width:{width}px;height:{height}px;overflow:hidden;background:#FFFFFF;}}'
        f'{CARD_CSS}</style></head><body>{inner_html}</body></html>'
    )


def export_pngs(deck: Dict[str, object], theme_id: str, out_dir: Optional[Path], wechat_cover: str = "", scale: int = 1) -> List[str]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Playwright is required for --export-png / --wechat-cover. "
            "Install with: pip install playwright && playwright install chromium"
        ) from exc

    cards = list(deck.get("cards") or [])  # type: ignore[arg-type]
    total = len(cards)
    exported: List[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        if out_dir:
            out_dir.mkdir(parents=True, exist_ok=True)
            page = browser.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=scale)
            for idx, card in enumerate(cards, start=1):
                doc = build_isolated_doc(render_card_html(card, idx, total, deck), theme_id, 1080, 1440)
                page.set_content(doc, wait_until="load")
                page.wait_for_timeout(80)
                overflow = page.evaluate(
                    "() => { const c = document.querySelector('.xhs-card'); "
                    "return { sh: c.scrollHeight, ch: c.clientHeight, sw: c.scrollWidth, cw: c.clientWidth }; }"
                )
                target = out_dir / f"card_{idx:02d}.png"
                page.locator(".xhs-card").screenshot(path=str(target))
                flag = "OVERFLOW!" if overflow["sh"] > overflow["ch"] + 2 or overflow["sw"] > overflow["cw"] + 2 else "OK"
                print(f"[PNG] {target} ({1080 * scale}x{1440 * scale}) | {flag} {overflow}")
                exported.append(str(target))

        if wechat_cover:
            wx_path = Path(wechat_cover)
            wx_path.parent.mkdir(parents=True, exist_ok=True)
            page_wx = browser.new_page(viewport={"width": 900, "height": 383}, device_scale_factor=scale)
            doc_wx = build_isolated_doc(render_wechat_cover_html(deck), theme_id, 900, 383)
            page_wx.set_content(doc_wx, wait_until="load")
            page_wx.wait_for_timeout(80)
            page_wx.locator("#wx-cover").screenshot(path=str(wx_path))
            print(f"[WX-COVER] {wx_path} ({900 * scale}x{383 * scale}) | OK")
            exported.append(str(wx_path))

        browser.close()
    return exported


def main() -> int:
    parser = argparse.ArgumentParser(description="Render pure-white 3:4 XHS card preview HTML and optional PNGs.")
    parser.add_argument("deck", help="Path to cards.json")
    parser.add_argument("-o", "--output", default="out/preview_xhs.html", help="Output interactive HTML preview path")
    parser.add_argument("--caption", default="", help="Optional caption Markdown path to embed for copy-paste")
    parser.add_argument("--theme", default="", choices=["", *THEMES.keys()], help="Override deck theme")
    parser.add_argument("--export-png", default="", help="Optional output folder for 1080x1440 PNG cards")
    parser.add_argument("--wechat-cover", default="", help="Optional output PNG path for 900x383 WeChat cover")
    parser.add_argument("--scale", type=int, default=1, help="Playwright device_scale_factor (1=1080x1440, 2=2160x2880)")
    args = parser.parse_args()

    deck = json.loads(Path(args.deck).read_text(encoding="utf-8-sig"))
    caption = Path(args.caption).read_text(encoding="utf-8-sig") if args.caption and Path(args.caption).exists() else ""
    theme_id = args.theme or str(deck.get("theme", "editorial-white"))

    html_out = Path(args.output)
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(build_preview_html(deck, caption, theme_id), encoding="utf-8")
    print(f"[HTML] Wrote interactive preview ({len(deck.get('cards', []))} cards, theme={theme_id}): {html_out}")

    if args.export_png or args.wechat_cover:
        export_pngs(
            deck,
            theme_id,
            Path(args.export_png) if args.export_png else None,
            args.wechat_cover,
            max(1, min(3, args.scale)),
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
