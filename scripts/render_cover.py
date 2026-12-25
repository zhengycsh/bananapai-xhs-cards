#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render_cover.py — v2.5 三肤色画报级 4 尺寸封面工厂 + 2.35:1 → 1:1 转发安全区校验图

支持皮肤：
- pink-feather（默认）：#C64B63 → #761E31 丝绒羽化粉底、无厚重边框、光学层级排版
- ivory-editorial（新增）：#FAF8F4 温润棉纸画报、衬线巨字、单点朱红细线
- pure-white：#FFFFFF 纯白极简备选

支持尺寸：900x383（公众号主封面）、200x200（1:1 转发缩略）、1080x1260（信息流 6:7）、1080x1920（竖屏 9:16）
"""

from __future__ import annotations

import argparse
import html
from pathlib import Path
from typing import Dict, List, Tuple

SIZES: Dict[str, Tuple[int, int]] = {
    "900x383": (900, 383),
    "200x200": (200, 200),
    "1080x1260": (1080, 1260),
    "1080x1920": (1080, 1920),
}


def build_cover_html(
    lines: List[str],
    subtitle: str = "",
    badge: str = "",
    skin: str = "pink-feather",
    width: int = 900,
    height: int = 383,
    show_safe_zone: bool = False,
) -> str:
    clean_lines = [ln.strip() for ln in lines if ln.strip()][:3]
    if not clean_lines:
        clean_lines = ["核心数字", "一句大实话", "看清反差"]

    ratio = width / height
    is_square = width <= 260
    is_wide = ratio > 1.8

    if is_square:
        fs_main, pad, fs_sub, fs_badge = 31, 14, 0, 0
    elif is_wide:
        fs_main = 56 if max(len(x) for x in clean_lines) <= 9 else 46
        pad, fs_sub, fs_badge = 34, 16, 12
    elif ratio < 0.7:
        fs_main = 108 if max(len(x) for x in clean_lines) <= 8 else 86
        pad, fs_sub, fs_badge = 76, 32, 22
    else:
        fs_main = 96 if max(len(x) for x in clean_lines) <= 8 else 78
        pad, fs_sub, fs_badge = 70, 29, 21

    if skin == "pink-feather":
        bg_css = (
            "background: radial-gradient(ellipse 88% 88% at 50% 44%, #CE556C 0%, #B23E56 62%, #761E31 100%);"
            "color:#FFFFFF;"
        )
        sub_color = "rgba(255,255,255,0.88)"
        badge_css = "background:rgba(255,255,255,0.14);color:#FFFFFF;border:1px solid rgba(255,255,255,0.34);backdrop-filter:blur(2px);"
        accent_line = "background:rgba(255,255,255,0.9);"
        shadow = "text-shadow:0 3px 16px rgba(60,8,22,0.32);"
        frame = (
            '<div style="position:absolute;inset:0;pointer-events:none;'
            'box-shadow:inset 0 0 70px 26px rgba(68,12,26,0.42);"></div>'
            '<div style="position:absolute;inset:12px;border:1px solid rgba(255,255,255,0.16);pointer-events:none;"></div>'
        )
        pill_bg, pill_fg = "#FFFFFF", "#8E263D"
        serif_font = 'Georgia,"Noto Serif SC","Songti SC","PingFang SC",serif'
    elif skin == "ivory-editorial":
        bg_css = "background:#FAF8F4;color:#141413;"
        sub_color = "#57534E"
        badge_css = "background:transparent;color:#B91C1C;border:1px solid #B91C1C;"
        accent_line = "background:#B91C1C;"
        shadow = ""
        frame = (
            '<div style="position:absolute;top:0;left:0;right:0;height:6px;background:#141413;"></div>'
            '<div style="position:absolute;inset:14px;border:1px solid #E3DED4;pointer-events:none;"></div>'
        )
        pill_bg, pill_fg = "#141413", "#FAF8F4"
        serif_font = 'Georgia,"Noto Serif SC","Songti SC","PingFang SC",serif'
    else:
        bg_css = "background:#FFFFFF;color:#0F1115;"
        sub_color = "#52525B"
        badge_css = "background:#F4F4F5;color:#0F1115;border:1px solid #E4E4E7;"
        accent_line = "background:#C81E1E;"
        shadow = ""
        frame = '<div style="position:absolute;top:0;left:0;right:0;height:6px;background:#C81E1E;"></div>'
        pill_bg, pill_fg = "#0F1115", "#FFFFFF"
        serif_font = 'Georgia,"Noto Serif SC","PingFang SC",sans-serif'

    # Optical typographic hierarchy across 3 lines:
    # Line 1: monumental serif hero (1.08x), Line 2: crisp sans statement (0.86x), Line 3: high-contrast punchline pill (0.82x)
    rendered_lines = []
    for idx, ln in enumerate(clean_lines):
        if idx == 0:
            rendered_lines.append(
                f'<div style="font-family:{serif_font};font-size:{int(fs_main*1.06)}px;font-weight:900;'
                f'line-height:1.12;letter-spacing:-0.025em;{shadow}">{html.escape(ln)}</div>'
            )
        elif idx == 2 and not is_square and len(clean_lines) == 3:
            rendered_lines.append(
                f'<div style="margin-top:{10 if is_wide else 20}px;display:inline-block;background:{pill_bg};color:{pill_fg};'
                f'font-size:{int(fs_main*0.74)}px;font-weight:900;line-height:1.15;padding:{5 if is_wide else 12}px {18 if is_wide else 36}px;'
                f'border-radius:4px;letter-spacing:0.01em;">{html.escape(ln)}</div>'
            )
        else:
            sz_l2 = int(fs_main * (0.70 if (is_wide and len(ln) >= 7) else 0.84))
            rendered_lines.append(
                f'<div style="margin-top:{4 if is_wide else 10}px;font-size:{sz_l2}px;font-weight:800;'
                f'line-height:1.18;letter-spacing:-0.015em;{shadow}">{html.escape(ln)}</div>'
            )
    lines_html = "".join(rendered_lines)

    badge_html = (
        f'<div style="display:inline-block;padding:3px 11px;border-radius:2px;font-size:{fs_badge}px;'
        f'font-weight:700;letter-spacing:.14em;text-transform:uppercase;margin-bottom:{12 if is_wide else 24}px;{badge_css}">'
        f'{html.escape(badge)}</div>'
        if (badge and fs_badge > 0)
        else ""
    )
    sub_html = (
        f'<div style="margin-top:{12 if is_wide else 26}px;font-size:{fs_sub}px;font-weight:500;'
        f'color:{sub_color};line-height:1.45;letter-spacing:0.02em;max-width:{760 if not is_wide else 560}px;">'
        f'{html.escape(subtitle)}</div>'
        if (subtitle and fs_sub > 0)
        else ""
    )
    safe_overlay = ""
    if show_safe_zone and is_wide:
        sq = height
        x0 = (width - sq) / 2
        bd = "rgba(255,255,255,0.92)" if skin == "pink-feather" else "#B91C1C"
        bg_ov = "rgba(255,255,255,0.05)" if skin == "pink-feather" else "rgba(185,28,28,0.04)"
        safe_overlay = (
            f'<div style="position:absolute;top:0;left:{x0:.1f}px;width:{sq}px;height:{sq}px;'
            f'border:2px dashed {bd};box-sizing:border-box;pointer-events:none;background:{bg_ov};">'
            '<span style="position:absolute;top:10px;left:50%;transform:translateX(-50%);'
            'background:rgba(15,17,21,0.86);color:#FFFFFF;font-family:ui-monospace,Consolas,monospace;'
            'font-size:10.5px;font-weight:700;padding:3px 9px;border-radius:999px;white-space:nowrap;">'
            '1:1 转发安全区 (383×383)</span></div>'
        )

    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<style>*{box-sizing:border-box;margin:0;padding:0}'
        f'html,body{{width:{width}px;height:{height}px;overflow:hidden;'
        'font-family:"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei UI","Microsoft YaHei",sans-serif;}}'
        '</style></head><body>'
        f'<div id="cover" style="position:relative;width:{width}px;height:{height}px;{bg_css}'
        f'display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:{pad}px;">'
        f'{frame}'
        f'{badge_html}'
        f'<div style="width:{44 if is_wide else 72}px;height:{3 if is_wide else 5}px;{accent_line}margin-bottom:{12 if is_wide else 24}px;{"" if not is_square else "display:none;"}"></div>'
        f'{lines_html}'
        f'{sub_html}'
        f'{safe_overlay}'
        '</div></body></html>'
    )


def render_covers(
    lines: List[str],
    subtitle: str,
    badge: str,
    skin: str,
    size_keys: List[str],
    out_dir: Path,
    safe_zone_out: str = "",
) -> List[str]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    exported: List[str] = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for key in size_keys:
            w, h = SIZES[key]
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            doc = build_cover_html(lines, subtitle=subtitle, badge=badge, skin=skin, width=w, height=h, show_safe_zone=False)
            pg.set_content(doc, wait_until="load")
            pg.wait_for_timeout(60)
            target = out_dir / f"cover_{skin}_{key}.png"
            pg.locator("#cover").screenshot(path=str(target))
            print(f"[COVER] {target} ({w}x{h})")
            exported.append(str(target))
        if safe_zone_out:
            pg = b.new_page(viewport={"width": 900, "height": 383}, device_scale_factor=2)
            doc = build_cover_html(lines, subtitle=subtitle, badge=badge, skin=skin, width=900, height=383, show_safe_zone=True)
            pg.set_content(doc, wait_until="load")
            pg.wait_for_timeout(60)
            sp = Path(safe_zone_out)
            sp.parent.mkdir(parents=True, exist_ok=True)
            pg.locator("#cover").screenshot(path=str(sp))
            print(f"[SAFE-ZONE] {sp} (900x383@2x)")
            exported.append(str(sp))
        b.close()
    return exported


def main() -> int:
    ap = argparse.ArgumentParser(description="生成三肤色 4 尺寸画报级封面与 1:1 转发安全区校验图")
    ap.add_argument("--line", action="append", required=True, help="封面大字行（最多 3 行）")
    ap.add_argument("--subtitle", default="", help="副标题说明（可选）")
    ap.add_argument("--badge", default="", help="顶部小角标（可选）")
    ap.add_argument("--skin", choices=["pink-feather", "ivory-editorial", "pure-white"], default="pink-feather", help="封面皮肤")
    ap.add_argument("--sizes", default="900x383", help="逗号分隔尺寸：900x383,200x200,1080x1260,1080x1920")
    ap.add_argument("--out-dir", default="out/covers", help="输出目录")
    ap.add_argument("--safe-zone-guide", default="", help="额外输出 2.35:1 → 1:1 转发安全区叠加图路径")
    args = ap.parse_args()

    keys = [s.strip() for s in args.sizes.split(",") if s.strip() in SIZES]
    if not keys:
        raise SystemExit(f"No valid sizes requested. Choose from {list(SIZES)}")
    render_covers(args.line, args.subtitle, args.badge, args.skin, keys, Path(args.out_dir), args.safe_zone_guide)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
