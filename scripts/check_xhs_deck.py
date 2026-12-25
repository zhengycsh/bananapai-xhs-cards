#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hard-gate quality checker for bananapai-xhs-cards decks and Xiaohongshu captions.

Zero third-party dependencies. Local heuristic check only (not official platform moderation).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


VALID_THEMES = {"editorial-white", "slate-graphite", "sage-note", "ivory-serif"}
VALID_LAYOUTS = {"cover", "points", "compare", "flow", "evidence", "before_after", "verdict"}
VALID_ICONS = {
    "shield", "clock", "wallet", "check", "x", "zap", "layers", "compass",
    "search", "alert", "target", "book", "trending", "sparkles", "cpu", "arrow-right",
}

AD_LAW_BANNED = [
    "全网第一", "全网最强", "史无前例", "零风险", "稳赚不赔", "包赚",
    "100%有效", "永久免费", "秒杀一切", "吊打", "根治", "包治",
    "保证涨薪", "躺赚", "日入过千", "月入过万", "暴富", "保本", "稳赚",
]

MARKETING_BANNED = [
    "封神", "炸翻全网", "看呆", "连夜抄", "骂醒", "一文读懂", "深度解析",
    "赋能", "抓手", "闭环", "全面超越", "颠覆认知", "家人们谁懂", "绝绝子", "yyds",
]

AI_TELL_BANNED = [
    "值得注意的是", "综上所述", "不仅如此", "总而言之", "换言之",
    "与此同时", "显而易见", "不难发现", "随着人工智能的发展", "随着AI的发展",
    "核心方法论", "复盘总结", "颗粒度", "痛点剖析", "第一步：", "第二步：",
]

NICHE_JARGON_WARN = [
    "tokenizer", "分词器", "routing", "json schema", "agents.md",
    "harness", "latency", "throughput", "prompt engineering", "sota", "benchmark",
]

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE0F"
    "]+",
    flags=re.UNICODE,
)


def scan_text(label: str, text: str, errors: List[str], warnings: List[str]) -> None:
    if not text:
        return
    if EMOJI_RE.search(text):
        errors.append(f"[{label}] 检测到系统 Emoji（必须改为内置线性 SVG 图标或删除）：{text}")
    for w in AD_LAW_BANNED:
        if w in text:
            errors.append(f"[{label}] 触发广告法/高风险绝对化词「{w}」")
    for w in MARKETING_BANNED:
        if w in text:
            errors.append(f"[{label}] 触发廉价营销号词「{w}」")
    for w in AI_TELL_BANNED:
        if w in text:
            errors.append(f"[{label}] 触发高频 AI 连接词/汇报腔「{w}」")
    low = text.lower()
    for w in NICHE_JARGON_WARN:
        if w in low:
            warnings.append(f"[{label}] 含程序员圈内黑话「{w}」，建议改成普通人一秒听懂的大白话")


def collect_card_strings(card: Dict[str, object]) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for k in ("eyebrow", "title", "subtitle", "stat", "stat_label", "note", "left_label", "right_label", "verdict_stat", "quote", "cta", "caption", "before_label", "after_label"):
        v = card.get(k)
        if isinstance(v, str) and v.strip():
            out.append((k, v))
    for i, it in enumerate(card.get("items") or []):  # type: ignore[arg-type]
        if isinstance(it, dict):
            for k in ("head", "body", "tag"):
                v = it.get(k)
                if isinstance(v, str) and v.strip():
                    out.append((f"items[{i}].{k}", v))
    for side in ("left_items", "right_items"):
        for i, v in enumerate(card.get(side) or []):  # type: ignore[arg-type]
            if isinstance(v, str) and v.strip():
                out.append((f"{side}[{i}]", v))
    for i, st in enumerate(card.get("steps") or []):  # type: ignore[arg-type]
        if isinstance(st, dict):
            for k in ("title", "detail", "output"):
                v = st.get(k)
                if isinstance(v, str) and v.strip():
                    out.append((f"steps[{i}].{k}", v))
    for i, tk in enumerate(card.get("takeaways") or []):  # type: ignore[arg-type]
        if isinstance(tk, dict):
            for k in ("head", "body"):
                v = tk.get(k)
                if isinstance(v, str) and v.strip():
                    out.append((f"takeaways[{i}].{k}", v))
    return out


def check_deck(deck: Dict[str, object], caption: str = "") -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    theme = deck.get("theme")
    if theme not in VALID_THEMES:
        errors.append(f"[deck] theme 必须是 {sorted(VALID_THEMES)} 之一，当前：{theme!r}")

    handle = str(deck.get("handle") or "").strip()
    if not handle:
        errors.append("[deck] 缺少 handle 字段（仅在封面第 01 页显示）")

    xhs_title = str(deck.get("xhs_title") or "").strip()
    if xhs_title:
        if len(xhs_title) > 20:
            errors.append(f"[xhs_title] 小红书标题超过 20 字硬上限（当前 {len(xhs_title)} 字）：{xhs_title}")
        scan_text("xhs_title", xhs_title, errors, warnings)
    else:
        warnings.append("[deck] 建议填写 xhs_title（≤20 字），便于一键复制与封面校验")

    footer_note = str(deck.get("footer_note") or "")
    scan_text("footer_note", footer_note, errors, warnings)

    cards = deck.get("cards")
    if not isinstance(cards, list) or not (4 <= len(cards) <= 8):
        errors.append(f"[deck] cards 数量必须在 4–8 张之间，当前：{len(cards) if isinstance(cards, list) else 'invalid'}")
        return errors, warnings

    if cards[0].get("layout") != "cover":
        errors.append("[card 01] 第 1 张必须是 layout='cover' 封面卡")

    for idx, card in enumerate(cards, start=1):
        tag = f"card {idx:02d}"
        layout = card.get("layout")
        if layout not in VALID_LAYOUTS:
            errors.append(f"[{tag}] 不支持的 layout：{layout!r}")
            continue

        src_ref = str(card.get("source_ref") or "").strip()
        if len(src_ref) < 2:
            errors.append(f"[{tag}] 缺少 source_ref 原文溯源字段（防幻觉硬门禁）")

        title = str(card.get("title") or "").strip()
        if not title:
            errors.append(f"[{tag}] 缺少 title")
        elif layout == "cover" and len(title) > 18:
            errors.append(f"[{tag}] 封面主标题超过 18 字上限（当前 {len(title)} 字）：{title}")
        elif layout != "cover" and len(title) > 18:
            warnings.append(f"[{tag}] 内页标题建议 ≤16 字（当前 {len(title)} 字）：{title}")

        if layout == "cover":
            sub = str(card.get("subtitle") or "")
            if len(sub) > 36:
                warnings.append(f"[{tag}] 封面副标题过长（{len(sub)} 字），建议 ≤28 字")
            if not str(card.get("stat") or "").strip():
                warnings.append(f"[{tag}] 建议提供封面核心反差数字 stat，增强点击率")
        elif layout == "points":
            items = card.get("items") or []
            if not (2 <= len(items) <= 5):
                errors.append(f"[{tag}] points 布局 items 需在 2–5 条之间（当前 {len(items)}）")
            for j, it in enumerate(items):
                ic = it.get("icon", "check")
                if ic not in VALID_ICONS:
                    errors.append(f"[{tag}.items[{j}]] 非法图标 {ic!r}，须在白名单 {sorted(VALID_ICONS)} 内")
                if len(str(it.get("body", ""))) > 48:
                    warnings.append(f"[{tag}.items[{j}]] 单条说明超过 48 字，手机端易显得拥挤")
        elif layout == "compare":
            left_n = len(card.get("left_items") or [])
            right_n = len(card.get("right_items") or [])
            if left_n < 1 or right_n < 1:
                errors.append(f"[{tag}] compare 布局左右两侧都至少要有 1 条内容")
            if left_n > 4 or right_n > 4:
                errors.append(f"[{tag}] compare 布局单侧超过 4 条，请精简或拆页")
        elif layout == "flow":
            steps = card.get("steps") or []
            if not (2 <= len(steps) <= 5):
                errors.append(f"[{tag}] flow 布局 steps 需在 2–5 步之间（当前 {len(steps)}）")
        elif layout == "evidence":
            if not str(card.get("image_url") or "").strip():
                errors.append(f"[{tag}] evidence 布局缺少 image_url（必须是真实截图或 data URI）")
            if not str(card.get("caption") or "").strip():
                warnings.append(f"[{tag}] evidence 布局建议填写 caption 一句话中文观察")
        elif layout == "before_after":
            if not str(card.get("before_image_url") or "").strip() or not str(card.get("after_image_url") or "").strip():
                errors.append(f"[{tag}] before_after 布局需要同时提供 before_image_url 与 after_image_url")
        elif layout == "verdict":
            if not str(card.get("quote") or "").strip():
                errors.append(f"[{tag}] verdict 布局缺少 quote 核心金句")

        for field, val in collect_card_strings(card):
            scan_text(f"{tag}.{field}", val, errors, warnings)
            if idx > 1 and handle and handle in val:
                warnings.append(f"[{tag}.{field}] 内页重复出现账号名 {handle}（规范要求仅在封面第 01 页显示）")

    if caption.strip():
        lines = [ln.strip() for ln in caption.splitlines() if ln.strip()]
        if lines and lines[0].startswith("# "):
            cap_title = lines[0][2:].strip()
            if len(cap_title) > 20:
                errors.append(f"[caption] 配文首行标题超过 20 字（当前 {len(cap_title)} 字）：{cap_title}")
        tags = re.findall(r"#[^\s#]+", caption)
        if not (3 <= len(tags) <= 10):
            warnings.append(f"[caption] 话题标签数量 {len(tags)} 个，推荐 5–8 个精准标签")
        scan_text("caption", re.sub(r"^#\s+", "", caption), errors, warnings)

    return errors, warnings


def score_cover_hook(deck: Dict[str, object]) -> Dict[str, object]:
    """Local heuristic CTR score (0-100) for card-01 cover + xhs_title; not platform data."""
    c0 = (deck.get("cards") or [{}])[0]  # type: ignore[index]
    title = str(c0.get("title") or "")
    xhs_t = str(deck.get("xhs_title") or "")
    stat = str(c0.get("stat") or "")
    score = 0
    tips: List[str] = []
    if re.search(r"\d", title + stat):
        score += 30
    else:
        tips.append("封面缺少具体数字锚点")
    if 4 <= len(title) <= 13:
        score += 25
    else:
        tips.append(f"封面主标 {len(title)} 字，黄金秒扫区间 4–13 字")
    if re.search(r"省|别|亏|坑|白花|搞懂|误区|对比|真相|只留|砍掉|避开", title + xhs_t):
        score += 25
    else:
        tips.append("缺少利益/痛点/避坑动词")
    if str(c0.get("subtitle") or "").strip():
        score += 10
    if not EMOJI_RE.search(title + xhs_t) and not any(w in title + xhs_t for w in MARKETING_BANNED):
        score += 10
    return {"score": score, "tips": tips}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate XHS card deck JSON and optional caption Markdown.")
    parser.add_argument("deck", help="Path to cards.json")
    parser.add_argument("--caption", default="", help="Optional path to caption.md")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    deck = json.loads(Path(args.deck).read_text(encoding="utf-8-sig"))
    caption = Path(args.caption).read_text(encoding="utf-8-sig") if args.caption and Path(args.caption).exists() else ""

    errors, warnings = check_deck(deck, caption)
    hook = score_cover_hook(deck)
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "hook": hook, "passed": len(errors) == 0}, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if not errors else "FAIL"
        print(f"[{status}] {args.deck} | cards={len(deck.get('cards', []))} | hook_score={hook['score']}/100 | ERROR={len(errors)} | WARN={len(warnings)}")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
        for t in hook["tips"]:
            print(f"  HOOK:  {t}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
