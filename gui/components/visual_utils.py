"""
Utility Visual & Ikon Vektor KARTU (gui/components/visual_utils.py)
Menyediakan:
- Loader TrueType font (Fira Sans, Noto Serif Display, Hack Mono) dengan fallback aman.
- Generator ikon vektor 3x supersampled HighDPI (CTkImage) — bebas emoji mentah.
- Generator poster konser editorial prosedural (baked badges + date stub + stage artwork).
- Generator latar Hero Spotlight panggung konser untuk Katalog.
- Ikon aplikasi title bar 64x64 RGBA & renderer E-Ticket Boarding Pass PNG TrueType.
"""

import math
import os
from typing import Dict, Tuple, Optional, Any
from PIL import Image, ImageDraw, ImageFont
import customtkinter as ctk

from gui import theme

# Cache memori agar render tetap ringan & instan
_POSTER_CACHE: Dict[Tuple, ctk.CTkImage] = {}
_HERO_CACHE: Dict[Tuple, ctk.CTkImage] = {}
_ICON_CACHE: Dict[Tuple[str, str, int], ctk.CTkImage] = {}
_FONT_PATH_CACHE: Dict[str, Optional[str]] = {}


def _hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    """Konversi string hex #RRGGBB ke tuple (R, G, B)."""
    hex_clean = hex_str.lstrip("#")
    if len(hex_clean) == 3:
        hex_clean = "".join([c * 2 for c in hex_clean])
    return int(hex_clean[0:2], 16), int(hex_clean[2:4], 16), int(hex_clean[4:6], 16)


def _find_font_path(kind: str) -> Optional[str]:
    """Mencari file TrueType terbaik untuk Pillow di sistem (Linux/Windows/macOS)."""
    if kind in _FONT_PATH_CACHE:
        return _FONT_PATH_CACHE[kind]

    candidates_map = {
        "ui_bold": [
            "/usr/share/fonts/TTF/FiraSans-Bold.ttf",
            "/usr/share/fonts/TTF/FiraSans-SemiBold.ttf",
            "/usr/share/fonts/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ],
        "ui_regular": [
            "/usr/share/fonts/TTF/FiraSans-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/TTF/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ],
        "display_bold": [
            "/usr/share/fonts/noto/NotoSerifDisplay-Bold.ttf",
            "/usr/share/fonts/TTF/FiraSans-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
            "C:/Windows/Fonts/georgiab.ttf",
        ],
        "mono_bold": [
            "/usr/share/fonts/TTF/Hack-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/liberation/LiberationMono-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "C:/Windows/Fonts/consolab.ttf",
        ],
        "mono_regular": [
            "/usr/share/fonts/TTF/Hack-Regular.ttf",
            "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
            "/usr/share/fonts/liberation/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "C:/Windows/Fonts/consola.ttf",
        ],
    }

    found = None
    for path in candidates_map.get(kind, []):
        if os.path.exists(path):
            found = path
            break
    _FONT_PATH_CACHE[kind] = found
    return found


def load_pil_font(kind: str, size: int):
    """Memuat ImageFont TrueType untuk Pillow dengan fallback aman."""
    path = _find_font_path(kind)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


# ==============================================================================
# 1. GENERATOR IKON VEKTOR HIGHDPI (BEBAS EMOJI MENTAH)
# ==============================================================================

def get_icon(name: str, color: str = theme.TEXT_PRIMARY, size: int = 16) -> ctk.CTkImage:
    """
    Merender ikon vektor minimal (stroke konsisten) pada supersampling 4x lalu
    downsampling LANCZOS untuk tepi sangat halus pada layar standar maupun HiDPI.
    """
    cache_key = (name, color.lower(), size)
    if cache_key in _ICON_CACHE:
        return _ICON_CACHE[cache_key]

    s = 4
    w = size * s
    im = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = _hex_to_rgb(color) + (255,)
    sw = max(2, int(round(1.65 * s)))  # stroke width konsisten

    def pt(x, y):
        return (int(round(x * w)), int(round(y * w)))

    if name == "catalog":
        # 4 kotak panggung/katalog rapi (2x2 rounded squares)
        r = int(0.08 * w)
        d.rounded_rectangle([pt(0.12, 0.12), pt(0.45, 0.45)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.55, 0.12), pt(0.88, 0.45)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.12, 0.55), pt(0.45, 0.88)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.55, 0.55), pt(0.88, 0.88)], radius=r, fill=rgb)

    elif name == "ticket":
        # Stub tiket konser dengan garis perforasi vertikal
        r = int(0.10 * w)
        d.rounded_rectangle([pt(0.10, 0.22), pt(0.90, 0.78)], radius=r, outline=rgb, width=sw)
        # Garis sobek putus-putus
        d.line([pt(0.62, 0.26), pt(0.62, 0.40)], fill=rgb, width=sw)
        d.line([pt(0.62, 0.46), pt(0.62, 0.56)], fill=rgb, width=sw)
        d.line([pt(0.62, 0.62), pt(0.62, 0.74)], fill=rgb, width=sw)
        # Teks strip kecil kiri
        d.line([pt(0.24, 0.45), pt(0.48, 0.45)], fill=rgb, width=sw)
        d.line([pt(0.24, 0.58), pt(0.42, 0.58)], fill=rgb, width=sw)

    elif name == "manifest":
        # Ikon laporan / grafik bar vertikal 3 kolom
        d.line([pt(0.14, 0.84), pt(0.88, 0.84)], fill=rgb, width=sw)
        d.rounded_rectangle([pt(0.18, 0.52), pt(0.34, 0.84)], radius=int(0.04 * w), fill=rgb)
        d.rounded_rectangle([pt(0.42, 0.30), pt(0.58, 0.84)], radius=int(0.04 * w), fill=rgb)
        d.rounded_rectangle([pt(0.66, 0.16), pt(0.82, 0.84)], radius=int(0.04 * w), fill=rgb)

    elif name == "search":
        d.ellipse([pt(0.14, 0.14), pt(0.68, 0.68)], outline=rgb, width=sw)
        d.line([pt(0.62, 0.62), pt(0.86, 0.86)], fill=rgb, width=int(sw * 1.15))

    elif name == "verify":
        # Perisai dengan centang
        shield = [pt(0.50, 0.10), pt(0.84, 0.22), pt(0.84, 0.52), pt(0.50, 0.88), pt(0.16, 0.52), pt(0.16, 0.22)]
        d.polygon(shield, outline=rgb)
        # Tebalkan garis perisai
        for i in range(len(shield)):
            d.line([shield[i], shield[(i + 1) % len(shield)]], fill=rgb, width=sw)
        d.line([pt(0.35, 0.50), pt(0.47, 0.62), pt(0.68, 0.38)], fill=rgb, width=sw)

    elif name == "users":
        # Dua siluet penonton
        d.ellipse([pt(0.20, 0.18), pt(0.48, 0.46)], outline=rgb, width=sw)
        d.arc([pt(0.10, 0.54), pt(0.58, 0.96)], start=180, end=360, fill=rgb, width=sw)
        d.ellipse([pt(0.56, 0.24), pt(0.78, 0.46)], outline=rgb, width=sw)
        d.arc([pt(0.52, 0.58), pt(0.90, 0.94)], start=200, end=350, fill=rgb, width=sw)

    elif name == "refresh":
        d.arc([pt(0.16, 0.16), pt(0.84, 0.84)], start=40, end=325, fill=rgb, width=sw)
        d.polygon([pt(0.76, 0.14), pt(0.88, 0.36), pt(0.64, 0.34)], fill=rgb)

    elif name == "download":
        d.line([pt(0.50, 0.14), pt(0.50, 0.64)], fill=rgb, width=sw)
        d.line([pt(0.32, 0.46), pt(0.50, 0.66), pt(0.68, 0.46)], fill=rgb, width=sw)
        d.line([pt(0.18, 0.72), pt(0.18, 0.84), pt(0.82, 0.84), pt(0.82, 0.72)], fill=rgb, width=sw)

    elif name == "copy":
        r = int(0.08 * w)
        d.rounded_rectangle([pt(0.32, 0.14), pt(0.84, 0.66)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.16, 0.32), pt(0.68, 0.84)], radius=r, outline=rgb, width=sw)

    elif name == "close":
        d.line([pt(0.24, 0.24), pt(0.76, 0.76)], fill=rgb, width=sw)
        d.line([pt(0.76, 0.24), pt(0.24, 0.76)], fill=rgb, width=sw)

    elif name == "logout":
        d.line([pt(0.50, 0.16), pt(0.18, 0.16), pt(0.18, 0.84), pt(0.50, 0.84)], fill=rgb, width=sw)
        d.line([pt(0.42, 0.50), pt(0.84, 0.50)], fill=rgb, width=sw)
        d.line([pt(0.68, 0.34), pt(0.84, 0.50), pt(0.68, 0.66)], fill=rgb, width=sw)

    elif name == "spark":
        # Bintang 4-sisi (simbol animasi / live highlight)
        poly = [
            pt(0.50, 0.08), pt(0.60, 0.40), pt(0.92, 0.50), pt(0.60, 0.60),
            pt(0.50, 0.92), pt(0.40, 0.60), pt(0.08, 0.50), pt(0.40, 0.40),
        ]
        d.polygon(poly, fill=rgb)

    elif name == "crown":
        poly = [
            pt(0.14, 0.72), pt(0.18, 0.32), pt(0.36, 0.50), pt(0.50, 0.24),
            pt(0.64, 0.50), pt(0.82, 0.32), pt(0.86, 0.72),
        ]
        d.polygon(poly, fill=rgb)
        d.rounded_rectangle([pt(0.14, 0.76), pt(0.86, 0.84)], radius=int(0.03 * w), fill=rgb)

    elif name == "revenue":
        # Koin / graf garis naik
        d.line([pt(0.14, 0.74), pt(0.38, 0.48), pt(0.56, 0.60), pt(0.86, 0.24)], fill=rgb, width=sw)
        d.line([pt(0.68, 0.24), pt(0.86, 0.24), pt(0.86, 0.42)], fill=rgb, width=sw)

    elif name == "seat":
        # Kursi stadion / panggung
        r = int(0.08 * w)
        d.rounded_rectangle([pt(0.24, 0.16), pt(0.76, 0.56)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.16, 0.54), pt(0.84, 0.74)], radius=r, outline=rgb, width=sw)
        d.line([pt(0.26, 0.74), pt(0.26, 0.88)], fill=rgb, width=sw)
        d.line([pt(0.74, 0.74), pt(0.74, 0.88)], fill=rgb, width=sw)

    elif name == "chevron_left":
        d.line([pt(0.62, 0.20), pt(0.32, 0.50), pt(0.62, 0.80)], fill=rgb, width=sw)

    elif name == "chevron_right":
        d.line([pt(0.38, 0.20), pt(0.68, 0.50), pt(0.38, 0.80)], fill=rgb, width=sw)

    elif name == "calendar":
        r = int(0.08 * w)
        d.rounded_rectangle([pt(0.14, 0.24), pt(0.86, 0.86)], radius=r, outline=rgb, width=sw)
        d.line([pt(0.14, 0.44), pt(0.86, 0.44)], fill=rgb, width=sw)
        d.line([pt(0.32, 0.14), pt(0.32, 0.30)], fill=rgb, width=sw)
        d.line([pt(0.68, 0.14), pt(0.68, 0.30)], fill=rgb, width=sw)

    elif name == "pin":
        d.ellipse([pt(0.24, 0.14), pt(0.76, 0.64)], outline=rgb, width=sw)
        d.ellipse([pt(0.41, 0.31), pt(0.59, 0.49)], fill=rgb)
        d.line([pt(0.29, 0.54), pt(0.50, 0.88), pt(0.71, 0.54)], fill=rgb, width=sw)

    elif name == "user":
        # Siluet satu orang (kepala + bahu)
        d.ellipse([pt(0.32, 0.14), pt(0.68, 0.50)], outline=rgb, width=sw)
        d.arc([pt(0.16, 0.56), pt(0.84, 1.08)], start=180, end=360, fill=rgb, width=sw)

    elif name == "mail":
        # Amplop dengan lipatan V
        d.rounded_rectangle([pt(0.12, 0.22), pt(0.88, 0.78)], radius=int(0.08 * w), outline=rgb, width=sw)
        d.line([pt(0.14, 0.28), pt(0.50, 0.56), pt(0.86, 0.28)], fill=rgb, width=sw)

    elif name == "music":
        # Not musik ganda (konser)
        d.line([pt(0.38, 0.22), pt(0.38, 0.72)], fill=rgb, width=sw)
        d.line([pt(0.78, 0.14), pt(0.78, 0.62)], fill=rgb, width=sw)
        d.line([pt(0.38, 0.22), pt(0.78, 0.14)], fill=rgb, width=sw)
        d.ellipse([pt(0.18, 0.62), pt(0.40, 0.84)], fill=rgb)
        d.ellipse([pt(0.58, 0.54), pt(0.80, 0.76)], fill=rgb)

    elif name == "qr":
        # Tiga penanda sudut + titik data (QR E-Ticket)
        r = int(0.03 * w)
        d.rounded_rectangle([pt(0.12, 0.12), pt(0.42, 0.42)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.58, 0.12), pt(0.88, 0.42)], radius=r, outline=rgb, width=sw)
        d.rounded_rectangle([pt(0.12, 0.58), pt(0.42, 0.88)], radius=r, outline=rgb, width=sw)
        d.rectangle([pt(0.22, 0.22), pt(0.32, 0.32)], fill=rgb)
        d.rectangle([pt(0.68, 0.22), pt(0.78, 0.32)], fill=rgb)
        d.rectangle([pt(0.22, 0.68), pt(0.32, 0.78)], fill=rgb)
        d.rectangle([pt(0.58, 0.58), pt(0.70, 0.70)], fill=rgb)
        d.rectangle([pt(0.76, 0.76), pt(0.88, 0.88)], fill=rgb)

    else:
        d.ellipse([pt(0.25, 0.25), pt(0.75, 0.75)], fill=rgb)

    # Downsample ke 2x untuk Retina/HiDPI yang sangat tajam
    out_im = im.resize((size * 2, size * 2), Image.Resampling.LANCZOS)
    ctk_img = ctk.CTkImage(light_image=out_im, dark_image=out_im, size=(size, size))
    _ICON_CACHE[cache_key] = ctk_img
    return ctk_img


# ==============================================================================
# 2. GENERATOR POSTER KONSER EDITORIAL (ZERO DARK-BOX ARTIFACTS!)
# ==============================================================================

def _draw_genre_artwork(draw: ImageDraw.ImageDraw, genre: str, w: int, h: int,
                        glow_rgb: Tuple[int, int, int], wave_rgb: Tuple[int, int, int]):
    """Menggambar motif visual panggung khas tiap genre musik secara prosedural."""
    g_low = genre.lower()
    if "jazz" in g_low or "acoustic" in g_low:
        # Motif piringan vinyl konsentris & cahaya lounge hangat di sisi kanan
        cx, cy = int(w * 0.80), int(h * 0.55)
        for rad in range(int(h * 0.25), int(h * 1.45), int(h * 0.14)):
            draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                         outline=wave_rgb + (38,), width=2)
        # Inti vinyl
        draw.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=glow_rgb + (55,))
    elif "electronic" in g_low or "pop" in g_low:
        # Motif grid perspektif synthwave + laser beams diagonal
        for gx in range(0, w, max(24, w // 12)):
            draw.line([(gx, h), (int(w * 0.5 + (gx - w * 0.5) * 0.45), 0)],
                      fill=wave_rgb + (26,), width=2)
        for gy in [int(h * 0.35), int(h * 0.60), int(h * 0.82)]:
            draw.line([(0, gy), (w, gy)], fill=wave_rgb + (24,), width=2)
        # Sinar laser silang
        draw.polygon([(int(w * 0.12), 0), (int(w * 0.26), 0), (int(w * 0.58), h), (int(w * 0.44), h)],
                     fill=(103, 232, 249, 22))
    else:
        # Rock & Indie: gelombang suara elektrik + sorot panggung dramatis
        pts = []
        steps = 44
        for i in range(steps + 1):
            x = int((i / float(steps)) * w)
            envelope = math.sin((i / float(steps)) * math.pi)
            y = int(h * 0.62 + math.sin(i * 0.95) * (h * 0.20) * envelope)
            pts.append((x, y))
        if len(pts) > 1:
            draw.line(pts, fill=wave_rgb + (72,), width=3)
        pts2 = []
        for i in range(steps + 1):
            x = int((i / float(steps)) * w)
            envelope = math.sin((i / float(steps)) * math.pi)
            y = int(h * 0.72 + math.cos(i * 0.65 + 1.0) * (h * 0.14) * envelope)
            pts2.append((x, y))
        if len(pts2) > 1:
            draw.line(pts2, fill=(255, 255, 255, 36), width=2)


def create_poster_banner(
    genre: str,
    width: int = 320,
    height: int = 104,
    radius: int = 13,
    status_text: Optional[str] = None,
    status_color: Optional[str] = None,
    status_bg: Optional[str] = None,
    day_num: Optional[str] = None,
    month_short: Optional[str] = None,
    hovered: bool = False,
) -> ctk.CTkImage:
    """
    Menghasilkan poster konser editorial lengkap (2x HighDPI) di mana
    pill Genre, pill Status, stempel tanggal (12 DES), dan ilustrasi panggung
    di-bake mulus langsung ke RGBA — 100% bebas kotak hitam Tkinter!
    """
    width = max(80, int(width))
    height = max(56, int(height))
    cache_key = (genre, width, height, radius, status_text, status_color, day_num, month_short, hovered)
    if cache_key in _POSTER_CACHE:
        return _POSTER_CACHE[cache_key]

    palette = theme.get_genre_palette(genre)
    prim_rgb = _hex_to_rgb(palette["primary"])
    sec_rgb = _hex_to_rgb(palette.get("secondary", palette["primary"]))
    bot_rgb = _hex_to_rgb(theme.BG_SURFACE_ELEVATED if hovered else palette["bottom"])
    glow_rgb = _hex_to_rgb(palette.get("glow", palette["primary"]))
    wave_rgb = _hex_to_rgb(palette.get("wave", palette["glow"]))

    scale = 2
    w2 = width * scale
    h2 = height * scale

    # 1. Gradasi Vertikal Cepat (<2ms via 1xH strip + BILINEAR stretch)
    boost = 1.12 if hovered else 1.0
    grad_strip = Image.new("RGBA", (1, 64))
    gp = grad_strip.load()
    for y in range(64):
        ry = y / 63.0
        top_mix = max(0.0, 1.0 - (ry ** 1.18))
        r = min(255, int((bot_rgb[0] + (prim_rgb[0] - bot_rgb[0]) * top_mix) * boost))
        g = min(255, int((bot_rgb[1] + (prim_rgb[1] - bot_rgb[1]) * top_mix) * boost))
        b = min(255, int((bot_rgb[2] + (prim_rgb[2] - bot_rgb[2]) * top_mix) * boost))
        gp[0, y] = (r, g, b, 255)
    img = grad_strip.resize((w2, h2), Image.Resampling.BILINEAR)

    # 2. Layer Cahaya Sorot Panggung & Motif Genre
    overlay = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Secondary tint wash dari kiri bawah
    od.polygon([(0, 0), (int(w2 * 0.55), 0), (int(w2 * 0.25), h2), (0, h2)],
               fill=sec_rgb + (70,))

    # Radial Spotlight Glow (step lebih lebar, tetap halus)
    spot_cx = int(w2 * 0.72)
    spot_cy = int(h2 * 0.18)
    max_r = int(h2 * 1.25)
    step_r = max(16, max_r // 10)
    for rad in range(max_r, 0, -step_r):
        alpha = int((65 if hovered else 46) * (1.0 - rad / float(max_r)))
        od.ellipse([spot_cx - rad, spot_cy - rad, spot_cx + rad, spot_cy + rad],
                   fill=glow_rgb + (alpha,))

    # Sorot lampu diagonal panggung
    od.polygon([(int(w2 * 0.08), 0), (int(w2 * 0.34), 0), (int(w2 * 0.18), h2), (0, h2)],
               fill=(255, 255, 255, 16))
    od.polygon([(int(w2 * 0.54), 0), (int(w2 * 0.76), 0), (int(w2 * 0.92), h2), (int(w2 * 0.68), h2)],
               fill=(255, 255, 255, 14))

    _draw_genre_artwork(od, genre, w2, h2, glow_rgb, wave_rgb)
    img = Image.alpha_composite(img, overlay)

    # 3. Baked-in Pill Badges & Stempel Tanggal (True Alpha — Nol Kotak Gelap!)
    ui_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    ud = ImageDraw.Draw(ui_layer)

    font_pill = load_pil_font("ui_bold", 10 * scale)
    font_day = load_pil_font("mono_bold", 16 * scale)
    font_mon = load_pil_font("ui_bold", 9 * scale)

    pad_x = 14 * scale
    pad_y = 12 * scale

    # Pill Genre (Kiri Atas) dengan frosted translucent dark pill
    g_bbox = ud.textbbox((0, 0), genre, font=font_pill)
    g_tw = g_bbox[2] - g_bbox[0]
    g_th = g_bbox[3] - g_bbox[1]
    pill_h = 22 * scale
    pill_w = g_tw + 18 * scale
    ud.rounded_rectangle(
        [pad_x, pad_y, pad_x + pill_w, pad_y + pill_h],
        radius=pill_h // 2,
        fill=(14, 12, 20, 185),
        outline=_hex_to_rgb(palette["badge_text"]) + (95,),
        width=2,
    )
    ud.text(
        (pad_x + (pill_w - g_tw) // 2, pad_y + (pill_h - g_th) // 2 - scale),
        genre,
        font=font_pill,
        fill=_hex_to_rgb(palette["badge_text"]) + (255,),
    )

    # Pill Status (Kanan Atas)
    if status_text:
        st_col = _hex_to_rgb(status_color or theme.STATUS_SUCCESS)
        s_bbox = ud.textbbox((0, 0), status_text, font=font_pill)
        s_tw = s_bbox[2] - s_bbox[0]
        s_th = s_bbox[3] - s_bbox[1]
        sp_w = s_tw + 24 * scale
        sx0 = w2 - pad_x - sp_w
        ud.rounded_rectangle(
            [sx0, pad_y, sx0 + sp_w, pad_y + pill_h],
            radius=pill_h // 2,
            fill=(14, 12, 20, 195),
            outline=st_col + (120,),
            width=2,
        )
        # Titik LED kecil di dalam pill status
        dot_r = 3 * scale
        dot_cx = sx0 + 9 * scale
        dot_cy = pad_y + pill_h // 2
        ud.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r],
                   fill=st_col + (255,))
        ud.text(
            (sx0 + 16 * scale, pad_y + (pill_h - s_th) // 2 - scale),
            status_text,
            font=font_pill,
            fill=st_col + (255,),
        )

    # Stempel Kalender Konser (Kanan Bawah poster, misal "12" / "DES")
    if day_num and month_short:
        box_w = 46 * scale
        box_h = 44 * scale
        bx0 = w2 - pad_x - box_w
        by0 = h2 - 10 * scale - box_h
        ud.rounded_rectangle(
            [bx0, by0, bx0 + box_w, by0 + box_h],
            radius=8 * scale,
            fill=(15, 13, 22, 210),
            outline=(255, 255, 255, 45),
            width=2,
        )
        # Garis aksen tipis di puncak kotak tanggal
        ud.rounded_rectangle(
            [bx0 + 6 * scale, by0 + 2 * scale, bx0 + box_w - 6 * scale, by0 + 5 * scale],
            radius=2 * scale,
            fill=glow_rgb + (235,),
        )
        db = ud.textbbox((0, 0), day_num, font=font_day)
        mb = ud.textbbox((0, 0), month_short, font=font_mon)
        ud.text(
            (bx0 + (box_w - (db[2] - db[0])) // 2, by0 + 7 * scale),
            day_num,
            font=font_day,
            fill=(247, 245, 242, 255),
        )
        ud.text(
            (bx0 + (box_w - (mb[2] - mb[0])) // 2, by0 + 27 * scale),
            month_short,
            font=font_mon,
            fill=glow_rgb + (255,),
        )

    img = Image.alpha_composite(img, ui_layer)

    # 4. Masking Sudut Atas Simetris Presisi (Top-Left & Top-Right radius 13 px)
    mask = Image.new("L", (w2, h2), 0)
    mask_draw = ImageDraw.Draw(mask)
    rad_2x = radius * scale
    mask_draw.rounded_rectangle([0, 0, w2 - 1, h2 + rad_2x], radius=rad_2x, fill=255)
    img.putalpha(mask)

    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))
    # Batasi ukuran cache agar memori tetap ramping
    if len(_POSTER_CACHE) > 64:
        _POSTER_CACHE.clear()
    _POSTER_CACHE[cache_key] = ctk_img
    return ctk_img


# ==============================================================================
# 3. GENERATOR BACKDROP HERO HEADLINER KONSER (FULL-WIDTH STAGE SPOTLIGHT)
# ==============================================================================

def create_hero_banner(genre: str, width: int = 960, height: int = 196, radius: int = 14) -> ctk.CTkImage:
    """
    Menghasilkan latar poster dramatis untuk Featured Headliner Spotlight Banner
    di puncak halaman Katalog Konser.
    """
    width = max(320, int(width))
    height = max(140, int(height))
    cache_key = (genre, width, height, radius)
    if cache_key in _HERO_CACHE:
        return _HERO_CACHE[cache_key]

    palette = theme.get_genre_palette(genre)
    prim_rgb = _hex_to_rgb(palette["primary"])
    sec_rgb = _hex_to_rgb(palette.get("secondary", palette["primary"]))
    base_rgb = _hex_to_rgb(theme.BG_SURFACE)
    glow_rgb = _hex_to_rgb(palette.get("glow", palette["primary"]))
    wave_rgb = _hex_to_rgb(palette.get("wave", palette["glow"]))

    scale = 2
    w2 = width * scale
    h2 = height * scale

    # Gradasi horizontal super-cepat via 128x1 strip + BILINEAR stretch (<3ms!)
    h_strip = Image.new("RGBA", (128, 1))
    hp = h_strip.load()
    for x in range(128):
        rx = x / 127.0
        mix = max(0.0, (rx - 0.10) / 0.90) ** 1.25
        r = int(base_rgb[0] + (sec_rgb[0] - base_rgb[0]) * mix * 0.95)
        g = int(base_rgb[1] + (sec_rgb[1] - base_rgb[1]) * mix * 0.95)
        b = int(base_rgb[2] + (sec_rgb[2] - base_rgb[2]) * mix * 0.95)
        hp[x, 0] = (r, g, b, 255)
    img = h_strip.resize((w2, h2), Image.Resampling.BILINEAR)

    overlay = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Sorotan panggung besar di sisi kanan
    cx, cy = int(w2 * 0.80), int(h2 * 0.32)
    max_r = int(h2 * 1.65)
    step_r = max(24, max_r // 12)
    for rad in range(max_r, 0, -step_r):
        alpha = int(68 * (1.0 - rad / float(max_r)))
        od.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=prim_rgb + (alpha,))

    # Sorot berkas lampu panggung miring
    od.polygon([(int(w2 * 0.52), 0), (int(w2 * 0.64), 0), (int(w2 * 0.42), h2), (int(w2 * 0.30), h2)],
               fill=glow_rgb + (22,))
    od.polygon([(int(w2 * 0.72), 0), (int(w2 * 0.86), 0), (int(w2 * 0.98), h2), (int(w2 * 0.80), h2)],
               fill=(255, 255, 255, 16))

    # Motif gelombang panggung besar di separuh kanan
    _draw_genre_artwork(od, genre, w2, h2, glow_rgb, wave_rgb)

    img = Image.alpha_composite(img, overlay)

    # Vignette gelap halus di sisi kiri agar tipografi selalu >= 10:1 kontras
    vig_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    vig_w = int(w2 * 0.56)
    v_strip = Image.new("RGBA", (64, 1))
    vp = v_strip.load()
    for x in range(64):
        fade = int(145 * (1.0 - (x / 63.0)))
        vp[x, 0] = (11, 10, 14, fade)
    vig_layer.paste(v_strip.resize((vig_w, h2), Image.Resampling.BILINEAR), (0, 0))
    # Strip aksen tipis di tepi kiri hero
    ImageDraw.Draw(vig_layer).rectangle([0, 0, 8, h2], fill=glow_rgb + (245,))

    img = Image.alpha_composite(img, vig_layer)

    # Mask rounded penuh di keempat sudut
    mask = Image.new("L", (w2, h2), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w2 - 1, h2 - 1], radius=radius * scale, fill=255)
    img.putalpha(mask)

    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))
    if len(_HERO_CACHE) > 24:
        _HERO_CACHE.clear()
    _HERO_CACHE[cache_key] = ctk_img
    return ctk_img


# ==============================================================================
# 4. IKON APLIKASI TITLE BAR (VELVET CRIMSON 64x64 RGBA)
# ==============================================================================

def create_app_icon_image(size: int = 64) -> Image.Image:
    """
    Membuat ikon aplikasi KARTU secara prosedural (RGBA size x size):
    persegi sudut lengkung bergradasi Velvet Crimson (#FF4D6D ke #8A1236)
    dengan simbol huruf 'K' putih tajam di tengah.
    """
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    rad = int(size * 0.24)

    for y in range(size):
        factor = y / float(size)
        r = int(0xFF + (0x8A - 0xFF) * factor)
        g = int(0x4D + (0x12 - 0x4D) * factor)
        b = int(0x6D + (0x36 - 0x6D) * factor)
        draw.line([(0, y), (size - 1, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=rad, fill=255)
    im.putalpha(mask)

    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    ov_draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=rad,
                              outline=(255, 179, 193, 150), width=1)

    # Huruf K geometris tajam
    ov_draw.rounded_rectangle([17, 15, 24, 49], radius=2, fill=(255, 255, 255, 255))
    ov_draw.polygon([(24, 33), (39, 15), (47, 15), (29, 37)], fill=(255, 255, 255, 255))
    ov_draw.polygon([(26, 33), (42, 49), (49, 49), (32, 33)], fill=(255, 255, 255, 255))
    # Titik emas kecil simbol VIP / pass
    ov_draw.ellipse([44, 15, 51, 22], fill=(245, 183, 49, 255))

    return Image.alpha_composite(im, overlay)


_LOGO_CACHE: Dict[int, ctk.CTkImage] = {}


def get_brand_logo(size: int = 30) -> ctk.CTkImage:
    """Logo KARTU (sama dengan ikon title bar) sebagai CTkImage HiDPI untuk sidebar."""
    if size not in _LOGO_CACHE:
        im = create_app_icon_image(64).resize((size * 2, size * 2), Image.Resampling.LANCZOS)
        _LOGO_CACHE[size] = ctk.CTkImage(light_image=im, dark_image=im, size=(size, size))
    return _LOGO_CACHE[size]


def get_app_icon_photo_image(size: int = 64):
    """Menghasilkan PhotoImage ikon KARTU untuk diterapkan via iconphoto()."""
    from PIL import ImageTk
    im = create_app_icon_image(size)
    return ImageTk.PhotoImage(im)


# ==============================================================================
# 5. RENDERER E-TICKET BOARDING PASS PNG (TRUETYPE TAJAM 600x920)
# ==============================================================================

def render_ticket_boarding_pass(ticket_data: Dict[str, Any], qr_image: Optional[Image.Image] = None) -> Image.Image:
    """
    Merender kartu E-Ticket konser ke gambar PNG resolusi tinggi (600 x 920 px)
    bergaya Concert Boarding Pass dengan font TrueType (Fira Sans & Hack Mono).
    """
    w, h = 600, 920
    im = Image.new("RGBA", (w, h), _hex_to_rgb(theme.BG_CANVAS) + (255,))
    draw = ImageDraw.Draw(im)

    tier = str(ticket_data.get("tier") or ticket_data.get("jenis", "Reguler")).upper()
    is_vip = (tier == "VIP")
    accent_hex = theme.STATUS_VIP if is_vip else theme.ACCENT_BRIGHT
    accent_rgb = _hex_to_rgb(accent_hex)
    accent_bg_rgb = _hex_to_rgb(theme.STATUS_VIP_BG if is_vip else theme.ACCENT_TINT)

    f_brand = load_pil_font("ui_bold", 15)
    f_title = load_pil_font("display_bold", 26)
    f_sub = load_pil_font("ui_regular", 15)
    f_badge = load_pil_font("ui_bold", 13)
    f_code = load_pil_font("mono_bold", 30)
    f_lbl = load_pil_font("ui_bold", 11)
    f_val = load_pil_font("ui_bold", 16)
    f_email = load_pil_font("mono_regular", 13)
    f_price = load_pil_font("mono_bold", 17)
    f_foot = load_pil_font("mono_regular", 12)

    card_margin = 28
    card_x0 = card_margin
    card_y0 = card_margin
    card_x1 = w - card_margin
    card_y1 = h - card_margin

    # Kartu utama
    draw.rounded_rectangle(
        [card_x0, card_y0, card_x1, card_y1],
        radius=22,
        fill=_hex_to_rgb(theme.BG_SURFACE),
        outline=_hex_to_rgb(theme.BORDER_DEFAULT),
        width=2,
    )

    # Strip aksen foil atas yang mengikuti sudut lengkung kartu
    foil = Image.new("RGBA", (card_x1 - card_x0, 14), accent_rgb + (255,))
    f_mask = Image.new("L", (card_x1 - card_x0, 14), 0)
    ImageDraw.Draw(f_mask).rounded_rectangle(
        [0, 0, card_x1 - card_x0 - 1, 36], radius=20, fill=255
    )
    foil.putalpha(f_mask)
    im.paste(foil, (card_x0, card_y0), foil)

    # Header brand & verified badge
    draw.text((card_x0 + 28, card_y0 + 30), "KARTU  •  OFFICIAL BOARDING PASS",
              font=f_brand, fill=_hex_to_rgb(theme.TEXT_MUTED))

    # Nama event
    event_name = str(ticket_data.get("nama_event") or ticket_data.get("event", "Konser Musik"))
    draw.text((card_x0 + 28, card_y0 + 62), event_name, font=f_title, fill=_hex_to_rgb(theme.TEXT_PRIMARY))

    # Tanggal & Venue
    tanggal = str(ticket_data.get("tanggal", "12 Des 2026"))
    venue = str(ticket_data.get("venue", "Main Hall"))
    zona = str(ticket_data.get("zona", "Zona Utama"))
    draw.text((card_x0 + 28, card_y0 + 104), f"{tanggal}   •   {venue} ({zona})",
              font=f_sub, fill=_hex_to_rgb(theme.TEXT_SECONDARY))

    # Badge Tier
    badge_txt = f"TIER {tier}"
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    bw = (bb[2] - bb[0]) + 34
    bx, by = card_x0 + 28, card_y0 + 140
    draw.rounded_rectangle(
        [bx, by, bx + bw, by + 32],
        radius=16,
        fill=accent_bg_rgb,
        outline=accent_rgb,
        width=1,
    )
    draw.text((bx + 17, by + 7), badge_txt, font=f_badge, fill=accent_rgb)

    # Perforation Divider dengan cekungan setengah lingkaran
    perf_y = card_y0 + 204
    notch_r = 16
    draw.ellipse([card_x0 - notch_r, perf_y - notch_r, card_x0 + notch_r, perf_y + notch_r],
                 fill=_hex_to_rgb(theme.BG_CANVAS), outline=_hex_to_rgb(theme.BORDER_DEFAULT), width=2)
    draw.ellipse([card_x1 - notch_r, perf_y - notch_r, card_x1 + notch_r, perf_y + notch_r],
                 fill=_hex_to_rgb(theme.BG_CANVAS), outline=_hex_to_rgb(theme.BORDER_DEFAULT), width=2)

    cur_x = card_x0 + notch_r + 10
    end_x = card_x1 - notch_r - 10
    while cur_x < end_x:
        draw.line([(cur_x, perf_y), (min(cur_x + 10, end_x), perf_y)],
                  fill=_hex_to_rgb(theme.BORDER_DEFAULT), width=2)
        cur_x += 18

    # Kotak QR Code Putih Tajam
    qr_box = 236
    qr_x = (w - qr_box) // 2
    qr_y = perf_y + 34
    draw.rounded_rectangle([qr_x, qr_y, qr_x + qr_box, qr_y + qr_box],
                           radius=16, fill=(255, 255, 255, 255))

    if qr_image:
        qr_resized = qr_image.resize((qr_box - 28, qr_box - 28), Image.Resampling.NEAREST)
        im.paste(qr_resized, (qr_x + 14, qr_y + 14))

    # Kode Tiket Terpusat
    kode = str(ticket_data.get("kode", "TKT-0001"))
    kb = draw.textbbox((0, 0), kode, font=f_code)
    kw = kb[2] - kb[0]
    kode_y = qr_y + qr_box + 22
    draw.text(((w - kw) // 2, kode_y), kode, font=f_code, fill=_hex_to_rgb(theme.TEXT_PRIMARY))

    # Detail Pemegang Tiket (Grid 62% Kiri : 38% Kanan — Nol Pemotongan!)
    grid_y = kode_y + 56
    draw.rounded_rectangle(
        [card_x0 + 28, grid_y, card_x1 - 28, grid_y + 178],
        radius=14,
        fill=_hex_to_rgb(theme.BG_INPUT),
        outline=_hex_to_rgb(theme.BORDER_DEFAULT),
        width=1,
    )

    nama_user = str(ticket_data.get("nama_pembeli") or ticket_data.get("nama", "Penonton"))
    email_user = str(ticket_data.get("email_pembeli") or ticket_data.get("email", "-"))
    harga_user = float(ticket_data.get("harga", ticket_data.get("harga_satuan", 0.0)))

    col1_x = card_x0 + 48
    col2_x = card_x0 + 356

    draw.text((col1_x, grid_y + 18), "Pemegang Tiket", font=f_lbl, fill=_hex_to_rgb(theme.TEXT_MUTED))
    draw.text((col1_x, grid_y + 38), nama_user, font=f_val, fill=_hex_to_rgb(theme.TEXT_PRIMARY))

    draw.text((col1_x, grid_y + 98), "Email Pengiriman", font=f_lbl, fill=_hex_to_rgb(theme.TEXT_MUTED))
    if len(email_user) > 30 and "@" in email_user:
        parts = email_user.split("@", 1)
        draw.text((col1_x, grid_y + 118), parts[0] + "@", font=f_email, fill=_hex_to_rgb(theme.TEXT_SECONDARY))
        draw.text((col1_x, grid_y + 138), parts[1], font=f_email, fill=_hex_to_rgb(theme.TEXT_SECONDARY))
    else:
        draw.text((col1_x, grid_y + 120), email_user, font=f_email, fill=_hex_to_rgb(theme.TEXT_SECONDARY))

    draw.text((col2_x, grid_y + 18), "Zona & Tier", font=f_lbl, fill=_hex_to_rgb(theme.TEXT_MUTED))
    draw.text((col2_x, grid_y + 38), f"{zona}", font=f_val, fill=accent_rgb)

    draw.text((col2_x, grid_y + 98), "Harga Satuan", font=f_lbl, fill=_hex_to_rgb(theme.TEXT_MUTED))
    draw.text((col2_x, grid_y + 118), f"Rp{harga_user:,.0f}", font=f_price, fill=_hex_to_rgb(theme.TEXT_PRIMARY))

    # Footer terpusat
    foot_txt = "DIGITAL PASS  •  PINDAI QR DI PINTU MASUK VENUE"
    fb = draw.textbbox((0, 0), foot_txt, font=f_foot)
    draw.text(((w - (fb[2] - fb[0])) // 2, card_y1 - 38), foot_txt,
              font=f_foot, fill=_hex_to_rgb(theme.TEXT_MUTED))

    return im
