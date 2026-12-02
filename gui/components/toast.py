"""
Komponen Toast Notification Animatif (gui/components/toast.py)
Notifikasi melayang di pojok kanan atas dengan animasi slide-in halus,
ikon vektor HighDPI, dan progress bar hitung mundur auto-dismiss.
"""

import tkinter as tk
from typing import Optional
import customtkinter as ctk

from gui import theme
from gui.components.motion import ease_out_cubic
from gui.components.visual_utils import get_icon


class Toast(ctk.CTkFrame):
    """Floating notification dengan slide-in animation dan progress bar countdown."""

    def __init__(self, master, message: str, toast_type: str = "success",
                 duration_ms: int = 3400, **kwargs):
        is_success = (toast_type.lower() == "success")
        accent = theme.STATUS_SUCCESS if is_success else theme.STATUS_DANGER
        accent_bg = theme.STATUS_SUCCESS_BG if is_success else theme.STATUS_DANGER_BG

        super().__init__(
            master,
            fg_color=theme.BG_SURFACE_ELEVATED,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=accent if not is_success else theme.BORDER_DEFAULT,
            width=340,
            height=76,
            **kwargs
        )
        self.pack_propagate(False)

        self._accent = accent
        self._duration_ms = duration_ms
        self._after_ids = []
        self._dismissed = False

        # Simpan referensi ikon agar bebas GC
        self._ico_badge = get_icon("verify" if is_success else "close", accent, 16)
        self._ico_close = get_icon("close", theme.TEXT_MUTED, 12)

        # Konten utama atas
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=12, pady=(10, 6))

        # Lencana ikon bulat kiri
        icon_pill = ctk.CTkFrame(
            body,
            width=32,
            height=32,
            fg_color=accent_bg,
            corner_radius=16
        )
        icon_pill.pack(side="left", padx=(0, 10))
        icon_pill.pack_propagate(False)

        ctk.CTkLabel(icon_pill, text="", image=self._ico_badge).pack(expand=True)

        # Teks judul & pesan
        text_box = ctk.CTkFrame(body, fg_color="transparent")
        text_box.pack(side="left", fill="both", expand=True)

        title_txt = "Berhasil" if is_success else "Perhatian"
        ctk.CTkLabel(
            text_box,
            text=title_txt,
            font=theme.get_font("label_ui"),
            text_color=accent,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            text_box,
            text=message,
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
            wraplength=235,
            justify="left"
        ).pack(anchor="w", pady=(1, 0))

        # Tombol tutup
        btn_close = ctk.CTkButton(
            body,
            text="",
            image=self._ico_close,
            width=26,
            height=26,
            fg_color="transparent",
            hover_color=theme.BG_SURFACE_HOVER,
            corner_radius=13,
            command=self.dismiss
        )
        btn_close.pack(side="right", anchor="n")

        # Progress bar hitung mundur di tepi bawah (tinggi 3 px)
        self._prog_canvas = tk.Canvas(
            self,
            height=3,
            bg=theme.BG_SURFACE_ELEVATED,
            highlightthickness=0,
            bd=0
        )
        self._prog_canvas.pack(fill="x", side="bottom", padx=8, pady=(0, 4))
        self._bar_rect = self._prog_canvas.create_rectangle(0, 0, 324, 3, fill=accent, outline="")

        # Animasi slide-in dari kanan
        if theme.is_motion_enabled():
            self.place(relx=1.0, rely=0.0, x=340, y=16, anchor="ne")
            self.lift()
            self._animate_slide_in(0, 10)
        else:
            self.place(relx=1.0, rely=0.0, x=-18, y=16, anchor="ne")
            self.lift()

        self._start_countdown()

    def _animate_slide_in(self, step: int, total_steps: int):
        if self._dismissed or not self.winfo_exists():
            return
        t = ease_out_cubic(step / float(total_steps))
        cur_x = int(340 + (-18 - 340) * t)
        self.place_configure(x=cur_x)
        if step < total_steps:
            aid = self.after(16, self._animate_slide_in, step + 1, total_steps)
            self._after_ids.append(aid)

    def _start_countdown(self):
        if not theme.is_motion_enabled():
            aid = self.after(self._duration_ms, self.dismiss)
            self._after_ids.append(aid)
            return

        ticks = max(12, self._duration_ms // 45)
        interval = max(20, self._duration_ms // ticks)

        def _tick(i: int):
            if self._dismissed or not self.winfo_exists():
                return
            rem = max(0.0, 1.0 - (i / float(ticks)))
            w = max(1, self._prog_canvas.winfo_width() or 324)
            self._prog_canvas.coords(self._bar_rect, 0, 0, int(w * rem), 3)
            if i < ticks:
                aid = self.after(interval, _tick, i + 1)
                self._after_ids.append(aid)
            else:
                self.dismiss()

        aid = self.after(interval, _tick, 1)
        self._after_ids.append(aid)

    def dismiss(self):
        """Menutup toast dengan aman."""
        if self._dismissed:
            return
        self._dismissed = True
        for aid in self._after_ids:
            try:
                self.after_cancel(aid)
            except Exception:
                pass
        self._after_ids.clear()
        try:
            self.destroy()
        except Exception:
            pass


def show_toast(master, message: str, toast_type: str = "success", duration_ms: int = 3400) -> Toast:
    """Helper fungsi global untuk memunculkan Toast di atas master widget."""
    return Toast(master, message=message, toast_type=toast_type, duration_ms=duration_ms)
