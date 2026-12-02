"""
Komponen KPI Card v3.0 (gui/components/kpi_card.py)
Kartu metrik kinerja Box Office dengan:
- Strip aksen vertikal kiri 3 px semantik.
- Lencana ikon vektor HighDPI di pojok kanan atas.
- Animasi count-up angka halus (ease-out) saat nilai diperbarui.
- Mikro-interaksi hover border lembut.
"""

from typing import Callable, Optional
import customtkinter as ctk

from gui import theme
from gui.components.visual_utils import get_icon
from gui.components.motion import animate_number, animate_color


class KPICard(ctk.CTkFrame):
    """Kartu metrik KPI ringkas dengan ikon vektor, strip aksen, dan animasi angka."""

    def __init__(self, master, title: str, value: str, subtext: str = "",
                 accent_color: Optional[str] = None,
                 accent_bg: Optional[str] = None,
                 icon_name: str = "ticket", **kwargs):
        super().__init__(
            master,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            height=86,
            **kwargs
        )
        self.grid_propagate(False)

        self._title = title
        self._value = value
        self._subtext = subtext
        self._accent_color = accent_color or theme.ACCENT_BRIGHT
        self._accent_bg = accent_bg or theme.ACCENT_TINT
        self._current_num: float = 0.0
        self._icon_img = get_icon(icon_name, self._accent_color, 16)

        # 1. Strip Aksen Vertikal Kiri (3 px)
        self.strip = ctk.CTkFrame(
            self,
            width=3,
            fg_color=self._accent_color,
            corner_radius=2
        )
        self.strip.place(x=0, y=14, relheight=0.66)

        # 2. Layout Grid Internal
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        # Judul KPI (Sentence / Title Case bersih)
        self.lbl_title = ctk.CTkLabel(
            self,
            text=self._title,
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        )
        self.lbl_title.grid(row=0, column=0, sticky="w", padx=(18, 8), pady=(12, 0))

        # Lencana Ikon Vektor di kanan atas
        icon_badge = ctk.CTkFrame(
            self,
            width=32,
            height=32,
            fg_color=self._accent_bg,
            corner_radius=8
        )
        icon_badge.grid(row=0, column=1, rowspan=2, sticky="ne", padx=(0, 14), pady=(12, 0))
        icon_badge.grid_propagate(False)
        ctk.CTkLabel(icon_badge, text="", image=self._icon_img).place(relx=0.5, rely=0.5, anchor="center")

        # Baris Nilai Besar + Subteks
        val_frame = ctk.CTkFrame(self, fg_color="transparent")
        val_frame.grid(row=1, column=0, sticky="nsew", padx=(18, 8), pady=(2, 8))

        self.lbl_value = ctk.CTkLabel(
            val_frame,
            text=self._value,
            font=theme.get_font("kpi_value"),
            text_color=self._accent_color,
            anchor="w"
        )
        self.lbl_value.pack(side="left")

        self.lbl_subtext = ctk.CTkLabel(
            val_frame,
            text=self._subtext,
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="w"
        )
        self.lbl_subtext.pack(side="left", padx=(8, 0), pady=(5, 0))

        # Subtle hover illumination
        self.bind("<Enter>", lambda e: animate_color(self, "border_color", theme.BORDER_DEFAULT, self._accent_color, 150, 6))
        self.bind("<Leave>", lambda e: animate_color(self, "border_color", self._accent_color, theme.BORDER_DEFAULT, 150, 6))

    def update_value(self, new_value: str, new_subtext: Optional[str] = None):
        """Memperbarui nilai teks secara langsung."""
        self.lbl_value.configure(text=new_value)
        if new_subtext is not None:
            self.lbl_subtext.configure(text=new_subtext)

    def update_numeric(self, target_val: float, formatter: Callable[[float], str],
                       new_subtext: Optional[str] = None, animate: bool = True):
        """Memperbarui angka KPI dengan animasi count-up ease-out halus."""
        if new_subtext is not None:
            self.lbl_subtext.configure(text=new_subtext)

        if animate:
            animate_number(self.lbl_value, self._current_num, target_val, formatter, duration_ms=360, steps=14)
        else:
            self.lbl_value.configure(text=formatter(target_val))
        self._current_num = float(target_val)
