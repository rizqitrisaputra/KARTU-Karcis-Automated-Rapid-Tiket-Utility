"""
Unit test ikon & logo GUI KARTU (gui/components/visual_utils.py).
Jalankan: python -m unittest test_icons -v   (butuh Pillow + customtkinter)
"""

import unittest

from gui import theme
from gui.components.visual_utils import (
    get_icon,
    get_brand_logo,
    create_app_icon_image,
)

IKON_BARU = ("user", "mail", "music", "qr")
IKON_LAMA = (
    "catalog", "ticket", "manifest", "search", "verify", "users", "refresh",
    "download", "copy", "close", "logout", "spark", "crown", "revenue",
    "seat", "chevron_left", "chevron_right", "calendar", "pin",
)


def _pixels(ctk_img):
    return ctk_img.cget("light_image").tobytes()


class TestIkon(unittest.TestCase):
    def test_semua_ikon_punya_gambar_sendiri_bukan_fallback(self):
        fallback = _pixels(get_icon("__tidak_ada__", theme.TEXT_PRIMARY, 16))
        for nama in IKON_LAMA + IKON_BARU:
            with self.subTest(ikon=nama):
                self.assertNotEqual(_pixels(get_icon(nama, theme.TEXT_PRIMARY, 16)), fallback)

    def test_ikon_baru_tidak_kosong_dan_unik(self):
        seen = set()
        for nama in IKON_BARU:
            with self.subTest(ikon=nama):
                img = get_icon(nama, "#FFFFFF", 16).cget("light_image")
                self.assertIsNotNone(img.getbbox(), "ikon transparan total")
                px = img.tobytes()
                self.assertNotIn(px, seen)
                seen.add(px)

    def test_ikon_mengikuti_ukuran_dan_warna(self):
        img = get_icon("user", "#FF0000", 20)
        self.assertEqual(img.cget("size"), (20, 20))
        self.assertNotEqual(_pixels(img), _pixels(get_icon("user", "#00FF00", 20)))


class TestLogo(unittest.TestCase):
    def test_brand_logo_ukuran_sesuai(self):
        logo = get_brand_logo(30)
        self.assertEqual(logo.cget("size"), (30, 30))

    def test_brand_logo_dicache(self):
        self.assertIs(get_brand_logo(30), get_brand_logo(30))

    def test_logo_dasar_rgba_transparan_di_sudut(self):
        im = create_app_icon_image(64)
        self.assertEqual(im.size, (64, 64))
        self.assertEqual(im.getpixel((0, 0))[3], 0)


if __name__ == "__main__":
    unittest.main()
