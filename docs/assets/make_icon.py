#!/usr/bin/env python3
"""Generate the transparent 512px plugin icon used by DSH and the market."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 512
SS = 4
HERE = Path(__file__).resolve().parent
OUT = HERE / "icon.png"

FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf", 0),
    (r"C:\Windows\Fonts\msyhbd.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2),
    ("/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc", 2),
    ("/System/Library/Fonts/PingFang.ttc", 0),
]


def main() -> None:
    for font_path, index in FONT_CANDIDATES:
        if Path(font_path).exists():
            break
    else:
        raise FileNotFoundError("No CJK font found for the plugin icon")

    hi = SIZE * SS
    canvas = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(font_path, int(hi * 0.78), index=index)
    stroke = int(hi * 0.024)

    box = draw.textbbox((0, 0), "文", font=font, anchor="lt", stroke_width=stroke)
    x = (hi - (box[2] - box[0])) // 2 - box[0]
    y = (hi - (box[3] - box[1])) // 2 - box[1]
    draw.text(
        (x, y),
        "文",
        font=font,
        fill=(96, 231, 246, 255),
        stroke_width=stroke,
        stroke_fill=(5, 24, 49, 255),
        anchor="lt",
    )

    # One warm accent pixel nods to the redrawn text without adding small details.
    px, py, unit = int(hi * 0.76), int(hi * 0.78), int(hi * 0.062)
    draw.rounded_rectangle((px, py, px + unit, py + unit), radius=int(unit * 0.22), fill=(255, 204, 112, 255))

    icon = canvas.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    icon.save(OUT, "PNG", optimize=True)
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {SIZE}x{SIZE})")


if __name__ == "__main__":
    main()
