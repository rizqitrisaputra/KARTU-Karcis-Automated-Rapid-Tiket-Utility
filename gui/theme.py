"""
Konfigurasi Tema & Desain Sistem KARTU (v3.0 Velvet Arena — Dynamic Concert Box Office)
Palet Obsidian Panggung + Velvet Crimson (#D92652 / #FF4D6D) + VIP Stage Gold (#F5B731)
+ Tipografi Editorial (Fira Sans, Noto Serif Display, Hack Mono) + Kontrol Reduced Motion.
"""

import tkinter as tk
from tkinter import font as tkfont
from typing import Dict, Tuple, List, Callable
import customtkinter as ctk

# ==============================================================================
# 1. DESIGN TOKENS v3.0: PALET "VELVET ARENA — NOCTURNE CONCERT BOX OFFICE"
# ==============================================================================

# A. Lapisan Permukaan (Warm Carbon Obsidian 4-Tier Elevation)
BG_CANVAS = "#0B0A0E"           # Kanvas terdalam panggung gelap (warm carbon obsidian)
BG_SIDEBAR = "#110F16"          # Panel navigasi backstage kiri & header tabel
BG_SURFACE = "#181621"          # Permukaan kartu event, panel form, KPI, & modal
BG_SURFACE_ELEVATED = "#201D2B" # Kartu terpilih, tombol sekunder, panel highlight
BG_SURFACE_HOVER = "#2A2638"    # Kondisi hover interaktif & lift taktil
BG_INPUT = "#100E15"            # Kotak input recessed, dropdown, & preview stub
BG_ROW_ALT = "#14121C"          # Zebra striping halus pada tabel manifest
BG_QR_FRAME = "#FFFFFF"         # Pembungkus wajib QR Code kontras pemindaian 100%

# B. Garis Pembatas & Scrollbar Halus
BORDER_SUBTLE = "#232030"       # Pembatas sidebar, header bawah, & divider
BORDER_DEFAULT = "#2F2A40"      # Garis tepi kartu, kotak input, & panel utama (1 px)
BORDER_DIVIDER = "#232030"      # Garis pemisah horizontal & track progress bar
BORDER_FOCUS = "#FF4D6D"        # Garis tepi aktif / fokus (Stage Spotlight Coral)
BORDER_VIP_ACTIVE = "#F5B731"   # Garis tepi khusus kartu VIP PASS terpilih (Brass Gold)
BORDER_ERROR = "#FF3B5C"        # Garis tepi input gagal validasi

SCROLLBAR_TRACK = "#110F16"     # Jalur scrollbar menyatu dengan latar gelap
SCROLLBAR_THUMB = "#2E2A40"     # Pegangan scrollbar gelap modern
SCROLLBAR_HOVER = "#494263"     # Pegangan scrollbar saat disorot kursor

# C. Aksen Utama (WCAG AA >= 4.5:1 Verified), Aksen Sorotan, & Status Semantik
ACCENT_PRIMARY = "#D92652"      # CTA utama Velvet Crimson (kontras 4.83:1 dengan putih)
ACCENT_HOVER = "#C01D45"        # Hover tombol CTA utama
ACCENT_PRESSED = "#A31639"      # Kondisi ditekan tombol CTA
ACCENT_BRIGHT = "#FF4D6D"       # Sorotan lampu panggung, strip aktif, indikator fokus
ACCENT_TINT = "#2B141D"         # Latar tint hangat menu aktif & lencana
ACCENT_TINT_BORDER = "#5E2338"  # Border halus pada elemen tint aktif
ACCENT_TEXT_SOFT = "#FFB3C1"    # Teks lembut kontras tinggi (10.22:1 di atas ACCENT_TINT)
ACCENT_DISABLED = "#35212A"     # Tombol nonaktif saat proses / stok nol
ACCENT_SECONDARY = "#38BDF8"    # Electric Synth Cyan untuk analitik sekunder

STATUS_VIP = "#F5B731"          # Stage Brass Gold (8.85:1 di atas STATUS_VIP_BG)
STATUS_VIP_BG = "#2A210D"       # Latar tint VIP hangat
STATUS_VIP_BORDER = "#664C14"   # Border halus badge/panel VIP

STATUS_SUCCESS = "#2DD4A8"      # Stage Mint-Emerald LED (8.17:1 di atas STATUS_SUCCESS_BG)
STATUS_SUCCESS_BG = "#0D2922"   # Latar tint status aman / live

STATUS_DANGER = "#FF6B84"       # Status SOLD OUT / error (6.25:1 di atas STATUS_DANGER_BG)
STATUS_DANGER_BG = "#2F131B"    # Latar tint bahaya

# D. Tipografi Warna Teks (WCAG Verified di atas BG_SURFACE #181621)
TEXT_PRIMARY = "#F7F5F2"        # Warm ticket-stock white (16.42:1)
TEXT_SECONDARY = "#ABA5B8"      # Warm ash secondary (7.49:1)
TEXT_MUTED = "#8D86A0"          # Muted metadata yang tetap lolos AA (5.15:1)
TEXT_ON_ACCENT = "#FFFFFF"      # Teks putih tajam di atas ACCENT_PRIMARY

# E. Palet Aksen Per Genre Konser (Duotone Stage Poster Identity)
GENRE_PALETTES: Dict[str, Dict[str, str]] = {
    "Rock & Indie": {
        "primary": "#D92652",
        "secondary": "#6B1230",
        "bottom": "#181621",
        "badge_text": "#FFB3C1",
        "badge_bg": "#2B141D",
        "glow": "#FF4D6D",
        "wave": "#FF758F",
    },
    "Jazz & Acoustic": {
        "primary": "#C2690A",
        "secondary": "#5E2F06",
        "bottom": "#181621",
        "badge_text": "#FDE08D",
        "badge_bg": "#2A210D",
        "glow": "#F5B731",
        "wave": "#FBBF24",
    },
    "Electronic & Pop": {
        "primary": "#08839B",
        "secondary": "#49248A",
        "bottom": "#181621",
        "badge_text": "#7DD3FC",
        "badge_bg": "#0C2230",
        "glow": "#38BDF8",
        "wave": "#67E8F9",
    },
    "default": {
        "primary": "#D92652",
        "secondary": "#541634",
        "bottom": "#181621",
        "badge_text": "#FFB3C1",
        "badge_bg": "#2B141D",
        "glow": "#FF4D6D",
        "wave": "#FF758F",
    },
}


def get_genre_palette(genre_name: str) -> Dict[str, str]:
    """Mengembalikan palet warna poster duotone untuk genre tertentu."""
    for key, pal in GENRE_PALETTES.items():
        if key != "default" and key.lower() in genre_name.lower():
            return pal
    return GENRE_PALETTES["default"]


# ==============================================================================
# 2. KONTROL ANIMASI & REDUCED MOTION (AKSESIBILITAS)
# ==============================================================================

_MOTION_ENABLED: bool = True
_MOTION_LISTENERS: List[Callable[[bool], None]] = []


def is_motion_enabled() -> bool:
    """Mengembalikan status apakah animasi ambien dan transisi aktif."""
    return _MOTION_ENABLED


def set_motion_enabled(enabled: bool):
    """Mengubah mode animasi (ON / Reduced Motion) dan memberitahu komponen aktif."""
    global _MOTION_ENABLED
    _MOTION_ENABLED = bool(enabled)
    for cb in list(_MOTION_LISTENERS):
        try:
            cb(_MOTION_ENABLED)
        except Exception:
            pass


def add_motion_listener(callback: Callable[[bool], None]):
    if callback not in _MOTION_LISTENERS:
        _MOTION_LISTENERS.append(callback)


def remove_motion_listener(callback: Callable[[bool], None]):
    if callback in _MOTION_LISTENERS:
        _MOTION_LISTENERS.remove(callback)


# ==============================================================================
# 3. SISTEM TIPOGRAFI EDITORIAL (FIRA SANS + NOTO SERIF DISPLAY + HACK MONO)
# ==============================================================================

PREFERRED_UI_FONTS = (
    "Fira Sans",
    "Plus Jakarta Sans",
    "Inter",
    "Adwaita Sans",
    "Cantarell",
    "Noto Sans",
    "IBM Plex Sans",
    "Liberation Sans",
    "DejaVu Sans",
    "Segoe UI",
    "sans-serif",
)

PREFERRED_DISPLAY_FONTS = (
    "Noto Serif Display",
    "Fira Sans",
    "DejaVu Serif",
    "Georgia",
    "serif",
)

PREFERRED_MONO_FONTS = (
    "Hack",
    "JetBrains Mono",
    "Fira Code",
    "Adwaita Mono",
    "Cascadia Mono",
    "Noto Sans Mono",
    "DejaVu Sans Mono",
    "Consolas",
    "monospace",
)

_RESOLVED_UI_FONT = None
_RESOLVED_DISPLAY_FONT = None
_RESOLVED_MONO_FONT = None


def resolve_fonts() -> Tuple[str, str]:
    """Mendeteksi font UI dan Monospace terbaik yang terpasang di sistem."""
    global _RESOLVED_UI_FONT, _RESOLVED_DISPLAY_FONT, _RESOLVED_MONO_FONT
    if _RESOLVED_UI_FONT and _RESOLVED_MONO_FONT and _RESOLVED_DISPLAY_FONT:
        return _RESOLVED_UI_FONT, _RESOLVED_MONO_FONT

    try:
        root_temp = tk._default_root
        if not root_temp:
            root_temp = tk.Tk()
            root_temp.withdraw()
            available = set(tkfont.families(root_temp))
            root_temp.destroy()
        else:
            available = set(tkfont.families(root_temp))
    except Exception:
        available = set()

    ui_font = "DejaVu Sans"
    for candidate in PREFERRED_UI_FONTS:
        if candidate in available:
            ui_font = candidate
            break

    display_font = ui_font
    for candidate in PREFERRED_DISPLAY_FONTS:
        if candidate in available:
            display_font = candidate
            break

    mono_font = "DejaVu Sans Mono"
    for candidate in PREFERRED_MONO_FONTS:
        if candidate in available:
            mono_font = candidate
            break

    _RESOLVED_UI_FONT = ui_font
    _RESOLVED_DISPLAY_FONT = display_font
    _RESOLVED_MONO_FONT = mono_font
    return _RESOLVED_UI_FONT, _RESOLVED_MONO_FONT


def resolve_display_font() -> str:
    """Mengembalikan nama font display editorial untuk judul hero konser."""
    resolve_fonts()
    return _RESOLVED_DISPLAY_FONT or "Fira Sans"


def get_font_spec(role: str) -> Tuple[str, int, str]:
    """Mengembalikan tuple (family, size, weight) sesuai skala tipografi v3.0."""
    ui_f, mono_f = resolve_fonts()
    disp_f = resolve_display_font()

    typography_roles = {
        "brand_logo": (ui_f, 22, "bold"),
        "hero_title": (disp_f, 25, "bold"),
        "h1_page": (ui_f, 22, "bold"),
        "h2_section": (ui_f, 16, "bold"),
        "h3_card": (ui_f, 15, "bold"),
        "body_default": (ui_f, 13, "normal"),
        "body_strong": (ui_f, 13, "bold"),
        "label_ui": (ui_f, 12, "bold"),
        "label_sm": (ui_f, 11, "bold"),
        "caption_error": (ui_f, 11, "normal"),
        "kpi_value": (mono_f, 23, "bold"),
        "price_total": (mono_f, 21, "bold"),
        "countdown": (mono_f, 14, "bold"),
        "data_mono": (mono_f, 13, "bold"),
        "data_mono_regular": (mono_f, 12, "normal"),
        "data_mono_sm": (mono_f, 11, "normal"),
    }
    return typography_roles.get(role, (ui_f, 13, "normal"))


def get_font(role: str):
    """
    Mengembalikan CTkFont jika root window sudah ada,
    atau tuple font (family, size, weight) jika belum diinisialisasi.
    """
    fam, sz, wt = get_font_spec(role)
    try:
        if tk._default_root is not None:
            return ctk.CTkFont(family=fam, size=sz, weight=wt)
    except Exception:
        pass
    return (fam, sz, wt)


# ==============================================================================
# 4. SPESIFIKASI DIMENSI, RADIUS, & SPACING (8px BASE UNIT)
# ==============================================================================

WINDOW_DEFAULT_WIDTH = 1280
WINDOW_DEFAULT_HEIGHT = 760
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 680

SIDEBAR_WIDTH = 240
HEADER_HEIGHT = 68

SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 12
SPACE_LG = 16
SPACE_XL = 20
SPACE_2XL = 24

RADIUS_SM = 6
RADIUS_MD = 8
RADIUS_LG = 10
RADIUS_CARD = 14
RADIUS_MODAL = 16
RADIUS_PILL = 20
