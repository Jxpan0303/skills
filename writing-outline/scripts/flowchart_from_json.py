# -*- coding: utf-8 -*-
"""Generate a simple PNG/SVG writing-logic flowchart from JSON.

JSON shape:
{
  "title": "...",
  "subtitle": "...",
  "nodes": [
    {"id": "A", "title": "临床背景", "body": "...", "x": 200, "y": 180, "w": 900, "h": 120, "kind": "blue"}
  ],
  "edges": [
    {"from": "A", "to": "B"}
  ],
  "output": "paper_flowchart"
}
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


COLORS = {
    "blue": ("#E8F1FA", "#2E74B5"),
    "gray": ("#F4F6F9", "#B9C3CF"),
    "gold": ("#FFF4D9", "#D7A928"),
    "green": ("#EAF6EF", "#7DBA91"),
}
INK = "#111111"
MUTED = "#555555"
BLUE = "#2E74B5"
BLUE_DARK = "#0B2545"


def pick_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
        r"C:\Windows\Fonts\simhei.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(draw: ImageDraw.ImageDraw, text: str, max_width: int, font: ImageFont.ImageFont) -> list[str]:
    lines: list[str] = []
    for raw in str(text).split("\n"):
        line = ""
        for ch in raw:
            test = line + ch
            if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = ch
        if line:
            lines.append(line)
    return lines


def center(node: dict, side: str) -> tuple[float, float]:
    x, y, w, h = node["x"], node["y"], node["w"], node["h"]
    if side == "top":
        return x + w / 2, y
    if side == "bottom":
        return x + w / 2, y + h
    if side == "left":
        return x, y + h / 2
    if side == "right":
        return x + w, y + h / 2
    return x + w / 2, y + h / 2


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[float, float], end: tuple[float, float]) -> None:
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=BLUE, width=5)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 18
    pts = [
        (x2, y2),
        (x2 - size * math.cos(angle - math.pi / 6), y2 - size * math.sin(angle - math.pi / 6)),
        (x2 - size * math.cos(angle + math.pi / 6), y2 - size * math.sin(angle + math.pi / 6)),
    ]
    draw.polygon(pts, fill=BLUE)


def render_png(spec: dict, out_png: Path) -> None:
    width = int(spec.get("width", 1800))
    height = int(spec.get("height", 2400))
    img = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    f_title = pick_font(48, True)
    f_sub = pick_font(24)
    f_box_title = pick_font(30, True)
    f_body = pick_font(27)

    title = spec.get("title", "")
    if title:
        tw = draw.textbbox((0, 0), title, font=f_title)[2]
        draw.text(((width - tw) / 2, 44), title, font=f_title, fill=BLUE_DARK)
    subtitle = spec.get("subtitle", "")
    if subtitle:
        tw = draw.textbbox((0, 0), subtitle, font=f_sub)[2]
        draw.text(((width - tw) / 2, 104), subtitle, font=f_sub, fill=MUTED)

    nodes = {n["id"]: n for n in spec["nodes"]}
    for edge in spec.get("edges", []):
        start = center(nodes[edge["from"]], edge.get("from_side", "bottom"))
        end = center(nodes[edge["to"]], edge.get("to_side", "top"))
        draw_arrow(draw, start, end)

    for n in spec["nodes"]:
        fill, stroke = COLORS.get(n.get("kind", "gray"), COLORS["gray"])
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        draw.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=fill, outline=stroke, width=3)
        ty = y + 22
        for line in wrap(draw, n.get("title", ""), w - 70, f_box_title):
            tw = draw.textbbox((0, 0), line, font=f_box_title)[2]
            draw.text((x + (w - tw) / 2, ty), line, font=f_box_title, fill=BLUE_DARK)
            ty += 38
        if n.get("body"):
            ty += 8
            for line in wrap(draw, n["body"], w - 70, f_body):
                tw = draw.textbbox((0, 0), line, font=f_body)[2]
                draw.text((x + (w - tw) / 2, ty), line, font=f_body, fill=INK)
                ty += 34

    img.save(out_png, dpi=(300, 300))


def render_svg(spec: dict, out_svg: Path) -> None:
    width = int(spec.get("width", 1800))
    height = int(spec.get("height", 2400))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<style>text{font-family:"Microsoft YaHei","Noto Sans SC",sans-serif;} .title{font-size:48px;font-weight:700;fill:#0B2545}.sub{font-size:24px;fill:#555}.boxt{font-size:30px;font-weight:700;fill:#0B2545}.body{font-size:27px;fill:#111}</style>',
        '<defs><marker id="arrow" markerWidth="14" markerHeight="14" refX="12" refY="7" orient="auto"><path d="M0,0 L14,7 L0,14 z" fill="#2E74B5"/></marker></defs>',
    ]
    if spec.get("title"):
        parts.append(f'<text x="{width/2}" y="86" text-anchor="middle" class="title">{spec["title"]}</text>')
    if spec.get("subtitle"):
        parts.append(f'<text x="{width/2}" y="128" text-anchor="middle" class="sub">{spec["subtitle"]}</text>')
    nodes = {n["id"]: n for n in spec["nodes"]}
    for edge in spec.get("edges", []):
        x1, y1 = center(nodes[edge["from"]], edge.get("from_side", "bottom"))
        x2, y2 = center(nodes[edge["to"]], edge.get("to_side", "top"))
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#2E74B5" stroke-width="5" marker-end="url(#arrow)"/>')
    for n in spec["nodes"]:
        fill, stroke = COLORS.get(n.get("kind", "gray"), COLORS["gray"])
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(f'<text x="{x+w/2}" y="{y+50}" text-anchor="middle" class="boxt">{n.get("title","")}</text>')
        for idx, line in enumerate(str(n.get("body", "")).split("\n")):
            parts.append(f'<text x="{x+w/2}" y="{y+92+idx*34}" text-anchor="middle" class="body">{line}</text>')
    parts.append("</svg>")
    out_svg.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_spec", help="Path to flowchart JSON spec")
    parser.add_argument("--out", help="Output prefix; defaults to JSON output or file stem")
    args = parser.parse_args()

    spec_path = Path(args.json_spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    prefix = args.out or spec.get("output") or spec_path.with_suffix("").name
    render_png(spec, Path(prefix + ".png"))
    render_svg(spec, Path(prefix + ".svg"))
    print(prefix + ".png")
    print(prefix + ".svg")


if __name__ == "__main__":
    main()
