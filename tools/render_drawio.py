# -*- coding: utf-8 -*-
"""Generic drawio (.drawio mxGraphModel) -> PNG renderer using PIL.
Parses vertex/edge mxCells directly from the XML and draws them, reading
style attributes (fillColor, strokeColor, rounded, fontSize, fontStyle).
Usage: python tools/render_drawio.py <in.drawio> <out.png> [scale]
"""
import sys
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6


def parse_style(style):
    d = {}
    if not style:
        return d
    for part in style.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            d[k] = v
        else:
            d[part] = True
    return d


def hex_to_rgb(h, default=(255, 255, 255)):
    if not h or not h.startswith("#"):
        return default
    h = h.lstrip("#")
    if len(h) != 6:
        return default
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def get_font(size, bold):
    size = max(6, int(size))
    names = ["arialbd.ttf", "Arial Bold.ttf"] if bold else ["arial.ttf", "Arial.ttf"]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            continue
    try:
        return ImageFont.truetype("C:\\Windows\\Fonts\\" + ("arialbd.ttf" if bold else "arial.ttf"), size)
    except Exception:
        return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    tree = ET.parse(in_path)
    root = tree.getroot()
    model = root.find(".//mxGraphModel")
    page_w = float(model.get("pageWidth", "1200"))
    page_h = float(model.get("pageHeight", "750"))

    cells = {}
    for cell in root.iter("mxCell"):
        cells[cell.get("id")] = cell

    img = Image.new("RGB", (int(page_w * SCALE), int(page_h * SCALE)), (13, 17, 23))
    draw = ImageDraw.Draw(img)

    def exit_point(geo, style):
        x = float(geo.get("x", 0))
        y = float(geo.get("y", 0))
        w = float(geo.get("width", 0))
        h = float(geo.get("height", 0))
        ex = style.get("exitX")
        ey = style.get("exitY")
        if ex is not None and ey is not None:
            return x + float(ex) * w, y + float(ey) * h
        return x + w / 2, y + h / 2

    def entry_point(geo, style):
        x = float(geo.get("x", 0))
        y = float(geo.get("y", 0))
        w = float(geo.get("width", 0))
        h = float(geo.get("height", 0))
        ex = style.get("entryX")
        ey = style.get("entryY")
        if ex is not None and ey is not None:
            return x + float(ex) * w, y + float(ey) * h
        return x + w / 2, y + h / 2

    # Single pass in document order, exactly like real mxGraph z-ordering: a cell
    # (edge or vertex) always paints on top of every cell that precedes it in the
    # XML, regardless of type. Drawing all edges first (as a prior version of this
    # script did) let a later full-canvas background vertex paint over them.
    for cell in root.iter("mxCell"):
        if cell.get("edge") == "1":
            style = parse_style(cell.get("style"))
            src = cells.get(cell.get("source"))
            tgt = cells.get(cell.get("target"))
            if src is None or tgt is None:
                continue
            sg = src.find("mxGeometry")
            tg = tgt.find("mxGeometry")
            if sg is None or tg is None:
                continue
            sx, sy = exit_point(sg, style)
            tx, ty = entry_point(tg, style)
            color = hex_to_rgb(style.get("strokeColor"), (80, 90, 110))
            width = max(1, int(float(style.get("strokeWidth", 1)) * SCALE * 0.7))
            draw.line([sx * SCALE, sy * SCALE, tx * SCALE, ty * SCALE], fill=color, width=width)
            continue

        if cell.get("vertex") != "1":
            continue
        geo = cell.find("mxGeometry")
        if geo is None:
            continue
        x = float(geo.get("x", 0)) * SCALE
        y = float(geo.get("y", 0)) * SCALE
        w = float(geo.get("width", 0)) * SCALE
        h = float(geo.get("height", 0)) * SCALE
        style = parse_style(cell.get("style"))
        value = cell.get("value") or ""

        if style.get("text"):
            font_size = float(style.get("fontSize", 11)) * SCALE
            bold = style.get("fontStyle") in ("1", "3")
            color = hex_to_rgb(style.get("fontColor"), (210, 215, 225))
            font = get_font(font_size, bold)
            align = style.get("align", "left")
            lines = wrap_text(draw, value, font, w if w > 0 else page_w * SCALE)
            ty = y
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                lw = bbox[2] - bbox[0]
                lx = x
                if align == "center":
                    lx = x + max(0, (w - lw) / 2)
                draw.text((lx, ty), line, fill=color, font=font)
                ty += (bbox[3] - bbox[1]) + 4 * SCALE
            continue

        if style.get("ellipse"):
            fill = hex_to_rgb(style.get("fillColor"), (229, 62, 62))
            draw.ellipse([x, y, x + w, y + h], fill=fill)
            continue

        # rounded/plain rectangle
        fill = hex_to_rgb(style.get("fillColor"), (22, 33, 62))
        stroke = style.get("strokeColor")
        stroke_rgb = None if stroke in (None, "none") else hex_to_rgb(stroke)
        stroke_w = max(1, int(float(style.get("strokeWidth", 1)) * SCALE))
        radius = 10 * SCALE if style.get("rounded") == "1" else 0
        if radius > 0:
            draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill,
                                    outline=stroke_rgb, width=stroke_w if stroke_rgb else 0)
        else:
            draw.rectangle([x, y, x + w, y + h], fill=fill,
                            outline=stroke_rgb, width=stroke_w if stroke_rgb else 0)

        if value:
            font_size = float(style.get("fontSize", 11)) * SCALE
            bold = style.get("fontStyle") in ("1", "3")
            color = hex_to_rgb(style.get("fontColor"), (255, 255, 255))
            font = get_font(font_size, bold)
            align = style.get("align", "center")
            valign = style.get("verticalAlign", "middle")
            pad = (style.get("spacingLeft"))
            pad_left = float(pad) * SCALE if pad else 0
            bbox = draw.textbbox((0, 0), value, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = x + pad_left if align == "left" else x + max(0, (w - tw) / 2)
            tyv = y + max(0, (h - th) / 2) if valign == "middle" else y
            draw.text((tx, tyv), value, fill=color, font=font)

    img.save(out_path)
    print("saved", out_path, img.size)


if __name__ == "__main__":
    main()
