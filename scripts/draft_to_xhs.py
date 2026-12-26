#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Distill a Markdown / WeChat longform article into editable cards.json + caption.md skeleton.

Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple


ICON_ROTATION = ["book", "layers", "compass", "shield", "clock", "wallet", "target", "zap", "search", "trending"]
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE0F"
    "]+",
    flags=re.UNICODE,
)


def clean_md_text(text: str) -> str:
    text = EMOJI_RE.sub("", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clip(text: str, max_len: int) -> str:
    text = re.sub(r"\s+", " ", text).strip(" ，。；：、-—")
    if len(text) <= max_len:
        return text
    # Smart clause-boundary cut before falling back to hard ellipsis
    window = text[:max_len]
    for sep in ("：", ":", "！", "!", "？", "?", "，", ",", " "):
        pos = window.rfind(sep)
        if pos >= max(4, int(max_len * 0.55)):
            cand = window[:pos].strip(" ，。；：、-—")
            if cand:
                return cand
    return text[: max_len - 1].rstrip(" ，。；：、个的了") + "…"


def parse_markdown_sections(md: str) -> Tuple[str, List[Dict[str, object]]]:
    lines = md.lstrip("\ufeff").splitlines()
    doc_title = ""
    sections: List[Dict[str, object]] = []
    cur: Dict[str, object] = {"heading": "开头总览", "bullets": [], "paragraphs": []}

    in_code = False
    for raw in lines:
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or line.startswith("---"):
            continue
        if line.startswith("# ") and not doc_title:
            doc_title = clean_md_text(line[2:])
            continue
        if re.match(r"^#{2,3}\s+", line):
            if cur["bullets"] or cur["paragraphs"]:
                sections.append(cur)
            heading = clean_md_text(re.sub(r"^#{2,3}\s+", "", line))
            cur = {"heading": heading, "bullets": [], "paragraphs": []}
            continue
        if re.match(r"^[-*+]\s+", line) or re.match(r"^\d+[.、]\s+", line):
            item = clean_md_text(re.sub(r"^(?:[-*+]|\d+[.、])\s+", "", line))
            if item:
                cur["bullets"].append(item)  # type: ignore[union-attr]
            continue
        if line.startswith(">"):
            para = clean_md_text(line.lstrip("> "))
        else:
            para = clean_md_text(line)
        if para and len(para) >= 6:
            cur["paragraphs"].append(para)  # type: ignore[union-attr]

    if cur["bullets"] or cur["paragraphs"]:
        sections.append(cur)
    if not doc_title and sections:
        doc_title = str(sections[0]["heading"])
    return doc_title or "未命名主题", sections


def split_head_body(sentence: str) -> Tuple[str, str]:
    for sep in ("：", ":", "——", "，", "；"):
        if sep in sentence:
            head, body = sentence.split(sep, 1)
            head = head.strip()
            body = body.strip()
            if 2 <= len(head) <= 12 and len(body) >= 4:
                return clip(head, 10), clip(body, 36)
    return clip(sentence, 10), clip(sentence, 36)


def extract_hero_stat(md: str) -> Tuple[str, str]:
    patterns = [
        (r"(\d+\s*[%％])", "核心变化幅度"),
        (r"(省\s*\d+\s*[块元小时天分钟%％]+)", "直观节省结果"),
        (r"(\d+\s*倍)", "效率直观对比"),
        (r"(\d+\s*[个步条件招项])", "可执行要点数量"),
    ]
    for pat, label in patterns:
        m = re.search(pat, md)
        if m:
            return clip(m.group(1).replace(" ", ""), 10), label
    return "4 步", "可直接照做的清单"


def build_deck(md: str, handle: str, theme: str, max_cards: int) -> Dict[str, object]:
    doc_title, sections = parse_markdown_sections(md)
    stat, stat_label = extract_hero_stat(md)

    intro_paras = sections[0]["paragraphs"] if sections else []
    subtitle = clip(str(intro_paras[0]) if intro_paras else "把长文浓缩成普通人 1 秒看懂的纯白清单", 30)

    cards: List[Dict[str, object]] = [
        {
            "layout": "cover",
            "eyebrow": "精选要点速读",
            "title": clip(doc_title, 18),
            "subtitle": subtitle,
            "stat": stat,
            "stat_label": stat_label,
            "note": "左滑看完整避坑与步骤清单",
            "source_ref": "原文标题与开篇导语",
        }
    ]

    inner_sections = [s for s in sections if s["heading"] != "开头总览"] or sections
    body_budget = max(2, min(max_cards - 2, 6))

    for idx, sec in enumerate(inner_sections[:body_budget], start=1):
        heading = str(sec["heading"])
        bullets: List[str] = list(sec["bullets"])  # type: ignore[arg-type]
        paras: List[str] = list(sec["paragraphs"])  # type: ignore[arg-type]
        pool = bullets if len(bullets) >= 2 else paras
        if not pool:
            continue

        # Detect step-like section
        if any(k in heading for k in ("步骤", "流程", "怎么", "实操", "方法", "攻略")) and len(pool) >= 3:
            steps = []
            for s_txt in pool[:4]:
                h, b = split_head_body(s_txt)
                steps.append({
                    "title": h,
                    "detail": clip(b if b != h else s_txt, 32),
                    "output": f"第 {len(steps) + 1} 步结果",
                })
            cards.append({
                "layout": "flow",
                "eyebrow": "按顺序照做",
                "title": clip(heading, 16),
                "steps": steps,
                "source_ref": f"原文第 {idx} 节：{clip(heading, 24)}",
            })
        elif any(k in heading for k in ("误区", "对比", "区别", "真相", "vs", "VS")) and len(pool) >= 2:
            mid = max(1, len(pool) // 2)
            left = [clip(x, 26) for x in pool[:mid]][:3]
            right = [clip(x, 26) for x in pool[mid:]][:3]
            cards.append({
                "layout": "compare",
                "eyebrow": "误区 vs 真相",
                "title": clip(heading, 16),
                "left_label": "常见踩坑做法",
                "left_items": left,
                "right_label": "更省心的做法",
                "right_items": right,
                "verdict_stat": clip(str(paras[-1]) if paras else "先换掉最耗时的那个旧习惯", 22),
                "source_ref": f"原文第 {idx} 节：{clip(heading, 24)}",
            })
        else:
            items = []
            for j, txt in enumerate(pool[:4]):
                h, b = split_head_body(txt)
                items.append({
                    "icon": ICON_ROTATION[(idx + j) % len(ICON_ROTATION)],
                    "head": h,
                    "body": clip(b, 34),
                })
            cards.append({
                "layout": "points",
                "eyebrow": f"核心要点 0{idx}",
                "title": clip(heading, 16),
                "items": items,
                "source_ref": f"原文第 {idx} 节：{clip(heading, 24)}",
            })

    # Ensure minimum 4 cards (cover + >=2 inner + verdict)
    while len(cards) < 3:
        cards.append({
            "layout": "points",
            "eyebrow": "补充要点",
            "title": "请结合原文人工补齐这一页",
            "items": [
                {"icon": "alert", "head": "要点一", "body": "填入原文里最关键的一个真实数字或案例。"},
                {"icon": "check", "head": "要点二", "body": "写清读者看完立刻就能动手做的一个动作。"},
            ],
            "source_ref": "待人工核对原文补全",
        })

    last_para = ""
    for sec in reversed(sections):
        if sec["paragraphs"]:
            last_para = str(sec["paragraphs"][-1])
            break
    cards.append({
        "layout": "verdict",
        "eyebrow": "一句话收尾",
        "title": "看完就能带走",
        "quote": clip(last_para if last_para else doc_title, 38),
        "takeaways": [
            {"head": "今天就能做", "body": "先改掉图卡第 2 页里最容易犯的那个习惯。"},
            {"head": "记得留底", "body": "需要用到时翻出来对照一遍，少走弯路。"},
        ],
        "cta": "你平时遇到类似问题怎么处理？评论区聊聊。",
        "source_ref": "原文结尾段与总结",
    })

    return {
        "deck_title": clip(doc_title, 32),
        "xhs_title": clip(doc_title, 20),
        "theme": theme,
        "handle": handle,
        "footer_note": "收藏备用，按需对照执行",
        "cards": cards,
    }


def build_caption(deck: Dict[str, object]) -> str:
    title = str(deck.get("xhs_title", deck.get("deck_title", "")))
    cards = deck.get("cards", [])
    summary_lines = []
    for c in cards[1:-1][:4]:  # type: ignore[index]
        summary_lines.append(f"- {c.get('title', '')}")  # type: ignore[union-attr]
    bullets = "\n".join(summary_lines) or "- 核心避坑清单与可照做步骤"
    return (
        f"# {title}\n\n"
        f"{cards[0].get('subtitle', '')}\n\n"  # type: ignore[index,union-attr]
        "把长文里最实用、最省时间的结论整理成了几张干净卡片：\n\n"
        f"{bullets}\n\n"
        "当然，工具和方法都只是辅助，真正省心靠的还是挑对场景、少折腾重复步骤。\n\n"
        "你最近在这件事上踩过什么坑？评论区聊聊。\n\n"
        "#效率工具 #普通人学AI #干货清单 #职场提效 #避坑指南\n"
    )


def build_skeleton(md: str, handle: str, theme: str, max_cards: int) -> Dict[str, object]:
    """生成仅含原文锚点与待重写槽位的空骨架，避免把正则硬切句子误当成品。"""
    doc_title, sections = parse_markdown_sections(md)
    cards: List[Dict[str, object]] = [
        {
            "layout": "cover",
            "eyebrow": "[待 Agent 填写：2–6 字栏目签]",
            "title": "[待 Agent 重写：≤18 字完整反差标题]",
            "subtitle": "[待 Agent 重写：一句话讲清结果与赌注，禁止省略号]",
            "hero_stat": "[待填真实数字]",
            "hero_label": "[待填数字含义]",
            "source_ref": f"原文标题：{clip(doc_title, 40)}",
        }
    ]
    layout_cycle = ["points", "compare", "flow", "evidence", "points", "points"]
    body_budget = max(2, min(6, max_cards - 2))
    for i, sec in enumerate(sections[:body_budget]):
        raw_items = (sec.get("bullets") or []) + (sec.get("paragraphs") or [])
        anchors = [clean_md_text(str(x))[:120] for x in raw_items[:4]]
        cards.append({
            "layout": layout_cycle[i % len(layout_cycle)],
            "title": f"[待 Agent 重写：{clip(str(sec.get('heading', '')), 14)}]",
            "source_anchors": anchors,
            "items": [{"head": "[短标题]", "body": "[完整一句人话，零省略号]"}],
            "source_ref": f"原文章节：{clip(str(sec.get('heading', '')), 28)}",
        })
    cards.append({
        "layout": "verdict",
        "title": "[待 Agent 重写：一句敢站队的结论]",
        "bullets": ["[保留优点]", "[坦白局限]"],
        "cta": "[人人都能接话的一句提问]",
        "source_ref": "原文结尾段与总结",
    })
    return {
        "mode": "skeleton_only_rewrite_required",
        "deck_title": doc_title,
        "xhs_title": "",
        "theme": theme,
        "handle": handle,
        "footer_note": "收藏备用，按需对照执行",
        "cards": cards,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="辅助脚本：从 Markdown 提取原文锚点骨架（--skeleton）或快速草拟 cards.json；正式交付请由 Agent 重写文案后再跑 check_xhs_deck.py。"
    )
    parser.add_argument("input", help="Path to source Markdown file")
    parser.add_argument("-o", "--output", default="out/cards.json", help="Output cards JSON path")
    parser.add_argument("--caption-out", default="", help="Optional caption Markdown output path")
    parser.add_argument("--handle", default="@示例账号", help="Creator handle (shown on cover card ONLY)")
    parser.add_argument(
        "--theme",
        default="editorial-white",
        choices=["editorial-white", "slate-graphite", "sage-note", "ivory-serif"],
        help="Editorial card theme",
    )
    parser.add_argument("--max-cards", type=int, default=6, help="Total card count target (4..8)")
    parser.add_argument("--skeleton", action="store_true", help="推荐：仅输出含原文锚点的待重写空骨架，不做正则硬截断")
    args = parser.parse_args()

    src = Path(args.input)
    md = src.read_text(encoding="utf-8-sig")
    if args.skeleton:
        deck = build_skeleton(md, args.handle, args.theme, max(4, min(8, args.max_cards)))
    else:
        deck = build_deck(md, args.handle, args.theme, max(4, min(8, args.max_cards)))
        print("[WARN] Regex extraction is draft-only. For publish quality, use --skeleton and let the Agent rewrite complete sentences.")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {'skeleton' if args.skeleton else 'draft'} ({len(deck['cards'])} cards): {out_path}")  # type: ignore[arg-type]

    if args.caption_out and not args.skeleton:
        cap_path = Path(args.caption_out)
        cap_path.parent.mkdir(parents=True, exist_ok=True)
        cap_path.write_text(build_caption(deck), encoding="utf-8")
        print(f"[OK] Wrote caption skeleton: {cap_path}")

    print("[NEXT] Agent rewrites complete sentences per chart_taxonomy.md, then run check_xhs_deck.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
