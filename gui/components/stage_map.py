"""
Komponen Peta Panggung & Zona Interaktif (gui/components/stage_map.py)
Menampilkan diagram panggung konser top-down interaktif berbasis Canvas:
- Panggung Utama dengan sorot lampu bergerak lembut (respects Reduced Motion).
- Zona VIP (Front Row, Emas) & Zona Reguler (Main Arena, Coral) yang dapat
  diklik langsung untuk mengganti pilihan tier tiket secara sinkron.
"""

import math
import tkinter as tk
from typing import Callable, Optional

from gui import theme
from gui.components.motion import hex_lerp, draw_rounded_rect


class StageMapCanvas(tk.Canvas):
    """Diagram panggung venue konser interaktif dengan pilihan zona VIP & Reguler."""

    MAP_HEIGHT = 158

    def __init__(self, master, on_select_tier: Callable[[str], None], **kwargs):
        super().__init__(
            master,
            height=self.MAP_HEIGHT,
            bg=theme.BG_INPUT,
            highlightthickness=1,
            highlightbackground=theme.BORDER_SUBTLE,
            bd=0,
            cursor="hand2",
            **kwargs
        )
        self.on_select_tier = on_select_tier
        self._selected_tier = "Reguler"
        self._hovered_tier: Optional[str] = None
        self._q_vip = 20
        self._q_reg = 100
        self._venue_name = "Main Hall Informatika"
        self._phase = 0.0
        self._after_id: Optional[str] = None
        self._cw = 340

        self._vip_bbox = (0, 0, 0, 0)
        self._reg_bbox = (0, 0, 0, 0)

        self.bind("<Configure>", self._on_resize)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<Destroy>", self._on_destroy)
        theme.add_motion_listener(self._on_motion_changed)

        self._draw()
        if theme.is_motion_enabled():
            self._schedule()

    def update_state(self, selected_tier: str, q_reg: int, q_vip: int, venue_name: str = ""):
        self._selected_tier = selected_tier
        self._q_reg = q_reg
        self._q_vip = q_vip
        if venue_name:
            self._venue_name = venue_name
        self._draw()

    def _on_resize(self, event):
        if event.width > 120 and abs(event.width - self._cw) > 2:
            self._cw = event.width
            self._draw()

    def _hit_test(self, x: int, y: int) -> Optional[str]:
        vx0, vy0, vx1, vy1 = self._vip_bbox
        if vx0 <= x <= vx1 and vy0 <= y <= vy1:
            return "VIP"
        rx0, ry0, rx1, ry1 = self._reg_bbox
        if rx0 <= x <= rx1 and ry0 <= y <= ry1:
            return "Reguler"
        return None

    def _on_motion(self, event):
        hit = self._hit_test(event.x, event.y)
        if hit != self._hovered_tier:
            self._hovered_tier = hit
            self.configure(cursor="hand2" if hit else "")
            self._draw()

    def _on_leave(self, event=None):
        if self._hovered_tier is not None:
            self._hovered_tier = None
            self._draw()

    def _on_click(self, event):
        hit = self._hit_test(event.x, event.y)
        if hit:
            self._selected_tier = hit
            self._draw()
            self.on_select_tier(hit)

    def _rounded_poly(self, x0, y0, x1, y1, r, **kwargs):
        return draw_rounded_rect(self, x0, y0, x1, y1, r, **kwargs)

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = max(240, self._cw)
        h = self.MAP_HEIGHT
        cx = w / 2.0
        ui_f, mono_f = theme.resolve_fonts()

        is_vip = (self._selected_tier == "VIP")
        beam_col = theme.STATUS_VIP if is_vip else theme.ACCENT_BRIGHT

        # 1. Cahaya sorot panggung lembut (sweeping subtle cones)
        sway = math.sin(self._phase) * 18.0 if theme.is_motion_enabled() else 0.0
        beam_fill = hex_lerp(theme.BG_INPUT, beam_col, 0.14)
        self.create_polygon(
            cx - 56, 26,
            cx - 12, 26,
            cx - 108 + sway, h - 6,
            cx - 16 + sway * 0.6, h - 6,
            fill=beam_fill, outline=""
        )
        self.create_polygon(
            cx + 12, 26,
            cx + 56, 26,
            cx + 16 - sway * 0.6, h - 6,
            cx + 108 - sway, h - 6,
            fill=beam_fill, outline=""
        )

        # 2. Panggung Utama (MAIN STAGE) di puncak
        st_w = min(176, w * 0.50)
        sx0, sx1 = cx - st_w / 2, cx + st_w / 2
        self._rounded_poly(sx0, 8, sx1, 30, 7, fill="#242033", outline=beam_col, width=1.5)
        self.create_text(
            cx, 19, text="PANGGUNG UTAMA",
            fill=theme.TEXT_PRIMARY, font=(ui_f, 9, "bold")
        )

        # Titik lampu sorot panggung di tepi bawah stage
        for i in range(5):
            lx = sx0 + 18 + i * ((st_w - 36) / 4.0)
            self.create_oval(lx - 2, 28, lx + 2, 32, fill=beam_col, outline="")

        # 3. ZONA VIP (Front Row — langsung di depan panggung)
        vip_w = min(236, w - 64)
        vx0, vx1 = cx - vip_w / 2, cx + vip_w / 2
        vy0, vy1 = 40, 86
        self._vip_bbox = (vx0, vy0, vx1, vy1)

        vip_active = is_vip
        vip_hover = (self._hovered_tier == "VIP")
        vip_fill = "#2F230D" if vip_active else ("#231D15" if vip_hover else "#181522")
        vip_out = theme.STATUS_VIP if vip_active else (hex_lerp(theme.BORDER_DEFAULT, theme.STATUS_VIP, 0.55) if vip_hover else theme.BORDER_DEFAULT)
        vip_bw = 2.0 if vip_active else 1.2

        self._rounded_poly(vx0, vy0, vx1, vy1, 9, fill=vip_fill, outline=vip_out, width=vip_bw)

        dot_col_vip = theme.STATUS_VIP if vip_active else theme.BORDER_DEFAULT
        for col_i in range(9):
            dx = vx0 + 18 + col_i * ((vip_w - 36) / 8.0)
            self.create_oval(dx - 2, vy0 + 7, dx + 2, vy0 + 11, fill=dot_col_vip, outline="")

        self.create_text(
            cx, vy0 + 23, text="ZONA VIP  •  Front Row & Lounge",
            fill=theme.STATUS_VIP if vip_active else theme.TEXT_SECONDARY,
            font=(ui_f, 9, "bold")
        )
        self.create_text(
            cx, vy0 + 36, text=f"Tersedia {self._q_vip} kursi  (klik untuk pilih)",
            fill=theme.TEXT_PRIMARY if vip_active else theme.TEXT_MUTED,
            font=(mono_f, 8, "normal")
        )

        # 4. ZONA REGULER (Main Arena — lebih luas di belakang VIP)
        reg_w = min(312, w - 28)
        rx0, rx1 = cx - reg_w / 2, cx + reg_w / 2
        ry0, ry1 = 94, 150
        self._reg_bbox = (rx0, ry0, rx1, ry1)

        reg_active = not is_vip
        reg_hover = (self._hovered_tier == "Reguler")
        reg_fill = "#2D1520" if reg_active else ("#211722" if reg_hover else "#181522")
        reg_out = theme.ACCENT_BRIGHT if reg_active else (hex_lerp(theme.BORDER_DEFAULT, theme.ACCENT_BRIGHT, 0.55) if reg_hover else theme.BORDER_DEFAULT)
        reg_bw = 2.0 if reg_active else 1.2

        self._rounded_poly(rx0, ry0, rx1, ry1, 10, fill=reg_fill, outline=reg_out, width=reg_bw)

        dot_col_reg = theme.ACCENT_BRIGHT if reg_active else theme.BORDER_DEFAULT
        for row_off in (8, 15):
            for col_i in range(13):
                dx = rx0 + 20 + col_i * ((reg_w - 40) / 12.0)
                self.create_oval(dx - 2, ry0 + row_off, dx + 2, ry0 + row_off + 4, fill=dot_col_reg, outline="")

        self.create_text(
            cx, ry0 + 31, text="ZONA REGULER  •  Main Arena",
            fill=theme.ACCENT_TEXT_SOFT if reg_active else theme.TEXT_SECONDARY,
            font=(ui_f, 9, "bold")
        )
        self.create_text(
            cx, ry0 + 44, text=f"Tersedia {self._q_reg} kursi  (klik untuk pilih)",
            fill=theme.TEXT_PRIMARY if reg_active else theme.TEXT_MUTED,
            font=(mono_f, 8, "normal")
        )

    def _schedule(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        if self.winfo_exists() and theme.is_motion_enabled():
            self._after_id = self.after(75, self._tick)

    def _tick(self):
        self._after_id = None
        if not self.winfo_exists():
            return
        self._phase += 0.10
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
