"""
Engine Animasi & Mikro-Interaksi KARTU (gui/components/motion.py)
Menyediakan utilitas easing, interpolasi warna halus, animasi angka KPI,
equalizer panggung hidup, dan indikator LED berdenyut dengan dukungan Reduced Motion.
"""

import math
import tkinter as tk
from typing import Callable, Optional

from gui import theme


def _hex_to_rgb(hex_str: str):
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def hex_lerp(color_a: str, color_b: str, t: float) -> str:
    """Interpolasi linear halus antara dua warna hex."""
    t = max(0.0, min(1.0, t))
    ra, ga, ba = _hex_to_rgb(color_a)
    rb, gb, bb = _hex_to_rgb(color_b)
    return _rgb_to_hex(
        int(ra + (rb - ra) * t),
        int(ga + (gb - ga) * t),
        int(ba + (bb - ba) * t),
    )


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - ((1.0 - t) ** 3)


def ease_in_out_sine(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def draw_rounded_rect(canvas: tk.Canvas, x0: float, y0: float, x1: float, y1: float,
                      r: float, fill: str = "", outline: str = "", width: float = 1,
                      tags=None):
    """Menggambar persegi sudut melengkung presisi tinggi (busur sudut sebenarnya, tidak bergelombang)."""
    r = max(0.0, min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    if r <= 1.0:
        return canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=width, tags=tags)

    pts = []
    segs = 6
    # 4 sudut: kanan-atas, kanan-bawah, kiri-bawah, kiri-atas
    corners = [
        (x1 - r, y0 + r, -math.pi / 2, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2),
        (x0 + r, y1 - r, math.pi / 2, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(segs + 1):
            ang = a0 + (a1 - a0) * (i / float(segs))
            pts.append(cx + math.cos(ang) * r)
            pts.append(cy + math.sin(ang) * r)

    return canvas.create_polygon(pts, fill=fill, outline=outline, width=width, tags=tags)


def animate_color(widget, prop: str, start_hex: str, end_hex: str,
                  duration_ms: int = 160, steps: int = 8):
    """Menganimasikan properti warna CustomTkinter secara halus tanpa membebani UI thread."""
    if not widget or not widget.winfo_exists():
        return

    attr_key = f"_anim_color_{prop}"
    prev_id = getattr(widget, attr_key, None)
    if prev_id:
        try:
            widget.after_cancel(prev_id)
        except Exception:
            pass
        setattr(widget, attr_key, None)

    if not theme.is_motion_enabled() or start_hex.lower() == end_hex.lower() or steps <= 1:
        try:
            widget.configure(**{prop: end_hex})
        except Exception:
            pass
        return

    interval = max(14, duration_ms // steps)

    def _step(idx: int):
        if not widget.winfo_exists():
            return
        t = ease_out_cubic(idx / float(steps))
        col = hex_lerp(start_hex, end_hex, t)
        try:
            widget.configure(**{prop: col})
        except Exception:
            return
        if idx < steps:
            setattr(widget, attr_key, widget.after(interval, _step, idx + 1))
        else:
            setattr(widget, attr_key, None)

    _step(1)


def pulse_error_border(widget, error_hex: str = theme.BORDER_ERROR,
                       flash_hex: str = "#FFA3B5", duration_ms: int = 360):
    """Memberikan umpan balik visual denyut halus pada border input error tanpa layout shift."""
    if not widget or not widget.winfo_exists():
        return
    if not theme.is_motion_enabled():
        try:
            widget.configure(border_color=error_hex)
        except Exception:
            pass
        return

    key = "_anim_err_pulse"
    prev_id = getattr(widget, key, None)
    if prev_id:
        try:
            widget.after_cancel(prev_id)
        except Exception:
            pass

    steps = 12
    interval = max(16, duration_ms // steps)

    def _tick(i: int):
        if not widget.winfo_exists():
            return
        # Dua gelombang kilau lembut lalu berhenti tepat di error_hex
        wave = abs(math.sin((i / float(steps)) * math.pi * 2.0)) * (1.0 - (i / float(steps)) * 0.4)
        col = hex_lerp(error_hex, flash_hex, wave) if i < steps else error_hex
        try:
            widget.configure(border_color=col)
        except Exception:
            return
        if i < steps:
            setattr(widget, key, widget.after(interval, _tick, i + 1))
        else:
            setattr(widget, key, None)

    _tick(0)


def animate_number(widget, start_val: float, end_val: float,
                   formatter: Callable[[float], str], duration_ms: int = 340, steps: int = 16):
    """Menganimasikan perubahan angka KPI atau total harga dengan kurva ease-out."""
    if not widget or not widget.winfo_exists():
        return

    prev_id = getattr(widget, "_anim_num_id", None)
    if prev_id:
        try:
            widget.after_cancel(prev_id)
        except Exception:
            pass
        widget._anim_num_id = None

    if not theme.is_motion_enabled() or abs(end_val - start_val) < 1e-6:
        try:
            widget.configure(text=formatter(end_val))
        except Exception:
            pass
        return

    interval = max(16, duration_ms // steps)

    def _tick(i: int):
        if not widget.winfo_exists():
            return
        t = ease_out_cubic(i / float(steps))
        cur = start_val + (end_val - start_val) * t
        try:
            widget.configure(text=formatter(cur if i < steps else end_val))
        except Exception:
            return
        if i < steps:
            widget._anim_num_id = widget.after(interval, _tick, i + 1)
        else:
            widget._anim_num_id = None

    _tick(1)


class LiveEqualizer(tk.Canvas):
    """
    Visualizer spektrum audio mini 5-bar bergaya konser live.
    Berjalan ringan (~20 FPS) dan otomatis jeda saat mode Reduced Motion aktif.
    """

    def __init__(self, master, bg_color: str = theme.BG_SIDEBAR,
                 bar_color: str = theme.ACCENT_BRIGHT,
                 secondary_color: str = theme.STATUS_VIP,
                 width: int = 28, height: int = 20, bars: int = 5, **kwargs):
        super().__init__(
            master,
            width=width,
            height=height,
            bg=bg_color,
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self._cw = width
        self._ch = height
        self._bars = bars
        self._bar_color = bar_color
        self._secondary_color = secondary_color
        self._phase = 0.0
        self._after_id: Optional[str] = None
        self._freqs = [1.0, 1.45, 0.85, 1.65, 1.15][:bars]
        self._offsets = [0.0, 1.3, 2.5, 0.7, 3.8][:bars]

        self._draw_bars()
        theme.add_motion_listener(self._on_motion_changed)
        self.bind("<Destroy>", self._on_destroy)
        if theme.is_motion_enabled():
            self._schedule_next()

    def _draw_bars(self):
        self.delete("all")
        gap = 2
        total_gaps = gap * (self._bars - 1)
        bar_w = max(2, (self._cw - total_gaps) // self._bars)
        x = (self._cw - (bar_w * self._bars + total_gaps)) // 2

        for i in range(self._bars):
            if theme.is_motion_enabled():
                amp = 0.28 + 0.68 * (0.5 + 0.5 * math.sin(self._phase * self._freqs[i] + self._offsets[i]))
            else:
                # Bentuk gelombang harmonik statis yang tetap estetis saat reduced motion
                amp = [0.45, 0.82, 0.58, 0.92, 0.48][i % 5]

            bar_h = max(3, int(self._ch * amp))
            y0 = self._ch - bar_h
            col = self._secondary_color if (i == self._bars // 2) else self._bar_color
            self.create_rectangle(x, y0, x + bar_w, self._ch, fill=col, outline="")
            x += bar_w + gap

    def _schedule_next(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self.winfo_exists() and theme.is_motion_enabled():
            self._after_id = self.after(55, self._tick)

    def _tick(self):
        self._after_id = None
        if not self.winfo_exists():
            return
        self._phase += 0.24
        self._draw_bars()
        if theme.is_motion_enabled():
            self._schedule_next()

    def _on_motion_changed(self, enabled: bool):
        if not self.winfo_exists():
            return
        self._draw_bars()
        if enabled:
            self._schedule_next()
        elif self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _on_destroy(self, event=None):
        theme.remove_motion_listener(self._on_motion_changed)
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None


class LivePulseDot(tk.Canvas):
    """Indikator LED status live berdenyut halus (Box Office Online)."""

    def __init__(self, master, bg_color: str = theme.BG_SURFACE,
                 dot_color: str = theme.STATUS_SUCCESS, size: int = 14, **kwargs):
        super().__init__(
            master,
            width=size,
            height=size,
            bg=bg_color,
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self._size = size
        self._bg = bg_color
        self._dot_color = dot_color
        self._t = 0.0
        self._after_id: Optional[str] = None

        self._draw()
        theme.add_motion_listener(self._on_motion_changed)
        self.bind("<Destroy>", self._on_destroy)
        if theme.is_motion_enabled():
            self._schedule()

    def _draw(self):
        self.delete("all")
        c = self._size / 2.0
        if theme.is_motion_enabled():
            pulse = 0.5 + 0.5 * math.sin(self._t)
            ring_r = 3.0 + pulse * 3.5
            ring_col = hex_lerp(self._bg, self._dot_color, 0.45 * (1.0 - pulse * 0.65))
            self.create_oval(c - ring_r, c - ring_r, c + ring_r, c + ring_r, fill=ring_col, outline="")
        else:
            ring_col = hex_lerp(self._bg, self._dot_color, 0.30)
            self.create_oval(c - 5.5, c - 5.5, c + 5.5, c + 5.5, fill=ring_col, outline="")

        core_r = 3.2
        self.create_oval(c - core_r, c - core_r, c + core_r, c + core_r, fill=self._dot_color, outline="")

    def _schedule(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        if self.winfo_exists() and theme.is_motion_enabled():
            self._after_id = self.after(70, self._tick)

    def _tick(self):
        self._after_id = None
        if not self.winfo_exists():
            return
        self._t += 0.22
        self._draw()
        if theme.is_motion_enabled():
            self._schedule()

    def _on_motion_changed(self, enabled: bool):
        if not self.winfo_exists():
            return
        self._draw()
        if enabled:
            self._schedule()
        elif self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _on_destroy(self, event=None):
        theme.remove_motion_listener(self._on_motion_changed)
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
