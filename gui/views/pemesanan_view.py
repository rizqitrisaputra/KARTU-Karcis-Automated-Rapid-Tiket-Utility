"""
Halaman Pemesanan Cepat v3.0 (gui/views/pemesanan_view.py)
Layout Split 2-Kolom Responsif:
- Kiri (56%): Formulir identitas, pilihan event, kartu tier 124 px bebas clipping,
  stepper kuantitas + quick-pick chips, validasi inline & fokus animatif (bebas scrollbar kosong).
- Kanan (44%): Interactive StageMapCanvas (klik zona VIP/Reguler langsung di peta panggung),
  Live Mini Boarding Pass Preview yang berubah real-time saat mengetik,
  serta Total Bayar dengan animasi angka halus.
"""

import tkinter as tk
from typing import Callable, Optional
import customtkinter as ctk

from gui import theme
from gui.controller import TicketController
from gui.components.stage_map import StageMapCanvas
from gui.components.ticket_modal import TicketModal
from gui.components.toast import show_toast
from gui.components.motion import animate_color, animate_number, pulse_error_border, draw_rounded_rect
from gui.components.visual_utils import get_icon


class LiveTicketStub(tk.Canvas):
    """Preview stub E-Ticket mini interaktif yang berubah real-time saat pengguna mengisi form."""

    STUB_HEIGHT = 108

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            height=self.STUB_HEIGHT,
            bg=theme.BG_SURFACE,
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self._cw = 340
        self._data = {
            "event": "Konser Musik Informatika",
            "venue": "Main Hall Informatika",
            "tanggal": "12 Des 2026",
            "nama": "Nama Penonton",
            "tier": "Reguler",
            "zona": "Zona Reguler",
            "qty": 1,
            "harga_satuan": 150000.0,
        }
        self.bind("<Configure>", self._on_resize)
        self._draw()

    def update_preview(self, **kwargs):
        self._data.update(kwargs)
        self._draw()

    def _on_resize(self, event):
        if event.width > 120 and abs(event.width - self._cw) > 2:
            self._cw = event.width
            self._draw()

    def _rounded(self, x0, y0, x1, y1, r, **kwargs):
        return draw_rounded_rect(self, x0, y0, x1, y1, r, **kwargs)

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = max(240, self._cw)
        h = self.STUB_HEIGHT
        ui_f, mono_f = theme.resolve_fonts()

        is_vip = (str(self._data["tier"]).upper() == "VIP")
        accent = theme.STATUS_VIP if is_vip else theme.ACCENT_BRIGHT
        accent_bg = theme.STATUS_VIP_BG if is_vip else theme.ACCENT_TINT
        stub_bg = "#1D1812" if is_vip else "#14121D"

        # Tubuh tiket
        self._rounded(2, 2, w - 2, h - 2, 12, fill=stub_bg, outline=accent, width=1.2)

        # Strip aksen vertikal kiri
        self.create_rectangle(3, 14, 7, h - 14, fill=accent, outline="")

        # Garis sobek vertikal (66% dari lebar agar kolom kanan tetap lega di 1024px)
        split_x = int(w * 0.66)
        self.create_line(split_x, 12, split_x, h - 12, fill=theme.BORDER_DEFAULT, dash=(4, 4), width=1)

        # Cekungan setengah lingkaran perforasi atas & bawah di garis sobek
        nr = 7
        self.create_oval(split_x - nr, -nr + 2, split_x + nr, nr + 2, fill=theme.BG_SURFACE, outline=accent, width=1)
        self.create_oval(split_x - nr, h - nr - 2, split_x + nr, h + nr - 2, fill=theme.BG_SURFACE, outline=accent, width=1)

        # Sisi Kiri: Live Preview Data Tiket (pemotongan dinamis sesuai lebar aktual split_x)
        avail_left = max(120, split_x - 28)
        max_title_ch = max(14, int(avail_left / 8.2))
        max_sub_ch = max(16, int(avail_left / 6.3))

        ev_name = str(self._data["event"])
        if len(ev_name) > max_title_ch:
            ev_name = ev_name[:max_title_ch - 1] + "…"

        sub_meta = f"{self._data['tanggal']} • {self._data['venue']}"
        if len(sub_meta) > max_sub_ch:
            sub_meta = sub_meta[:max_sub_ch - 1] + "…"

        holder = str(self._data["nama"]).strip() or "Nama Penonton..."
        is_placeholder = not str(self._data["nama"]).strip()
        if len(holder) > max_title_ch + 2:
            holder = holder[:max_title_ch + 1] + "…"

        self.create_text(
            18, 17, text="LIVE PREVIEW E-TICKET", anchor="w",
            fill=accent, font=(ui_f, 8, "bold")
        )
        self.create_text(
            18, 37, text=ev_name, anchor="w",
            fill=theme.TEXT_PRIMARY, font=(ui_f, 11, "bold")
        )
        self.create_text(
            18, 56, text=sub_meta, anchor="w",
            fill=theme.TEXT_SECONDARY, font=(ui_f, 9, "normal")
        )
        self.create_text(
            18, 76, text="Pemegang:", anchor="w",
            fill=theme.TEXT_MUTED, font=(ui_f, 8, "normal")
        )
        self.create_text(
            18, 92, text=holder, anchor="w",
            fill=theme.TEXT_MUTED if is_placeholder else theme.TEXT_PRIMARY,
            font=(ui_f, 10, "bold")
        )

        # Sisi Kanan (Stub Sobekan): Badge Tier, Jumlah, & Harga Satuan
        rcx = split_x + (w - split_x) / 2.0
        pill_hw = min(36, int((w - split_x) / 2 - 8))
        self._rounded(rcx - pill_hw, 15, rcx + pill_hw, 37, 9, fill=accent_bg, outline=accent, width=1)
        self.create_text(
            rcx, 26, text="VIP PASS" if is_vip else "REGULER",
            fill=accent, font=(ui_f, 8, "bold")
        )
        self.create_text(
            rcx, 56, text=f"×{self._data['qty']} Tiket",
            fill=theme.TEXT_PRIMARY, font=(mono_f, 12, "bold")
        )
        self.create_text(
            rcx, 77, text=f"Rp{self._data['harga_satuan']:,.0f}",
            fill=theme.TEXT_SECONDARY, font=(mono_f, 9, "normal")
        )
        self.create_text(
            rcx, 93, text="QR Instan",
            fill=theme.STATUS_SUCCESS, font=(ui_f, 8, "bold")
        )


class PemesananView(ctk.CTkFrame):
    """View formulir pemesanan cepat v3.0 dengan Peta Panggung & Preview Tiket Live."""

    def __init__(self, master, controller: TicketController,
                 on_order_success: Optional[Callable[[], None]] = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.controller = controller
        self.on_order_success = on_order_success

        events = self.controller.get_all_events()
        self.selected_event_id = events[0].id if events else "EVT-01"
        self.selected_tier = "Reguler"
        self.ticket_quantity = 1
        self._is_submitting = False
        self._displayed_total = 0.0
        self._qty_chip_btns = {}

        self.controller.add_listener(self._on_data_updated)
        self._build_ui()
        self._select_tier("Reguler")

    def set_selected_event(self, event_id: str):
        ev = self.controller.get_event_by_id(event_id)
        if not ev:
            return
        self.selected_event_id = event_id
        self.combo_event.set(f"{ev.nama} ({ev.id})")
        self._update_tier_cards()
        self._update_order_summary()

    def _build_ui(self):
        # Grid 2 Kolom Responsif (Kiri 55% Form, Kanan 45% Peta Panggung & Live Preview)
        self.grid_columnconfigure(0, weight=55, uniform="order_col")
        self.grid_columnconfigure(1, weight=45, uniform="order_col")
        self.grid_rowconfigure(0, weight=1)

        # ======================================================================
        # PANEL KIRI: FORMULIR PEMESANAN (FIT TANPA SCROLLBAR KOSONG)
        # ======================================================================
        left_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(theme.SPACE_2XL, 10), pady=(theme.SPACE_MD, theme.SPACE_LG))

        form = ctk.CTkFrame(left_card, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=22, pady=18)

        # Judul Form
        ctk.CTkLabel(
            form,
            text="Detail Pemesanan Tiket",
            font=theme.get_font("h2_section"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 12))

        # 1. Pilihan Event Konser
        ctk.CTkLabel(
            form,
            text=" Pilih Konser",
            image=get_icon("music", theme.TEXT_SECONDARY, 14),
            compound="left",
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        events = self.controller.get_all_events()
        event_options = [f"{e.nama} ({e.id})" for e in events]

        self.combo_event = ctk.CTkOptionMenu(
            form,
            values=event_options,
            font=theme.get_font("body_default"),
            height=40,
            fg_color=theme.BG_INPUT,
            button_color=theme.BG_SURFACE_ELEVATED,
            button_hover_color=theme.BG_SURFACE_HOVER,
            dropdown_fg_color=theme.BG_SURFACE_ELEVATED,
            dropdown_hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            command=self._on_event_changed
        )
        self.combo_event.pack(fill="x", pady=(0, 14))

        # 2. Pilihan Kategori Tiket (2 Kartu 124 px — bebas clipping & sinkron dengan StageMap)
        ctk.CTkLabel(
            form,
            text="Kategori Tiket (atau klik langsung di Peta Panggung)",
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 6))

        self.tier_container = ctk.CTkFrame(form, fg_color="transparent")
        self.tier_container.pack(fill="x", pady=(0, 14))
        self.tier_container.grid_columnconfigure(0, weight=1, uniform="tier")
        self.tier_container.grid_columnconfigure(1, weight=1, uniform="tier")

        self.card_reguler = ctk.CTkFrame(
            self.tier_container,
            height=124,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_LG,
            border_width=2,
            border_color=theme.BORDER_FOCUS,
            cursor="hand2"
        )
        self.card_reguler.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.card_reguler.pack_propagate(False)
        self.card_reguler.bind("<Button-1>", lambda e: self._select_tier("Reguler"))

        self.card_vip = ctk.CTkFrame(
            self.tier_container,
            height=124,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            cursor="hand2"
        )
        self.card_vip.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.card_vip.pack_propagate(False)
        self.card_vip.bind("<Button-1>", lambda e: self._select_tier("VIP"))

        self._build_tier_card_content()

        # 3. Identitas Penonton: Nama Lengkap
        ctk.CTkLabel(
            form,
            text=" Nama Lengkap Penonton",
            image=get_icon("user", theme.TEXT_SECONDARY, 14),
            compound="left",
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        self.entry_name = ctk.CTkEntry(
            form,
            placeholder_text="Masukkan nama sesuai identitas...",
            font=theme.get_font("body_default"),
            height=38,
            fg_color=theme.BG_INPUT,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD
        )
        self.entry_name.pack(fill="x")
        self.entry_name.bind("<KeyRelease>", self._on_name_typed)
        self.entry_name.bind("<FocusIn>", lambda e: animate_color(self.entry_name, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 130))
        self.entry_name.bind("<FocusOut>", lambda e: self._on_input_blur(self.entry_name, self.err_name))

        self.err_name = ctk.CTkLabel(
            form,
            text="",
            font=theme.get_font("caption_error"),
            text_color=theme.STATUS_DANGER,
            height=16,
            anchor="w"
        )
        self.err_name.pack(fill="x", pady=(2, 8))

        # 4. Identitas Penonton: Email
        ctk.CTkLabel(
            form,
            text=" Email Pengiriman E-Ticket",
            image=get_icon("mail", theme.TEXT_SECONDARY, 14),
            compound="left",
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        self.entry_email = ctk.CTkEntry(
            form,
            placeholder_text="nama@email.com",
            font=theme.get_font("body_default"),
            height=38,
            fg_color=theme.BG_INPUT,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD
        )
        self.entry_email.pack(fill="x")
        self.entry_email.bind("<KeyRelease>", lambda e: self._clear_error("email"))
        self.entry_email.bind("<FocusIn>", lambda e: animate_color(self.entry_email, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 130))
        self.entry_email.bind("<FocusOut>", lambda e: self._on_input_blur(self.entry_email, self.err_email))

        self.err_email = ctk.CTkLabel(
            form,
            text="",
            font=theme.get_font("caption_error"),
            text_color=theme.STATUS_DANGER,
            height=16,
            anchor="w"
        )
        self.err_email.pack(fill="x", pady=(2, 8))

        # 5. Kontrol Kuantitas Tiket (Stepper + Quick Pick Chips 1-5)
        ctk.CTkLabel(
            form,
            text="Jumlah Tiket (maksimal 5 tiket per transaksi)",
            font=theme.get_font("label_sm"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 6))

        qty_row = ctk.CTkFrame(form, fg_color="transparent")
        qty_row.pack(fill="x")

        self.btn_minus = ctk.CTkButton(
            qty_row,
            text="−",
            width=38,
            height=36,
            font=theme.get_font("h2_section"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            command=self._decrease_quantity
        )
        self.btn_minus.pack(side="left", padx=(0, 6))

        self.lbl_qty_value = ctk.CTkLabel(
            qty_row,
            text=str(self.ticket_quantity),
            width=46,
            height=36,
            font=theme.get_font("price_total"),
            text_color=theme.TEXT_PRIMARY,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_MD
        )
        self.lbl_qty_value.pack(side="left", padx=(0, 6))

        self.btn_plus = ctk.CTkButton(
            qty_row,
            text="+",
            width=38,
            height=36,
            font=theme.get_font("h2_section"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            command=self._increase_quantity
        )
        self.btn_plus.pack(side="left", padx=(0, 14))

        # Quick-pick chips jumlah tiket
        for q_num in (1, 2, 3, 5):
            chip = ctk.CTkButton(
                qty_row,
                text=f"×{q_num}",
                width=42,
                height=34,
                font=theme.get_font("data_mono_sm"),
                fg_color=theme.ACCENT_TINT if q_num == 1 else theme.BG_INPUT,
                hover_color=theme.BG_SURFACE_HOVER,
                text_color=theme.ACCENT_TEXT_SOFT if q_num == 1 else theme.TEXT_SECONDARY,
                border_width=1,
                border_color=theme.ACCENT_TINT_BORDER if q_num == 1 else theme.BORDER_SUBTLE,
                corner_radius=theme.RADIUS_MD,
                command=lambda n=q_num: self._set_quantity(n)
            )
            chip.pack(side="left", padx=3)
            self._qty_chip_btns[q_num] = chip

        self.err_qty = ctk.CTkLabel(
            form,
            text="",
            font=theme.get_font("caption_error"),
            text_color=theme.STATUS_DANGER,
            height=16,
            anchor="w"
        )
        self.err_qty.pack(fill="x", pady=(4, 0))

        # ======================================================================
        # PANEL KANAN: PETA PANGGUNG INTERAKTIF + LIVE PREVIEW TIKET + TOTAL
        # ======================================================================
        right_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        right_card.grid(row=0, column=1, sticky="nsew", padx=(10, theme.SPACE_2XL), pady=(theme.SPACE_MD, theme.SPACE_LG))

        sum_inner = ctk.CTkFrame(right_card, fg_color="transparent")
        sum_inner.pack(fill="both", expand=True, padx=20, pady=18)

        # Header Peta Panggung
        map_head = ctk.CTkFrame(sum_inner, fg_color="transparent")
        map_head.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            map_head,
            text="Peta Panggung & Zona",
            font=theme.get_font("h2_section"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(side="left")

        self.lbl_map_venue = ctk.CTkLabel(
            map_head,
            text="Main Hall Informatika",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="e"
        )
        self.lbl_map_venue.pack(side="right")

        # Komponen Peta Panggung Interaktif
        self.stage_map = StageMapCanvas(
            sum_inner,
            on_select_tier=self._select_tier
        )
        self.stage_map.pack(fill="x", pady=(0, 10))

        # Live Mini Boarding Pass Preview
        self.live_stub = LiveTicketStub(sum_inner)
        self.live_stub.pack(fill="x", pady=(0, 10))

        # Kotak Ringkas Fasilitas Tier Terpilih
        self.perks_box = ctk.CTkFrame(
            sum_inner,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_MD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE
        )
        self.perks_box.pack(fill="x", pady=(0, 10))

        self.lbl_perk_tier = ctk.CTkLabel(
            self.perks_box,
            text="• Akses Standar Zona Reguler  •  Bebas biaya admin",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        )
        self.lbl_perk_tier.pack(fill="x", padx=12, pady=(7, 2))

        ctk.CTkLabel(
            self.perks_box,
            text="• Terbit QR Code E-Ticket resmi & tercatat otomatis di Manifest",
            font=theme.get_font("caption_error"),
            text_color=theme.STATUS_SUCCESS,
            anchor="w"
        ).pack(fill="x", padx=12, pady=(0, 7))

        # Footer Bawah Panel Kanan (di-anchor side="bottom" agar Total Bayar & CTA selalu tampil penuh!)
        self.btn_submit = ctk.CTkButton(
            sum_inner,
            text=" Konfirmasi & Terbitkan Tiket",
            image=get_icon("qr", theme.TEXT_ON_ACCENT, 18),
            compound="left",
            font=theme.get_font("label_ui"),
            height=44,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_HOVER,
            text_color=theme.TEXT_ON_ACCENT,
            corner_radius=theme.RADIUS_MD,
            command=self._handle_submit
        )
        self.btn_submit.pack(side="bottom", fill="x")

        total_row = ctk.CTkFrame(sum_inner, fg_color="transparent")
        total_row.pack(side="bottom", fill="x", pady=(0, 12))

        total_lbl_box = ctk.CTkFrame(total_row, fg_color="transparent")
        total_lbl_box.pack(side="left", fill="y")

        ctk.CTkLabel(
            total_lbl_box,
            text="Total Pembayaran",
            font=theme.get_font("body_strong"),
            text_color=theme.TEXT_PRIMARY
        ).pack(anchor="w")

        self.lbl_sub_tax = ctk.CTkLabel(
            total_lbl_box,
            text="Termasuk pajak & biaya layanan",
            font=theme.get_font("caption_error"),
            text_color=theme.ACCENT_TEXT_SOFT
        )
        self.lbl_sub_tax.pack(anchor="w")

        self.lbl_total_price = ctk.CTkLabel(
            total_row,
            text="Rp0",
            font=theme.get_font("price_total"),
            text_color=theme.TEXT_PRIMARY
        )
        self.lbl_total_price.pack(side="right")

        ctk.CTkFrame(sum_inner, height=1, fg_color=theme.BORDER_SUBTLE).pack(side="bottom", fill="x", pady=(0, 10))

        # Inisialisasi data awal
        self._update_tier_cards()
        self._update_order_summary()

    def _build_tier_card_content(self):
        """Membangun isi visual 4 baris di dalam kartu pilihan Reguler & VIP (tinggi 124 px)."""
        # --- REGULER ---
        for w in self.card_reguler.winfo_children():
            w.destroy()

        r_top = ctk.CTkFrame(self.card_reguler, fg_color="transparent", height=24)
        r_top.pack(fill="x", padx=12, pady=(10, 2))

        ctk.CTkLabel(
            r_top, text=" Reguler",
            image=get_icon("ticket", theme.TEXT_PRIMARY, 16), compound="left",
            font=theme.get_font("body_strong"), text_color=theme.TEXT_PRIMARY
        ).pack(side="left")

        self.lbl_r_badge = ctk.CTkLabel(
            r_top, text="Dipilih",
            font=theme.get_font("data_mono_sm"),
            text_color=theme.ACCENT_TEXT_SOFT,
            fg_color=theme.ACCENT_TINT,
            corner_radius=theme.RADIUS_PILL,
            padx=8, pady=1
        )
        self.lbl_r_badge.pack(side="right")

        self.lbl_r_price = ctk.CTkLabel(
            self.card_reguler, text="Rp0",
            font=theme.get_font("data_mono"), text_color=theme.TEXT_PRIMARY, anchor="w"
        )
        self.lbl_r_price.pack(fill="x", padx=12, pady=(2, 2))

        self.lbl_r_quota = ctk.CTkLabel(
            self.card_reguler, text="Sisa: 0 kursi",
            font=theme.get_font("data_mono_sm"), text_color=theme.STATUS_SUCCESS, anchor="w"
        )
        self.lbl_r_quota.pack(fill="x", padx=12, pady=(0, 2))

        ctk.CTkLabel(
            self.card_reguler, text="Main Arena  •  Akses Standar",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x", padx=12, pady=(0, 8))

        # --- VIP PASS ---
        for w in self.card_vip.winfo_children():
            w.destroy()

        v_top = ctk.CTkFrame(self.card_vip, fg_color="transparent", height=24)
        v_top.pack(fill="x", padx=12, pady=(10, 2))

        ctk.CTkLabel(
            v_top, text=" VIP Pass",
            image=get_icon("crown", theme.STATUS_VIP, 16), compound="left",
            font=theme.get_font("body_strong"), text_color=theme.STATUS_VIP
        ).pack(side="left")

        self.lbl_v_badge = ctk.CTkLabel(
            v_top, text="",
            font=theme.get_font("data_mono_sm"),
            text_color=theme.STATUS_VIP,
            fg_color="transparent",
            corner_radius=theme.RADIUS_PILL,
            padx=8, pady=1
        )
        self.lbl_v_badge.pack(side="right")

        self.lbl_v_price = ctk.CTkLabel(
            self.card_vip, text="Rp0",
            font=theme.get_font("data_mono"), text_color=theme.TEXT_PRIMARY, anchor="w"
        )
        self.lbl_v_price.pack(fill="x", padx=12, pady=(2, 2))

        self.lbl_v_quota = ctk.CTkLabel(
            self.card_vip, text="Sisa: 0 kursi",
            font=theme.get_font("data_mono_sm"), text_color=theme.STATUS_VIP, anchor="w"
        )
        self.lbl_v_quota.pack(fill="x", padx=12, pady=(0, 2))

        ctk.CTkLabel(
            self.card_vip, text="Front Row  •  Fast Track & Lounge",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x", padx=12, pady=(0, 8))

        # Bind klik seluruh anak kartu
        def _bind_all(parent, tier_val):
            for child in parent.winfo_children():
                child.bind("<Button-1>", lambda e, t=tier_val: self._select_tier(t))
                _bind_all(child, tier_val)

        _bind_all(self.card_reguler, "Reguler")
        _bind_all(self.card_vip, "VIP")

    def _on_input_blur(self, entry_widget, err_label):
        if not err_label.cget("text"):
            animate_color(entry_widget, "border_color", theme.BORDER_FOCUS, theme.BORDER_DEFAULT, 130)

    def _on_name_typed(self, event=None):
        self._clear_error("nama")
        self.live_stub.update_preview(nama=self.entry_name.get())

    def _select_tier(self, tier: str):
        self.selected_tier = tier
        if tier == "Reguler":
            self.card_reguler.configure(border_width=2, fg_color="#1D1219")
            animate_color(self.card_reguler, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 150)
            self.card_vip.configure(border_width=1, border_color=theme.BORDER_DEFAULT, fg_color=theme.BG_INPUT)
            self.lbl_r_badge.configure(text="Dipilih", fg_color=theme.ACCENT_TINT, text_color=theme.ACCENT_TEXT_SOFT)
            self.lbl_v_badge.configure(text="", fg_color="transparent")
            self.lbl_perk_tier.configure(text="• Akses Main Arena Reguler • Tanpa biaya admin")
            self.lbl_sub_tax.configure(text="Bebas biaya tambahan", text_color=theme.ACCENT_TEXT_SOFT)
        else:
            self.card_reguler.configure(border_width=1, border_color=theme.BORDER_DEFAULT, fg_color=theme.BG_INPUT)
            self.card_vip.configure(border_width=2, fg_color="#211A10")
            animate_color(self.card_vip, "border_color", theme.BORDER_DEFAULT, theme.BORDER_VIP_ACTIVE, 150)
            self.lbl_v_badge.configure(text="Dipilih", fg_color=theme.STATUS_VIP_BG, text_color=theme.STATUS_VIP)
            self.lbl_r_badge.configure(text="", fg_color="transparent")
            self.lbl_perk_tier.configure(text="• Front Row eksklusif, Fast Track & VIP Lounge")
            self.lbl_sub_tax.configure(text="Termasuk pajak VIP 10% & fasilitas Rp50.000", text_color=theme.STATUS_VIP)

        self._clear_error("kursi")
        self._update_order_summary()

    def _on_event_changed(self, choice: str):
        if "(" in choice and ")" in choice:
            ev_id = choice.split("(")[-1].replace(")", "").strip()
            self.selected_event_id = ev_id
        self._update_tier_cards()
        self._update_order_summary()

    def _update_tier_cards(self):
        ev = self.controller.get_event_by_id(self.selected_event_id)
        if not ev:
            return
        p_reg = ev.tiket_reguler.hitung_harga()
        q_reg = ev.tiket_reguler.get_kapasitas()
        p_vip = ev.tiket_vip.hitung_harga()
        q_vip = ev.tiket_vip.get_kapasitas()

        self.lbl_r_price.configure(text=f"Rp{p_reg:,.0f}")
        self.lbl_r_quota.configure(
            text=f"Sisa: {q_reg} kursi",
            text_color=theme.STATUS_SUCCESS if q_reg > 10 else theme.STATUS_DANGER
        )
        self.lbl_v_price.configure(text=f"Rp{p_vip:,.0f}")
        self.lbl_v_quota.configure(
            text=f"Sisa: {q_vip} kursi",
            text_color=theme.STATUS_VIP if q_vip > 3 else theme.STATUS_DANGER
        )

    def _sync_qty_chips(self):
        for n, btn in self._qty_chip_btns.items():
            active = (n == self.ticket_quantity)
            btn.configure(
                fg_color=theme.ACCENT_TINT if active else theme.BG_INPUT,
                text_color=theme.ACCENT_TEXT_SOFT if active else theme.TEXT_SECONDARY,
                border_color=theme.ACCENT_TINT_BORDER if active else theme.BORDER_SUBTLE
            )

    def _set_quantity(self, qty: int):
        ev = self.controller.get_event_by_id(self.selected_event_id)
        max_limit = 5
        if ev:
            t = ev.tiket_vip if self.selected_tier == "VIP" else ev.tiket_reguler
            max_limit = min(5, max(1, t.get_kapasitas()))
        self.ticket_quantity = max(1, min(qty, max_limit))
        self.lbl_qty_value.configure(text=str(self.ticket_quantity))
        self._sync_qty_chips()
        self._clear_error("jumlah")
        self._update_order_summary()

    def _decrease_quantity(self):
        if self.ticket_quantity > 1:
            self._set_quantity(self.ticket_quantity - 1)

    def _increase_quantity(self):
        ev = self.controller.get_event_by_id(self.selected_event_id)
        max_limit = 5
        if ev:
            t = ev.tiket_vip if self.selected_tier == "VIP" else ev.tiket_reguler
            max_limit = min(5, t.get_kapasitas())

        if self.ticket_quantity < max_limit:
            self._set_quantity(self.ticket_quantity + 1)
        elif self.ticket_quantity >= 5:
            self.err_qty.configure(text="Maksimal pembelian hanya 5 tiket per transaksi!")

    def _update_order_summary(self):
        ev = self.controller.get_event_by_id(self.selected_event_id)
        est = self.controller.hitung_estimasi_harga(
            self.selected_event_id,
            self.selected_tier,
            self.ticket_quantity
        )
        if "error" in est or not ev:
            return

        # Sinkronkan Peta Panggung Interaktif
        self.lbl_map_venue.configure(text=ev.venue)
        self.stage_map.update_state(
            selected_tier=self.selected_tier,
            q_reg=ev.tiket_reguler.get_kapasitas(),
            q_vip=ev.tiket_vip.get_kapasitas(),
            venue_name=ev.venue
        )

        # Sinkronkan Live Mini Boarding Pass Preview
        self.live_stub.update_preview(
            event=ev.nama,
            venue=ev.venue,
            tanggal=ev.tanggal,
            nama=self.entry_name.get(),
            tier=est["tier"],
            zona=est["zona"],
            qty=self.ticket_quantity,
            harga_satuan=est["harga_satuan"]
        )

        # Animasi angka Total Bayar yang mulus
        new_total = float(est["total"])
        animate_number(
            self.lbl_total_price,
            self._displayed_total,
            new_total,
            lambda v: f"Rp{v:,.0f}",
            duration_ms=260,
            steps=12
        )
        self._displayed_total = new_total

        if est["sisa_kursi"] <= 0:
            self.btn_submit.configure(text="Stok Tiket Habis", state="disabled", fg_color=theme.ACCENT_DISABLED)
        elif not est["cukup_kursi"]:
            self.btn_submit.configure(text="Sisa Kursi Tidak Cukup", state="disabled", fg_color=theme.ACCENT_DISABLED)
        else:
            self.btn_submit.configure(text=" Konfirmasi & Terbitkan Tiket", state="normal", fg_color=theme.ACCENT_PRIMARY)

    def _clear_error(self, field: str):
        if field == "nama":
            self.entry_name.configure(border_color=theme.BORDER_DEFAULT)
            self.err_name.configure(text="")
        elif field == "email":
            self.entry_email.configure(border_color=theme.BORDER_DEFAULT)
            self.err_email.configure(text="")
        elif field == "jumlah":
            self.err_qty.configure(text="")

    def _on_data_updated(self):
        self._update_tier_cards()
        self._update_order_summary()

    def _handle_submit(self):
        """Menjalankan transaksi pemesanan dengan proteksi double-click & validasi animatif."""
        if self._is_submitting:
            return

        nama = self.entry_name.get().strip()
        email = self.entry_email.get().strip()

        has_error = False
        if not nama:
            pulse_error_border(self.entry_name)
            self.err_name.configure(text="Nama penonton tidak boleh kosong!")
            has_error = True

        if not email:
            pulse_error_border(self.entry_email)
            self.err_email.configure(text="Email penonton tidak boleh kosong!")
            has_error = True
        elif "@" not in email or "." not in email.split("@")[-1]:
            pulse_error_border(self.entry_email)
            self.err_email.configure(text="Format email tidak valid (harus mengandung @ dan domain)")
            has_error = True

        if has_error:
            return

        self._is_submitting = True
        self.btn_submit.configure(state="disabled", text="Menerbitkan E-Ticket...")

        try:
            result = self.controller.eksekusi_pemesanan(
                event_id=self.selected_event_id,
                tier=self.selected_tier,
                nama=nama,
                email=email,
                jumlah=self.ticket_quantity
            )

            if result["success"]:
                show_toast(
                    self.winfo_toplevel(),
                    f"Berhasil! {len(result['kode_tiket'])} E-Ticket diterbitkan.",
                    toast_type="success"
                )
                TicketModal(
                    self.winfo_toplevel(),
                    ticket_data=result["detail"],
                    on_order_again=self._reset_form
                )
                self._reset_form()
                if self.on_order_success:
                    self.on_order_success()
            else:
                field = result.get("field", "")
                err_msg = result.get("error", "Terjadi kesalahan")
                if field == "nama":
                    pulse_error_border(self.entry_name)
                    self.err_name.configure(text=err_msg)
                elif field == "email":
                    pulse_error_border(self.entry_email)
                    self.err_email.configure(text=err_msg)
                elif field in ("jumlah", "kursi"):
                    self.err_qty.configure(text=err_msg)
                    show_toast(self.winfo_toplevel(), err_msg, toast_type="danger")
                else:
                    show_toast(self.winfo_toplevel(), err_msg, toast_type="danger")
        finally:
            self._is_submitting = False
            self.btn_submit.configure(state="normal", text="Konfirmasi & Terbitkan Tiket")

    def _reset_form(self):
        self.entry_name.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_name.configure(border_color=theme.BORDER_DEFAULT)
        self.entry_email.configure(border_color=theme.BORDER_DEFAULT)
        self.err_name.configure(text="")
        self.err_email.configure(text="")
        self.err_qty.configure(text="")
        self.ticket_quantity = 1
        self.lbl_qty_value.configure(text="1")
        self._sync_qty_chips()
        self._update_order_summary()
