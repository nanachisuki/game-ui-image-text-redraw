#!/usr/bin/env python3
"""Generate the README / GitHub Social Preview banner.

The image is a conceptual illustration, not a screenshot of a real game.
Requires Pillow and NumPy. The committed banner.png is the primary deliverable;
run this script to regenerate it after design changes.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 640
S = 2  # supersampling factor for shapes and text
HERE = Path(__file__).resolve().parent
OUT = HERE / "banner.png"


def C(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def SX(value: float) -> int:
    return int(round(value * S))


def pick_font(candidates: list[tuple[str, int]]) -> tuple[str, int]:
    for path, index in candidates:
        if Path(path).exists():
            return path, index
    raise FileNotFoundError(
        "No usable font found for the banner. Add a local path to FONT_CANDIDATES."
    )


FONT_CANDIDATES = {
    "bold": [
        (r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf", 0),
        (r"C:\Windows\Fonts\msyhbd.ttc", 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2),
        ("/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc", 2),
        ("/System/Library/Fonts/PingFang.ttc", 0),
    ],
    "medium": [
        (r"C:\Windows\Fonts\Noto Sans SC Medium (TrueType).otf", 0),
        (r"C:\Windows\Fonts\msyh.ttc", 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 2),
        ("/usr/share/fonts/truetype/noto/NotoSansCJK-Medium.ttc", 2),
        ("/System/Library/Fonts/PingFang.ttc", 0),
    ],
    "regular": [
        (r"C:\Windows\Fonts\Noto Sans SC (TrueType).otf", 0),
        (r"C:\Windows\Fonts\msyh.ttc", 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2),
        ("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", 2),
        ("/System/Library/Fonts/PingFang.ttc", 0),
    ],
    "mono": [
        (r"C:\Windows\Fonts\consolab.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 0),
        ("/System/Library/Fonts/SFNSMono.ttf", 0),
    ],
}


def load_font(kind: str, size: float) -> ImageFont.FreeTypeFont:
    path, index = pick_font(FONT_CANDIDATES[kind])
    return ImageFont.truetype(path, int(round(size * S)), index=index)


def tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
    tracking: float = 0.0,
) -> None:
    """Draw left-aligned text with extra tracking, using a baseline anchor."""
    x, y = xy
    for char in text:
        draw.text((SX(x), SX(y)), char, font=font, fill=fill, anchor="ls")
        x += draw.textlength(char, font=font) / S + tracking


def tracked_width(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: float
) -> float:
    return (
        sum(draw.textlength(char, font=font) for char in text) / S
        + tracking * max(0, len(text) - 1)
    )


def dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    fill: tuple[int, ...],
    width: float = 1.5,
    dash: float = 7.0,
    gap: float = 5.0,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    length = math.hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    pos = 0.0
    while pos < length:
        end = min(pos + dash, length)
        draw.line(
            (SX(x1 + dx * pos), SX(y1 + dy * pos), SX(x1 + dx * end), SX(y1 + dy * end)),
            fill=fill,
            width=SX(width),
        )
        pos += dash + gap


def dashed_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    fill: tuple[int, ...],
    **kwargs,
) -> None:
    x0, y0, x1, y1 = box
    dashed_line(draw, (x0, y0), (x1, y0), fill, **kwargs)
    dashed_line(draw, (x1, y0), (x1, y1), fill, **kwargs)
    dashed_line(draw, (x1, y1), (x0, y1), fill, **kwargs)
    dashed_line(draw, (x0, y1), (x0, y0), fill, **kwargs)


def gradient_text(
    canvas: Image.Image,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    left: tuple[int, int, int],
    right: tuple[int, int, int],
) -> None:
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).text((SX(xy[0]), SX(xy[1])), text, font=font, fill=255, anchor="lt")
    bbox = mask.getbbox()
    if not bbox:
        return
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    t = np.linspace(0.0, 1.0, bw, dtype=np.float32)[None, :, None]
    a = np.array(left, dtype=np.float32)[None, None, :]
    b = np.array(right, dtype=np.float32)[None, None, :]
    line = (a * (1.0 - t) + b * t).astype(np.uint8)
    grad = np.repeat(line, bh, axis=0)
    grad_img = Image.fromarray(grad, "RGB").convert("RGBA")
    grad_img.putalpha(mask.crop(bbox))
    canvas.alpha_composite(grad_img, (bbox[0], bbox[1]))


def make_background() -> Image.Image:
    w, h = W * S, H * S
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    top = np.array(C("#06142B"), dtype=np.float32)
    bottom = np.array(C("#143471"), dtype=np.float32)
    t = np.clip(0.70 * x + 0.36 * y, 0.0, 1.0)[..., None]
    col = top[None, None, :] * (1.0 - t) + bottom[None, None, :] * t

    # Cyan glow around the UI card area.
    glow = np.exp(-(((x - 0.82) / 0.25) ** 2 + ((y - 0.50) / 0.37) ** 2) * 2.0)
    glow_col = np.array([46, 156, 255], dtype=np.float32)
    col = col + (glow_col[None, None, :] - col) * glow[..., None] * 0.30

    # Warm accent in the lower-left corner.
    warm = np.exp(-(((x - 0.06) / 0.24) ** 2 + ((y - 1.08) / 0.34) ** 2) * 2.0)
    warm_col = np.array([255, 168, 86], dtype=np.float32)
    col = col + (warm_col[None, None, :] - col) * warm[..., None] * 0.085

    # Gentle vignette and dithering to keep the gradients from banding.
    vignette = np.clip(1.10 - 0.28 * ((x - 0.5) ** 2 + (y - 0.47) ** 2), 0.76, 1.0)
    col *= vignette[..., None]
    rng = np.random.default_rng(20261228)
    col += rng.normal(0.0, 0.75, col.shape).astype(np.float32)
    col = np.clip(col, 0, 255).astype(np.uint8)
    return Image.fromarray(col, "RGB").convert("RGBA")


def build_card() -> Image.Image:
    """Build the stylized settings card at Sx resolution."""
    cw, ch = SX(360), SX(430)
    x = np.linspace(0.0, 1.0, cw, dtype=np.float32)[None, :]
    y = np.linspace(0.0, 1.0, ch, dtype=np.float32)[:, None]
    top = np.array(C("#18488F"), dtype=np.float32)
    bottom = np.array(C("#0A2146"), dtype=np.float32)
    t = np.clip(0.42 * x + 0.78 * y, 0.0, 1.0)[..., None]
    col = top[None, None, :] * (1.0 - t) + bottom[None, None, :] * t
    # Soft highlight in the upper-left of the card.
    hi = np.exp(-(((x - 0.14) / 0.45) ** 2 + ((y - 0.06) / 0.28) ** 2) * 2.0)
    col = col + np.array([37, 89, 162], dtype=np.float32)[None, None, :] * hi[..., None] * 0.35
    card = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(card)

    # Top bar.
    d.rectangle((0, 0, cw, SX(48)), fill=C("#081B3B") + (255,))
    d.line((0, SX(48), cw, SX(48)), fill=(62, 104, 170, 255), width=SX(1))
    for i, dot in enumerate(("#FB7185", "#FBBF24", "#4ADE80")):
        cx, cy = SX(24 + i * 16), SX(24)
        r = SX(4.2)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C(dot) + (255,))
    f_top = load_font("mono", 10.5)
    tracked(d, (78, 28), "SETTINGS / UI TEXT", f_top, (139, 175, 231), 1.25)
    f_cn = load_font("medium", 10.5)
    d.rounded_rectangle((SX(310), SX(13), SX(342), SX(35)), radius=SX(7), fill=(75, 210, 230, 255))
    d.text((SX(326), SX(24)), "中", font=f_cn, fill=(4, 25, 45, 255), anchor="mm")

    # Small "pixel probed" pill.
    f_pill = load_font("mono", 9.2)
    d.rounded_rectangle(
        (SX(28), SX(65), SX(160), SX(87)), radius=SX(7), fill=(11, 48, 85, 255), outline=(64, 174, 208, 255), width=SX(1)
    )
    tracked(d, (39, 79), "PIXEL PROBED", f_pill, (130, 235, 247), 1.0)

    # Title and its dashed measurement box.
    f_title = load_font("bold", 36)
    tx, ty = 28, 98
    title_bbox = d.textbbox((SX(tx), SX(ty)), "声音设置", font=f_title, anchor="lt", stroke_width=SX(0.8))
    d.text((SX(tx + 1.2), SX(ty + 1.8)), "声音设置", font=f_title, fill=(4, 15, 35, 255), anchor="lt", stroke_width=SX(0.8), stroke_fill=(4, 15, 35, 255))
    d.text((SX(tx), SX(ty)), "声音设置", font=f_title, fill=C("#F8FCFF") + (255,), anchor="lt", stroke_width=SX(0.8), stroke_fill=(12, 37, 72, 255))
    box = (
        title_bbox[0] / S - 7,
        title_bbox[1] / S - 5,
        title_bbox[2] / S + 7,
        title_bbox[3] / S + 5,
    )
    dashes = Image.new("RGBA", card.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dashes)
    dashed_rect(dd, box, (105, 230, 245, 210), width=1.3, dash=6.0, gap=4.5)
    for cx, cy in ((box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])):
        dd.rectangle(
            (SX(cx - 2.5), SX(cy - 2.5), SX(cx + 2.5), SX(cy + 2.5)),
            fill=(105, 230, 245, 245),
        )
    card = Image.alpha_composite(card, dashes)
    d = ImageDraw.Draw(card)

    # Subcaption.
    f_small = load_font("medium", 12.5)
    d.text((SX(29), SX(161)), "逐像素量色  ·  描边  ·  字号  ·  字距", font=f_small, fill=(155, 190, 235, 255), anchor="lt")

    # Setting rows with sliders.
    f_row = load_font("medium", 19.5)
    f_row_bold = load_font("bold", 19.5)
    rows = [
        ("主音量", 0.72, True, 178, 228),
        ("背景音乐", 0.48, False, 237, 285),
        ("环境音效", 0.84, False, 294, 342),
    ]
    for label, value, selected, y0, y1 in rows:
        center = (y0 + y1) / 2
        fill = C("#1A468D") + (255,) if selected else C("#123366") + (255,)
        outline = (86, 186, 246, 255) if selected else (43, 82, 141, 255)
        d.rounded_rectangle(
            (SX(20), SX(y0), SX(340), SX(y1)),
            radius=SX(12),
            fill=fill,
            outline=outline,
            width=SX(1.4 if selected else 1.0),
        )
        d.text(
            (SX(34), SX(center - 0.5)),
            label,
            font=f_row_bold if selected else f_row,
            fill=(247, 251, 255, 255) if selected else (200, 220, 246, 255),
            anchor="lm",
        )
        track_x0, track_x1 = 154, 322
        cy = center + 1
        d.rounded_rectangle(
            (SX(track_x0), SX(cy - 3), SX(track_x1), SX(cy + 3)),
            radius=SX(3),
            fill=(35, 71, 124, 255),
        )
        fill_x1 = track_x0 + (track_x1 - track_x0) * value
        d.rounded_rectangle(
            (SX(track_x0), SX(cy - 3), SX(fill_x1), SX(cy + 3)),
            radius=SX(3),
            fill=(87, 226, 241, 255) if selected else (74, 186, 222, 255),
        )
        kr = 7.2
        kx = SX(fill_x1)
        ky = SX(cy)
        d.ellipse(
            (kx - SX(kr + 2.0), ky - SX(kr + 2.0), kx + SX(kr + 2.0), ky + SX(kr + 2.0)),
            fill=(12, 42, 79, 255),
        )
        d.ellipse(
            (kx - SX(kr), ky - SX(kr), kx + SX(kr), ky + SX(kr)),
            fill=(239, 252, 255, 255),
            outline=(99, 231, 244, 255),
            width=SX(1.4),
        )

    # Footer controls.
    d.line((SX(26), SX(354), SX(334), SX(354)), fill=(52, 91, 147, 255), width=SX(1))
    f_footer = load_font("medium", 16.5)
    d.text((SX(30), SX(380)), "自动保存", font=f_footer, fill=(163, 191, 230, 255), anchor="lm")
    d.rounded_rectangle((SX(126), SX(369), SX(170), SX(394)), radius=SX(12), fill=(45, 183, 199, 255))
    d.ellipse((SX(148), SX(372), SX(167), SX(391)), fill=(239, 252, 255, 255))

    f_button = load_font("bold", 17.5)
    d.rounded_rectangle((SX(214), SX(359), SX(336), SX(405)), radius=SX(12), fill=(84, 224, 240, 255))
    d.text((SX(275), SX(382)), "应用", font=f_button, fill=(5, 28, 51, 255), anchor="mm")

    # Rounded card outline.
    d.rounded_rectangle(
        (SX(1), SX(1), cw - SX(1), ch - SX(1)),
        radius=SX(25),
        outline=(99, 163, 236, 175),
        width=SX(1.6),
    )

    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=SX(25), fill=255)
    card.putalpha(mask)
    return card


def add_chip_row(canvas: Image.Image, x: float, y: float, labels: list[str]) -> None:
    d = ImageDraw.Draw(canvas)
    f = load_font("medium", 17.5)
    for label in labels:
        tw = d.textlength(label, font=f) / S
        w = tw + 37
        h = 38
        d.rounded_rectangle(
            (SX(x), SX(y), SX(x + w), SX(y + h)),
            radius=SX(12),
            fill=(15, 45, 91, 255),
            outline=(51, 102, 166, 255),
            width=SX(1.2),
        )
        d.ellipse(
            (SX(x + 14), SX(y + h / 2 - 2.6), SX(x + 19.2), SX(y + h / 2 + 2.6)),
            fill=(101, 229, 244, 255),
        )
        d.text((SX(x + 27), SX(y + h / 2 - 0.5)), label, font=f, fill=(220, 234, 255, 255), anchor="lm")
        x += w + 11


def main() -> None:
    canvas = make_background()
    d = ImageDraw.Draw(canvas)

    # Subtle dot grid across the background.
    dots = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(dots)
    for gx in range(34, W, 28):
        for gy in range(28, H, 28):
            r = 1.15 if (gx // 28 + gy // 28) % 4 else 1.55
            gd.ellipse(
                (SX(gx - r), SX(gy - r), SX(gx + r), SX(gy + r)),
                fill=(126, 179, 255, 27 if r < 1.4 else 46),
            )
    canvas = Image.alpha_composite(canvas, dots)
    d = ImageDraw.Draw(canvas)

    # Decorative orbit lines behind the card.
    deco = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    de = ImageDraw.Draw(deco)
    de.ellipse((SX(810), SX(-86), SX(1420), SX(524)), outline=(120, 188, 255, 27), width=SX(1.4))
    de.ellipse((SX(914), SX(46), SX(1254), SX(386)), outline=(120, 188, 255, 20), width=SX(1.2))
    canvas = Image.alpha_composite(canvas, deco)
    d = ImageDraw.Draw(canvas)

    # Logo tile and brand line.
    icon_box = (SX(72), SX(58), SX(126), SX(112))
    d.rounded_rectangle(icon_box, radius=SX(14), fill=(83, 221, 238, 255))
    d.rounded_rectangle((SX(74), SX(60), SX(124), SX(70)), radius=SX(5), fill=(159, 244, 251, 140))
    f_logo = load_font("bold", 34)
    d.text((SX(99), SX(82)), "文", font=f_logo, fill=(5, 29, 53, 255), anchor="mm")
    f_brand = load_font("bold", 17.5)
    tracked(d, (141, 79), "GAME UI / REDRAW", f_brand, (244, 249, 255), 1.4)
    f_brand_sub = load_font("mono", 10.5)
    tracked(d, (142, 102), "PIXEL-FIRST LOCALIZATION · AGENT SKILL", f_brand_sub, (101, 221, 240), 1.15)

    # Version / license pill top right.
    f_v = load_font("mono", 11.0)
    pill_text = "v1.0  ·  MIT"
    ptw = tracked_width(d, pill_text, f_v, 1.2)
    px1, py0, ph = 1209, 61, 32
    px0 = px1 - ptw - 30
    d.rounded_rectangle(
        (SX(px0), SX(py0), SX(px1), SX(py0 + ph)),
        radius=SX(16),
        fill=(12, 39, 78, 255),
        outline=(55, 102, 166, 255),
        width=SX(1.2),
    )
    tracked(d, (px0 + 15, py0 + 21), pill_text, f_v, (167, 204, 245), 1.2)

    # Kicker.
    f_kicker = load_font("mono", 12.5)
    tracked(d, (74, 158), "TEXTURE TRUTH, PIXEL BY PIXEL", f_kicker, (101, 231, 244), 2.0)

    # Headline.
    f_head = load_font("bold", 66)
    d.text((SX(71), SX(183)), "把旧字擦干净，", font=f_head, fill=(247, 251, 255, 255), anchor="lt")
    gradient_text(canvas, (71, 260), "把中文画得像原生。", f_head, (93, 228, 247), (218, 249, 255))
    d = ImageDraw.Draw(canvas)

    # Subtitle and process line.
    f_sub = load_font("medium", 22.5)
    d.text((SX(74), SX(352)), "给汉化者的像素级贴图文字重绘工作流", font=f_sub, fill=(197, 215, 243, 255), anchor="lt")
    f_steps = load_font("mono", 12.0)
    tracked(
        d,
        (75, 417),
        "TRIAGE  →  MEASURE  →  ERASE  →  REDRAW  →  VERIFY",
        f_steps,
        (109, 204, 234),
        1.55,
    )

    add_chip_row(canvas, 73, 444, ["分区去字", "超采样重绘", "逐字节断言", "合成预览复核"])

    # Footer line.
    f_foot = load_font("mono", 10.8)
    tracked(d, (74, 582), "LOCAL-FIRST  ·  PIXEL-MEASURED  ·  READBACK VERIFIED", f_foot, (124, 156, 203), 1.15)

    # Card shadow and card.
    x0, y0 = 835, 112
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (SX(x0 + 12), SX(y0 + 18), SX(x0 + 360 + 12), SX(y0 + 430 + 18)),
        radius=SX(28),
        fill=(0, 7, 24, 190),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=26 * S))
    canvas = Image.alpha_composite(canvas, shadow)

    card = build_card()
    canvas.alpha_composite(card, (SX(x0), SX(y0)))
    d = ImageDraw.Draw(canvas)

    # A small verification seal floating below the card.
    seal_text = "READBACK + VISUAL CHECK"
    f_seal = load_font("mono", 10.2)
    stw = tracked_width(d, seal_text, f_seal, 1.1)
    sx1, sy0 = x0 + 354, y0 + 448
    sx0 = sx1 - stw - 42
    d.rounded_rectangle(
        (SX(sx0), SX(sy0), SX(sx1), SX(sy0 + 30)),
        radius=SX(15),
        fill=(9, 35, 68, 255),
        outline=(53, 129, 164, 255),
        width=SX(1.1),
    )
    d.ellipse((SX(sx0 + 12), SX(sy0 + 13), SX(sx0 + 17), SX(sy0 + 18)), fill=(83, 224, 185, 255))
    tracked(d, (sx0 + 24, sy0 + 20), seal_text, f_seal, (158, 220, 229), 1.1)

    final = canvas.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    final.save(OUT, "PNG", optimize=True)
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
