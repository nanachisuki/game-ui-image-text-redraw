"""Smoke tests for the two reusable helpers.

These tests intentionally use synthetic pixels, not game assets.
They verify API contracts, not visual quality on a real UI.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from directional_inpaint import inpaint_directional  # noqa: E402
from render_layer import (  # noqa: E402
    composite_center,
    composite_left,
    render_layer,
)


def _find_test_latin_font() -> str:
    candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    raise unittest.SkipTest("No basic Latin TrueType font available for the render test")


class DirectionalInpaintTests(unittest.TestCase):
    def test_empty_mask_returns_an_unchanged_copy(self) -> None:
        rng = np.random.default_rng(0)
        bgr = rng.integers(0, 256, size=(32, 40, 3), dtype=np.uint8)
        out = inpaint_directional(bgr, np.zeros((32, 40), dtype=bool))

        self.assertIsNot(out, bgr)
        self.assertEqual(out.dtype, np.uint8)
        self.assertEqual(out.shape, bgr.shape)
        np.testing.assert_array_equal(out, bgr)

    def test_pixels_outside_mask_are_byte_for_byte_unchanged(self) -> None:
        yy, xx = np.mgrid[0:48, 0:64]
        bgr = np.empty((48, 64, 3), dtype=np.uint8)
        bgr[..., 0] = (20 + xx * 2).astype(np.uint8)
        bgr[..., 1] = (40 + yy * 2).astype(np.uint8)
        bgr[..., 2] = (100 + ((xx + yy) // 2)).astype(np.uint8)
        # A short, thin horizontal stroke: the intended use case for this helper.
        bgr[23:25, 28:36] = (5, 5, 5)
        mask = np.zeros((48, 64), dtype=bool)
        mask[23:25, 28:36] = True

        out = inpaint_directional(bgr, mask)

        self.assertEqual(out.dtype, np.uint8)
        np.testing.assert_array_equal(out[~mask], bgr[~mask])
        self.assertTrue(np.isfinite(out.astype(np.float64)).all())
        self.assertFalse(np.all(out[mask] == 5))


class RenderLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.font_path = _find_test_latin_font()

    def test_render_layer_returns_non_empty_rgba(self) -> None:
        layer = render_layer(
            "Test",
            self.font_path,
            size=22,
            fill=(255, 255, 255),
            outline=(12, 32, 64),
            stroke=1.5,
            tracking=0.5,
            ss=4,
        )
        self.assertEqual(layer.mode, "RGBA")
        self.assertGreater(layer.width, 0)
        self.assertGreater(layer.height, 0)
        alpha = np.asarray(layer)[..., 3]
        self.assertGreater(int((alpha > 8).sum()), 0)
        self.assertGreater(int(alpha.max()), 200)

    def test_composite_positions_stay_inside_canvas(self) -> None:
        layer = render_layer(
            "A",
            self.font_path,
            size=16,
            fill=(255, 255, 255),
            stroke=0,
            ss=2,
        )
        left = Image.new("RGBA", (80, 48), (10, 20, 30, 255))
        x, y = composite_left(left, layer, 8, 8)
        self.assertEqual((x, y), (8, 8))
        self.assertLessEqual(x + layer.width, left.width)
        self.assertLessEqual(y + layer.height, left.height)
        alpha = np.asarray(layer)[..., 3]
        ink_y, ink_x = np.argwhere(alpha == alpha.max())[0]
        self.assertNotEqual(
            left.getpixel((8 + int(ink_x), 8 + int(ink_y))),
            (10, 20, 30, 255),
        )

        center = Image.new("RGBA", (80, 48), (10, 20, 30, 255))
        x, y = composite_center(center, layer, 40, 24)
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)
        self.assertLessEqual(x + layer.width, center.width)
        self.assertLessEqual(y + layer.height, center.height)
        self.assertNotEqual(center.tobytes(), Image.new("RGBA", (80, 48), (10, 20, 30, 255)).tobytes())


if __name__ == "__main__":
    unittest.main()
