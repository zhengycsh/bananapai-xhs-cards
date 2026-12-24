#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render_cover.py — 双肤色 4 尺寸封面工厂 + 2.35:1 → 1:1 转发安全区校验图

支持皮肤：
- pink-feather（默认）：#CE556C 粉底四边柔和羽化、无边框、三行高对比大字
- pure-white：#FFFFFF 纯白杂志风、细灰顶线与单色强调条

支持尺寸（--sizes）：
- 900x383（公众号主封面 2.35:1）
- 200x200（转发缩略图 1:1）
- 1080x1260（移动端信息流 6:7）
- 1080x1920（竖屏故事 / 视频封面 9:16）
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
    is_tall = ratio < 0.7

    if is_square:
        fs_main = 30
        pad = 16
        fs_sub = 0
        fs_badge = 0
    elif is_wide:
        fs_main = 54 if max(len(x) for x in clean_lines) <= 9 else 46
        pad = 36
        fs_sub = 17
        fs_badge = 13
    elif is_tall:
        fs_main = 104 if max(len(x) for x in clean_lines) <= 8 else 86
        pad = 78
        fs_sub = 34
        fs_badge = 24
    else:  # 1080x1260
        fs_main = 94 if max(len(x) for x in clean_lines) <= 8 else 78
        pad = 72
        fs_sub = 30
        fs_badge = 22

    if skin == "pink-feather":
        bg_css = (
            "background: radial-gradient(ellipse 84% 82% at 50% 50%, #CE556C 56%, #B84258 84%, #8E2C41 100%);"
            "color:#FFFFFF;"
        )
        sub_color = "rgba(255,255,255,0.88)"
        badge_css = "background:rgba(255,255,255,0.18);color:#FFFFFF;border:1px solid rgba(255,255,255,0.35);"
        accent_line = "background:rgba(255,255,255,0.85);"
        shadow = "text-shadow:0 2px 12px rgba(90,15,32,0.28);"
        edge_vignette = (
            '<div style="position:absolute;inset:0;pointer-events:none;'
            'box-shadow:inset 0 0 60px 24px rgba(100,24,42,0.45);"></div>'
        )
    else:
        bg_css = "background:#FFFFFF;color:#111827;"
        sub_color = "#4B5563"
        badge_css = "background:#F3F4F6;color:#111827;border:1px solid #E5E7EB;"
        accent_line = "background:#DC2626;"
        shadow = ""
        edge_vignette = '<div style="position:absolute;top:0;left:0;right:0;height:6px;background:#DC2626;"></div>'

    lines_html = "".join(
        f'<div style="font-size:{fs_main}px;font-weight:900;line-height:1.18;letter-spacing:-0.02em;{shadow}">'
        f'{html.escape(ln)}</div>'
        for ln in clean_lines
    )
    badge_html = (
        f'<div style="display:inline-block;padding:4px 12px;border-radius:999px;font-size:{fs_badge}px;'
        f'font-weight:700;letter-spacing:.08em;margin-bottom:{14 if is_wide else 28}px;{badge_css}">'
        f'{html.escape(badge)}</div>'
        if (badge and fs_badge > 0)
        else ""
    )
    sub_html = (
        f'<div style="margin-top:{14 if is_wide else 28}px;font-size:{fs_sub}px;font-weight:500;'
        f'color:{sub_color};line-height:1.45;max-width:{760 if not is_wide else 560}px;">'
        f'{html.escape(subtitle)}</div>'
        if (subtitle and fs_sub > 0)
        else ""
    )
    safe_overlay = ""
    if show_safe_zone and is_wide:
        # Center 1:1 crop inside 900x383 -> square width = height = 383px -> x offset = (900-383)/2 = 258.5px
        sq = height
        x0 = (width - sq) / 2
        safe_overlay = (
            f'<div style="position:absolute;top:0;left:{x0:.1f}px;width:{sq}px;height:{sq}px;'
            'border:2.5px dashed rgba(255,255,255,0.92);box-sizing:border-box;pointer-events:none;'
            'background:rgba(255,255,255,0.06);">'
            '<span style="position:absolute;top:10px;left:50%;transform:translateX(-50%);'
            'background:rgba(17,24,39,0.86);color:#FFFFFF;font-family:ui-monospace,Consolas,monospace;'
            'font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;white-space:nowrap;">'
            '1:1 转发安全区 (383×383)</span></div>'
        )
        if skin != "pink-feather":
            safe_overlay = safe_overlay.replace("rgba(255,255,255,0.92)", "#DC2626").replace("rgba(255,255,255,0.06)", "rgba(220,38,38,0.05)")

    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<style>*{box-sizing:border-box;margin:0;padding:0}'
        f'html,body{{width:{width}px;height:{height}px;overflow:hidden;'
        'font-family:"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei UI","Microsoft YaHei",sans-serif;}}'
        '</style></head><body>'
        f'<div id="cover" style="position:relative;width:{width}px;height:{height}px;{bg_css}'
        f'display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:{pad}px;">'
        f'{edge_vignette}'
        f'{badge_html}'
        f'<div style="width:{48 if is_wide else 80}px;height:{4 if is_wide else 6}px;{accent_line}margin-bottom:{14 if is_wide else 28}px;border-radius:99px;{"" if not is_square else "display:none;"}"></div>'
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
    ap = argparse.ArgumentParser(description="生成双肤色 4 尺寸封面与 1:1 转发安全区校验图")
    ap.add_argument("--line", action="append", required=True, help="封面大字行（最多 3 行，建议每行 ≤10 字）")
    ap.add_argument("--subtitle", default="", help="副标题说明（可选）")
    ap.add_argument("--badge", default="", help="顶部小角标（可选）")
    ap.add_argument("--skin", choices=["pink-feather", "pure-white"], default="pink-feather", help="封面皮肤")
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
