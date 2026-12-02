"""
Komponen Event Card v3.0 (gui/components/event_card.py)
Kartu konser editorial interaktif:
- Poster header 108 px yang membakar (bake) badge genre, status LED, stempel tanggal,
  dan ilustrasi panggung langsung ke RGBA (bebas kotak hitam Tkinter).
- Mikro-interaksi hover: border menyala warna genre, elevasi halus, & sorot poster.
- Rincian kursi Reguler vs VIP yang informatif & tombol CTA tegas.
"""

from typing import Callable, Optional
import customtkinter as ctk

from gui import theme
from gui.controller import EventItem
from gui.components.visual_utils import create_poster_banner, get_icon
from gui.components.motion import animate_color


class EventCard(ctk.CTkFrame):
    """Kartu konser editorial interaktif untuk halaman Katalog Tiket."""

    POSTER_HEIGHT = 100

    def __init__(self, master, event_item: EventItem,
                 on_select: Callable[[str], None], **kwargs):
        super().__init__(
            master,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            height=344,
            **kwargs
        )
        self.pack_propagate(False)

        self.event_item = event_item
        self.on_select = on_select
        self._palette = theme.get_genre_palette(event_item.genre)
        self._current_banner_w = 0
        self._banner_img: Optional[ctk.CTkImage] = None
        self._hovered = False
        self._hover_leave_id: Optional[str] = None
        self._ico_pin = get_icon("pin", theme.TEXT_MUTED, 13)

        self._compute_status()
        self._build_card()
        self._bind_hover_recursive(self)

    def _compute_status(self):
        sisa = self.event_item.sisa_kapasitas_total
        pct = self.event_item.persentase_sisa
        if sisa <= 0:
            self._status_text = "HABIS"
            self._status_color = theme.STATUS_DANGER
            self._status_bg = theme.STATUS_DANGER_BG
            self._bar_color = theme.STATUS_DANGER
        elif pct <= 0.20:
            self._status_text = "TERBATAS"
            self._status_color = theme.STATUS_VIP
            self._status_bg = theme.STATUS_VIP_BG
            self._bar_color = theme.STATUS_VIP
        else:
            self._status_text = "TERSEDIA"
            self._status_color = theme.STATUS_SUCCESS
            self._status_bg = theme.STATUS_SUCCESS_BG
            self._bar_color = theme.STATUS_SUCCESS

    def _build_card(self):
        sisa = self.event_item.sisa_kapasitas_total
        pct = self.event_item.persentase_sisa
        q_reg = self.event_item.tiket_reguler.get_kapasitas()
        q_vip = self.event_item.tiket_vip.get_kapasitas()

        # 1. Header Poster Konser Seamless (Baked badges & date stub, 108 px)
        self.banner_frame = ctk.CTkFrame(
            self,
            height=self.POSTER_HEIGHT,
            fg_color="transparent",
            corner_radius=13,
            cursor="hand2"
        )
        self.banner_frame.pack(fill="x", padx=1, pady=(1, 0))
        self.banner_frame.pack_propagate(False)

        self._current_banner_w = 307
        self._banner_img = self._make_poster(307, hovered=False)
        self.lbl_banner = ctk.CTkLabel(self.banner_frame, text="", image=self._banner_img, cursor="hand2")
        self.lbl_banner.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.lbl_banner.bind("<Button-1>", lambda e: self._trigger_select())
        self.banner_frame.bind("<Configure>", self._on_banner_resize)

        # 2. Blok Info Konser
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(fill="x", padx=16, pady=(12, 6))

        self.lbl_title = ctk.CTkLabel(
            info_frame,
            text=self.event_item.nama,
            font=theme.get_font("h3_card"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
            justify="left"
        )
        self.lbl_title.pack(fill="x", pady=(0, 4))

        # Baris Venue + Jam Tampil dengan ikon vektor pin
        meta_row = ctk.CTkFrame(info_frame, fg_color="transparent")
        meta_row.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(meta_row, text="", image=self._ico_pin, width=14).pack(side="left", padx=(0, 5))
        ctk.CTkLabel(
            meta_row,
            text=f"{self.event_item.venue}  •  {self.event_item.waktu}",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(side="left", fill="x", expand=True)

        # Chip Mini Ketersediaan Tier (Reguler & VIP)
        tier_row = ctk.CTkFrame(info_frame, fg_color="transparent")
        tier_row.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            tier_row,
            text=f" Reguler {q_reg}",
            image=get_icon("ticket", theme.TEXT_SECONDARY, 12),
            compound="left",
            font=theme.get_font("data_mono_sm"),
            text_color=theme.TEXT_SECONDARY,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_SM,
            padx=8,
            pady=2
        ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            tier_row,
            text=f" VIP {q_vip}",
            image=get_icon("crown", theme.STATUS_VIP, 12),
            compound="left",
            font=theme.get_font("data_mono_sm"),
            text_color=theme.STATUS_VIP,
            fg_color=theme.STATUS_VIP_BG,
            corner_radius=theme.RADIUS_SM,
            padx=8,
            pady=2
        ).pack(side="left")

        # 3. Blok Kuota & Progress Bar
        quota_head = ctk.CTkFrame(self, fg_color="transparent")
        quota_head.pack(fill="x", padx=16, pady=(2, 4))

        ctk.CTkLabel(
            quota_head,
            text="Ketersediaan kursi",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="w"
        ).pack(side="left")

        ctk.CTkLabel(
            quota_head,
            text=f"{sisa} / {self.event_item.kapasitas_total_awal}",
            font=theme.get_font("data_mono_sm"),
            text_color=self._status_color,
            anchor="e"
        ).pack(side="right")

        self.progress_bar = ctk.CTkProgressBar(
            self,
            height=6,
            corner_radius=3,
            fg_color=theme.BG_INPUT,
            progress_color=self._bar_color
        )
        self.progress_bar.pack(fill="x", padx=16, pady=(0, 10))
        self.progress_bar.set(pct)

        # 4. Footer (di-anchor di bawah agar harga & tombol tidak pernah terpotong!)
        bot_row = ctk.CTkFrame(self, fg_color="transparent")
        bot_row.pack(side="bottom", fill="x", padx=16, pady=(0, 14))

        # Garis pemisah halus tepat di atas footer
        ctk.CTkFrame(self, height=1, fg_color=theme.BORDER_SUBTLE).pack(side="bottom", fill="x", padx=16, pady=(0, 10))

        price_box = ctk.CTkFrame(bot_row, fg_color="transparent")
        price_box.pack(side="left")

        ctk.CTkLabel(
            price_box,
            text="Mulai dari",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            price_box,
            text=f"Rp{self.event_item.harga_mulai:,.0f}",
            font=theme.get_font("data_mono"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(anchor="w")

        if sisa <= 0:
            self.btn_action = ctk.CTkButton(
                bot_row,
                text="Tiket Habis",
                width=114,
                height=36,
                font=theme.get_font("label_sm"),
                fg_color=theme.STATUS_DANGER_BG,
                text_color=theme.STATUS_DANGER,
                corner_radius=theme.RADIUS_MD,
                state="disabled"
            )
        else:
            self.btn_action = ctk.CTkButton(
                bot_row,
                text="Pilih Tiket",
                width=114,
                height=36,
                font=theme.get_font("label_sm"),
                fg_color=theme.ACCENT_PRIMARY,
                hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_ON_ACCENT,
                corner_radius=theme.RADIUS_MD,
                command=self._trigger_select
            )
        self.btn_action.pack(side="right")

    def _trigger_select(self):
        if not self.event_item.is_sold_out:
            self.on_select(self.event_item.id)

    def _make_poster(self, width: int, hovered: bool) -> ctk.CTkImage:
        return create_poster_banner(
            genre=self.event_item.genre,
            width=width,
            height=self.POSTER_HEIGHT,
            radius=13,
            status_text=self._status_text,
            status_color=self._status_color,
            status_bg=self._status_bg,
            day_num=self.event_item.day_num,
            month_short=self.event_item.month_short,
            hovered=hovered,
        )

    def _on_banner_resize(self, event):
        new_w = event.width
        if new_w > 60 and abs(new_w - self._current_banner_w) > 4:
            self._current_banner_w = new_w
            self._banner_img = self._make_poster(new_w, hovered=self._hovered)
            self.lbl_banner.configure(image=self._banner_img)

    def _bind_hover_recursive(self, widget):
        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        for child in widget.winfo_children():
            self._bind_hover_recursive(child)

    def _on_enter(self, event=None):
        if self._hover_leave_id:
            try:
                self.after_cancel(self._hover_leave_id)
            except Exception:
                pass
            self._hover_leave_id = None
        if not self._hovered:
            self._hovered = True
            self._apply_hover_state(True)

    def _on_leave(self, event=None):
        # Debounce singkat agar perpindahan kursor antar child widget tidak berkedip
        if self._hover_leave_id:
            try:
                self.after_cancel(self._hover_leave_id)
            except Exception:
                pass
        self._hover_leave_id = self.after(30, self._check_really_left)

    def _check_really_left(self):
        self._hover_leave_id = None
        if not self.winfo_exists():
            return
        try:
            px, py = self.winfo_pointerxy()
            rx, ry = self.winfo_rootx(), self.winfo_rooty()
            inside = (rx <= px <= rx + self.winfo_width()) and (ry <= py <= ry + self.winfo_height())
            if not inside and self._hovered:
                self._hovered = False
                self._apply_hover_state(False)
        except Exception:
            pass

    def _apply_hover_state(self, active: bool):
        glow_col = self._palette.get("glow", theme.ACCENT_BRIGHT)
        if active:
            animate_color(self, "border_color", theme.BORDER_DEFAULT, glow_col, 140, 6)
            animate_color(self, "fg_color", theme.BG_SURFACE, theme.BG_SURFACE_ELEVATED, 140, 6)
        else:
            animate_color(self, "border_color", glow_col, theme.BORDER_DEFAULT, 140, 6)
            animate_color(self, "fg_color", theme.BG_SURFACE_ELEVATED, theme.BG_SURFACE, 140, 6)

        if self._current_banner_w > 60:
            self._banner_img = self._make_poster(self._current_banner_w, hovered=active)
            self.lbl_banner.configure(image=self._banner_img)
