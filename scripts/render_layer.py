# -*- coding: utf-8 -*-
"""Render an outlined text layer as RGBA with supersampling (portable PIL+numpy only).

render_layer(...) -> RGBA layer cropped to alpha > threshold
composite_center(...) / composite_left(...) -> paste on a PIL RGBA image, return (px, py)

Notes:
- size is the final pixel em size; ss=4 (or 2 for very large title text) gives smooth outline AA.
- stroke is final outline width in final pixels (float is rounded at supersampled scale).
- tracking is extra spacing between characters in final pixels.
- fill/outline are (r,g,b) 0-255 tuples. Use outline=None or stroke=0 for no outline.
- For TTC collections pass font_index; for OTF/TTF use 0.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Common CJK sans fonts; pass font_path explicitly if your environment differs.
FONT_CANDIDATES = [
    (r'C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf', 0),
    (r'C:\Windows\Fonts\Noto Sans SC Medium (TrueType).otf', 0),
    (r'C:\Windows\Fonts\msyhbd.ttc', 0),
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 2),
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 2),
]


def find_font(preferred=None, font_index=None):
    """Return (path, index) for the first available candidate, or raise a clear error."""
    cands = []
    if preferred:
        cands.append((str(preferred), 0 if font_index is None else font_index))
    cands += FONT_CANDIDATES
    for p, idx in cands:
        if Path(p).exists():
            return p, idx
    raise FileNotFoundError('No CJK font found; pass font_path and font_index explicitly')


def render_layer(text, font_path, size, fill, outline=None, stroke=0.0, tracking=0.0,
                 font_index=0, ss=4, threshold=8):
    """Draw text glyph-by-glyph at size*ss, downsample, crop to non-transparent ink.

    Each character is drawn separately so tracking is controllable; PIL draws stroke behind fill
    in the same call. Returns a tightly cropped RGBA image (alpha > threshold).
    """
    if not text:
        raise ValueError('empty text')
    font = ImageFont.truetype(font_path, int(round(size * ss)), index=font_index)
    tr = tracking * ss
    sw = int(round(stroke * ss)) if (outline is not None and stroke > 0) else 0
    xs = []
    cur = 0.0
    for ch in text:
        xs.append(cur)
        cur += font.getlength(ch) + tr
    total = cur - tr
    pad = int(math.ceil(size * ss * 1.2)) + sw + 24
    W0 = int(math.ceil(total)) + 2 * pad + 2 * sw + 8
    H0 = int(math.ceil(size * ss * 2.2)) + 2 * pad + 8
    W0 = ((W0 + ss - 1) // ss) * ss
    H0 = ((H0 + ss - 1) // ss) * ss
    tmp = Image.new('RGBA', (W0, H0), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    fcol = tuple(fill) + (255,)
    ocol = tuple(outline) + (255,) if sw else fcol
    for ch, x in zip(text, xs):
        d.text((pad + x, pad), ch, font=font, fill=fcol, anchor='la',
               stroke_width=sw, stroke_fill=ocol)
    if ss > 1:
        tmp = tmp.resize((W0 // ss, H0 // ss), Image.Resampling.LANCZOS)
    a = np.asarray(tmp)[..., 3]
    ys, xs_ = np.nonzero(a > threshold)
    if len(xs_) == 0:
        raise ValueError('render produced no ink: ' + repr(text))
    return tmp.crop((int(xs_.min()), int(ys.min()), int(xs_.max()) + 1, int(ys.max()) + 1))


def composite_left(dst_rgba, layer, px, py):
    """Alpha-composite layer at outer left x=px and top y=py (dst_rgba is PIL RGBA, modified in place)."""
    dst_rgba.alpha_composite(layer, (int(px), int(py)))
    return int(px), int(py)


def composite_center(dst_rgba, layer, cx, cy):
    """Alpha-composite layer centered at (cx,cy) (pixel centers, may be .5), in place."""
    px = int(round(cx - (layer.width - 1) / 2.0))
    py = int(round(cy - (layer.height - 1) / 2.0))
    dst_rgba.alpha_composite(layer, (px, py))
    return px, py
