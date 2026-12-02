"""
Komponen Digital E-Ticket Pass Modal v3.0 (gui/components/ticket_modal.py)
Desain fisik Concert Boarding Pass yang hidup:
- Strip foil holografis animatif di tepi atas (rapi di dalam radius kartu, bebas menonjol!).
- Indikator status live berdenyut ("Siap Dipindai") + ikon vektor HighDPI.
- Garis potong sobekan tiket asli (perforated divider + cekungan setengah lingkaran).
- Grid detail pembeli 2 kolom (62% : 38%) bebas clipping email panjang.
- Fitur Salin Kode cepat + Ekspor PNG TrueType 600x920 px.
"""

import math
import os
import tkinter as tk
from tkinter import filedialog
from typing import Dict, Any, List, Optional, Callable
import customtkinter as ctk

try:
    import qrcode
    from PIL import Image
    HAS_QR_DEPS = True
except ImportError:
    HAS_QR_DEPS = False

from gui import theme
from gui.components.visual_utils import render_ticket_boarding_pass, get_icon
from gui.components.toast import show_toast
from gui.components.motion import LivePulseDot, hex_lerp


class HolographicFoilBar(tk.Canvas):
    """Strip foil keamanan tipis di puncak boarding pass dengan efek kilau holografis lembut."""

    def __init__(self, master, base_color: str, highlight_color: str, **kwargs):
        super().__init__(
            master,
            height=5,
            bg=theme.BG_SURFACE,
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self._base = base_color
        self._hl = highlight_color
        self._phase = 0.0
        self._after_id: Optional[str] = None
        self._cw = 380

        self.bind("<Configure>", self._on_resize)
        self.bind("<Destroy>", self._on_destroy)
        theme.add_motion_listener(self._on_motion_changed)
        self._draw()
        if theme.is_motion_enabled():
            self._schedule()

    def _on_resize(self, event):
        if event.width > 40:
            self._cw = event.width
            self._draw()

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = max(80, self._cw)
        # Gambar 24 segmen kecil agar membentuk kilau cahaya bergerak mulus
        segs = 24
        seg_w = w / float(segs)
        center = (0.5 + 0.5 * math.sin(self._phase)) if theme.is_motion_enabled() else 0.35

        for i in range(segs):
            pos = i / float(segs - 1)
            dist = abs(pos - center)
            glow = max(0.0, 1.0 - dist * 4.2)
            col = hex_lerp(self._base, self._hl, glow)
            self.create_rectangle(i * seg_w, 0, (i + 1) * seg_w + 1, 5, fill=col, outline="")

    def _schedule(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        if self.winfo_exists() and theme.is_motion_enabled():
            self._after_id = self.after(60, self._tick)

    def _tick(self):
        self._after_id = None
        if not self.winfo_exists():
            return
        self._phase += 0.14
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


class TicketModal(ctk.CTkToplevel):
    """Jendela pop-up Boarding Pass E-Ticket Digital (456 x 668 px)."""

    def __init__(self, master, ticket_data: Dict[str, Any],
                 on_order_again: Optional[Callable[[], None]] = None, **kwargs):
        super().__init__(master, **kwargs)

        self.ticket_data = ticket_data
        self.on_order_again = on_order_again

        raw_kode = ticket_data.get("kode_list") or ticket_data.get("kode")
        if isinstance(raw_kode, list):
            self.kode_list: List[str] = raw_kode
        elif isinstance(raw_kode, str):
            self.kode_list = [raw_kode]
        else:
            self.kode_list = ["TKT-0000"]

        self.current_index = 0
        self._qr_image_tk = None
        self._raw_qr_pil = None

        # Ikon vektor HighDPI
        self._ico_close = get_icon("close", theme.TEXT_MUTED, 14)
        self._ico_dl = get_icon("download", theme.ACCENT_TEXT_SOFT, 14)
        self._ico_copy = get_icon("copy", theme.TEXT_SECONDARY, 13)
        self._ico_prev = get_icon("chevron_left", theme.TEXT_PRIMARY, 13)
        self._ico_next = get_icon("chevron_right", theme.TEXT_PRIMARY, 13)

        modal_w = 456
        modal_h = 696 if len(self.kode_list) > 1 else 660

        self.title("KARTU — Digital E-Ticket Pass")
        self.geometry(f"{modal_w}x{modal_h}")
        self.resizable(False, False)
        self.configure(fg_color=theme.BG_CANVAS)

        self.transient(master)
        self.grab_set()

        self.update_idletasks()
        try:
            m_x = master.winfo_rootx()
            m_y = master.winfo_rooty()
            m_w = master.winfo_width()
            m_h = master.winfo_height()
            x = m_x + (m_w - modal_w) // 2
            y = m_y + (m_h - modal_h) // 2
            self.geometry(f"{modal_w}x{modal_h}+{max(0, x)}+{max(0, y)}")
        except Exception:
            pass

        self._build_ui()
        self.bind("<Escape>", lambda e: self.destroy())

    def _build_ui(self):
        tier = str(self.ticket_data.get("tier") or self.ticket_data.get("jenis", "Reguler")).upper()
        is_vip = (tier == "VIP")
        tier_color = theme.STATUS_VIP if is_vip else theme.ACCENT_BRIGHT
        tier_hl = "#FFF2B2" if is_vip else "#FFD1DC"
        tier_bg = theme.STATUS_VIP_BG if is_vip else theme.ACCENT_TINT

        # Kartu Utama Boarding Pass
        self.card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_MODAL,
            border_width=1,
            border_color=theme.BORDER_VIP_ACTIVE if is_vip else theme.BORDER_DEFAULT
        )
        self.card.pack(fill="both", expand=True, padx=16, pady=16)

        # 1. Strip Foil Holografis Animatif (tertanam rapi DI DALAM padding lengkung kartu!)
        self.foil_bar = HolographicFoilBar(
            self.card,
            base_color=tier_color,
            highlight_color=tier_hl
        )
        self.foil_bar.pack(fill="x", padx=18, pady=(12, 8))

        # 2. Baris Status Live & Tombol Tutup
        top_bar = ctk.CTkFrame(self.card, fg_color="transparent")
        top_bar.pack(fill="x", padx=18, pady=(0, 6))

        status_pill = ctk.CTkFrame(
            top_bar,
            fg_color=theme.STATUS_SUCCESS_BG,
            corner_radius=theme.RADIUS_PILL
        )
        status_pill.pack(side="left")

        LivePulseDot(
            status_pill,
            bg_color=theme.STATUS_SUCCESS_BG,
            dot_color=theme.STATUS_SUCCESS,
            size=12
        ).pack(side="left", padx=(10, 4), pady=5)

        ctk.CTkLabel(
            status_pill,
            text="E-Ticket Resmi  •  Siap Dipindai",
            font=theme.get_font("label_sm"),
            text_color=theme.STATUS_SUCCESS
        ).pack(side="left", padx=(0, 12), pady=3)

        ctk.CTkButton(
            top_bar,
            text="",
            image=self._ico_close,
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=theme.BG_SURFACE_HOVER,
            corner_radius=14,
            command=self.destroy
        ).pack(side="right")

        # 3. Info Header Konser (Editorial Display Font)
        event_name = self.ticket_data.get("nama_event") or self.ticket_data.get("event", "Konser Musik")
        tanggal = self.ticket_data.get("tanggal", "12 Des 2026")
        venue = self.ticket_data.get("venue", "Main Hall")
        zona = self.ticket_data.get("zona", "Zona Utama")

        ctk.CTkLabel(
            self.card,
            text=event_name,
            font=theme.get_font("h2_section"),
            text_color=theme.TEXT_PRIMARY,
            anchor="center",
            wraplength=370
        ).pack(fill="x", padx=18, pady=(4, 2))

        ctk.CTkLabel(
            self.card,
            text=f"{tanggal}  •  {venue} ({zona})",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY,
            anchor="center"
        ).pack(fill="x", padx=18, pady=(0, 8))

        ctk.CTkLabel(
            self.card,
            text=f"Tier {tier}",
            font=theme.get_font("label_sm"),
            text_color=tier_color,
            fg_color=tier_bg,
            corner_radius=theme.RADIUS_PILL,
            padx=14,
            pady=3
        ).pack(pady=(0, 6))

        # 4. Garis Potong Berlubang Asli (Ticket Stub Perforation)
        self.perf_canvas = tk.Canvas(
            self.card,
            height=22,
            bg=theme.BG_SURFACE,
            highlightthickness=0,
            bd=0
        )
        self.perf_canvas.pack(fill="x", padx=0, pady=(2, 6))
        self.perf_canvas.bind("<Configure>", self._draw_perforations)

        # 5. Kotak Pembungkus QR Code (Putih Kontras 100% Optimal)
        self.qr_box = ctk.CTkFrame(
            self.card,
            width=168,
            height=168,
            fg_color=theme.BG_QR_FRAME,
            corner_radius=theme.RADIUS_LG
        )
        self.qr_box.pack(pady=(0, 8))
        self.qr_box.pack_propagate(False)

        self.lbl_qr = ctk.CTkLabel(self.qr_box, text="")
        self.lbl_qr.pack(expand=True, fill="both", padx=8, pady=8)

        # 6. Baris Kode Unik Tiket + Tombol Salin Cepat
        code_row = ctk.CTkFrame(self.card, fg_color="transparent")
        code_row.pack(pady=(0, 6))

        self.lbl_kode = ctk.CTkLabel(
            code_row,
            text="",
            font=theme.get_font("price_total"),
            text_color=theme.TEXT_PRIMARY
        )
        self.lbl_kode.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            code_row,
            text="",
            image=self._ico_copy,
            width=28,
            height=28,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            corner_radius=theme.RADIUS_SM,
            command=self._copy_code
        ).pack(side="left")

        # Navigasi Multi-Tiket (hanya tampil jika lebih dari 1 tiket!)
        if len(self.kode_list) > 1:
            self.nav_frame = ctk.CTkFrame(self.card, fg_color="transparent", height=28)
            self.nav_frame.pack(fill="x", padx=24, pady=(0, 8))

            self.btn_prev = ctk.CTkButton(
                self.nav_frame,
                text="",
                image=self._ico_prev,
                width=30,
                height=26,
                fg_color=theme.BG_SURFACE_ELEVATED,
                hover_color=theme.BG_SURFACE_HOVER,
                corner_radius=theme.RADIUS_SM,
                command=self._prev_ticket
            )
            self.btn_prev.pack(side="left")

            self.lbl_page = ctk.CTkLabel(
                self.nav_frame,
                text="",
                font=theme.get_font("data_mono_sm"),
                text_color=theme.TEXT_SECONDARY
            )
            self.lbl_page.pack(side="left", expand=True)

            self.btn_next = ctk.CTkButton(
                self.nav_frame,
                text="",
                image=self._ico_next,
                width=30,
                height=26,
                fg_color=theme.BG_SURFACE_ELEVATED,
                hover_color=theme.BG_SURFACE_HOVER,
                corner_radius=theme.RADIUS_SM,
                command=self._next_ticket
            )
            self.btn_next.pack(side="right")
        else:
            self.nav_frame = None

        # 7. Rincian Penonton Terstruktur (Grid 2 Kolom: 62% Kiri : 38% Kanan)
        detail_box = ctk.CTkFrame(
            self.card,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_MD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE
        )
        detail_box.pack(fill="x", padx=18, pady=(0, 12))
        detail_box.grid_columnconfigure(0, weight=62)
        detail_box.grid_columnconfigure(1, weight=38)

        nama_user = self.ticket_data.get("nama_pembeli") or self.ticket_data.get("nama", "Penonton")
        email_user = self.ticket_data.get("email_pembeli") or self.ticket_data.get("email", "-")
        harga_user = float(self.ticket_data.get("harga", self.ticket_data.get("harga_satuan", 0.0)))

        # Kolom 1 (Kiri ~62%: Nama & Email penuh)
        col1 = ctk.CTkFrame(detail_box, fg_color="transparent")
        col1.grid(row=0, column=0, sticky="nsew", padx=(14, 6), pady=10)

        ctk.CTkLabel(
            col1, text="Pemegang Tiket",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x")
        ctk.CTkLabel(
            col1, text=nama_user,
            font=theme.get_font("body_strong"), text_color=theme.TEXT_PRIMARY,
            anchor="w", wraplength=220
        ).pack(fill="x", pady=(1, 6))

        ctk.CTkLabel(
            col1, text="Email Pengiriman",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x")
        ctk.CTkLabel(
            col1, text=email_user,
            font=theme.get_font("data_mono_sm"), text_color=theme.TEXT_SECONDARY,
            anchor="w", wraplength=230
        ).pack(fill="x", pady=(1, 0))

        # Kolom 2 (Kanan ~38%: Zona & Harga)
        col2 = ctk.CTkFrame(detail_box, fg_color="transparent")
        col2.grid(row=0, column=1, sticky="nsew", padx=(6, 14), pady=10)

        ctk.CTkLabel(
            col2, text="Zona & Tier",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x")
        ctk.CTkLabel(
            col2, text=f"{zona} • {tier}",
            font=theme.get_font("body_strong"), text_color=tier_color,
            anchor="w", wraplength=140
        ).pack(fill="x", pady=(1, 6))

        ctk.CTkLabel(
            col2, text="Harga Satuan",
            font=theme.get_font("caption_error"), text_color=theme.TEXT_MUTED, anchor="w"
        ).pack(fill="x")
        ctk.CTkLabel(
            col2, text=f"Rp{harga_user:,.0f}",
            font=theme.get_font("data_mono"), text_color=theme.TEXT_PRIMARY, anchor="w"
        ).pack(fill="x", pady=(1, 0))

        # 8. Tombol Aksi Footer (di-anchor side="bottom" agar 100% utuh tidak pernah terpotong!)
        footer = ctk.CTkFrame(self.card, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=18, pady=(0, 16))

        ctk.CTkButton(
            footer,
            text="Tutup",
            font=theme.get_font("label_sm"),
            fg_color=theme.BG_SURFACE_ELEVATED,
            hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_SECONDARY,
            height=38,
            corner_radius=theme.RADIUS_MD,
            command=self.destroy
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))

        ctk.CTkButton(
            footer,
            text=" Unduh PNG",
            image=self._ico_dl,
            compound="left",
            font=theme.get_font("label_sm"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.ACCENT_TEXT_SOFT,
            height=38,
            corner_radius=theme.RADIUS_MD,
            command=self._export_png
        ).pack(side="left", fill="x", expand=True, padx=5)

        ctk.CTkButton(
            footer,
            text="Pesan Lagi",
            font=theme.get_font("label_sm"),
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_HOVER,
            text_color=theme.TEXT_ON_ACCENT,
            height=38,
            corner_radius=theme.RADIUS_MD,
            command=self._handle_order_again
        ).pack(side="left", fill="x", expand=True, padx=(5, 0))

        self._render_current_ticket()

    def _draw_perforations(self, event=None):
        w = self.perf_canvas.winfo_width()
        h = self.perf_canvas.winfo_height()
        if w < 50:
            return
        self.perf_canvas.delete("all")
        mid_y = h // 2
        r = 10

        self.perf_canvas.create_oval(-r, mid_y - r, r, mid_y + r, fill=theme.BG_CANVAS, outline=theme.BORDER_DEFAULT)
        self.perf_canvas.create_oval(w - r, mid_y - r, w + r, mid_y + r, fill=theme.BG_CANVAS, outline=theme.BORDER_DEFAULT)
        self.perf_canvas.create_line(r + 8, mid_y, w - r - 8, mid_y, fill=theme.BORDER_DEFAULT, dash=(6, 4), width=1)

    def _render_current_ticket(self):
        if not self.kode_list:
            return
        kode = self.kode_list[self.current_index]
        self.lbl_kode.configure(text=kode)

        if self.nav_frame:
            total = len(self.kode_list)
            self.lbl_page.configure(text=f"Tiket {self.current_index + 1} dari {total}")
            self.btn_prev.configure(state="normal" if self.current_index > 0 else "disabled")
            self.btn_next.configure(state="normal" if self.current_index < total - 1 else "disabled")

        self._generate_qr_code(kode)

    def _generate_qr_code(self, data_str: str):
        if HAS_QR_DEPS:
            try:
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_M,
                    box_size=8,
                    border=0
                )
                qr.add_data(data_str)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
                img = img.resize((152, 152), Image.Resampling.NEAREST)

                self._raw_qr_pil = img
                self._qr_image_tk = ctk.CTkImage(light_image=img, dark_image=img, size=(152, 152))
                self.lbl_qr.configure(image=self._qr_image_tk, text="")
                return
            except Exception as e:
                print(f"[TicketModal] QR Code error: {e}")

        self._raw_qr_pil = None
        self.lbl_qr.configure(
            image="",
            text=f"KARTU PASS\n{data_str}\n[VERIFIED]",
            font=theme.get_font("data_mono"),
            text_color="#000000"
        )

    def _copy_code(self):
        if not self.kode_list:
            return
        kode = self.kode_list[self.current_index]
        try:
            self.clipboard_clear()
            self.clipboard_append(kode)
            show_toast(self.master, f"Kode {kode} berhasil disalin ke clipboard.", toast_type="success")
        except Exception:
            pass

    def _export_png(self):
        if not self.kode_list:
            return
        cur_kode = self.kode_list[self.current_index]
        default_filename = f"E-Ticket_{cur_kode}.png"

        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Simpan E-Ticket sebagai Gambar PNG",
            defaultextension=".png",
            initialfile=default_filename,
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")]
        )
        if not filepath:
            return

        try:
            data_to_export = dict(self.ticket_data)
            data_to_export["kode"] = cur_kode
            im = render_ticket_boarding_pass(data_to_export, self._raw_qr_pil)
            im.save(filepath, "PNG")
            show_toast(
                self.master,
                f"E-Ticket disimpan ke {os.path.basename(filepath)}",
                toast_type="success"
            )
        except Exception as e:
            show_toast(self.master, f"Gagal mengekspor E-Ticket: {e}", toast_type="danger")

    def _prev_ticket(self):
        if self.current_index > 0:
            self.current_index -= 1
            self._render_current_ticket()

    def _next_ticket(self):
        if self.current_index < len(self.kode_list) - 1:
            self.current_index += 1
            self._render_current_ticket()

    def _handle_order_again(self):
        self.destroy()
        if self.on_order_again:
            self.on_order_again()
