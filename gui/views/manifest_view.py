"""
Halaman Manifest & Laporan Penjualan v3.0 (gui/views/manifest_view.py)
Dashboard Box Office interaktif:
- 3 kartu KPI animatif (count-up + ikon vektor HighDPI + strip semantik).
- Panel Analitik Live (138 px): Grafik Okupansi Kursi per Konser (dapat diklik
  untuk filter tabel!) + Donut Gauge Proporsi Pendapatan VIP vs Reguler.
- Tabel Manifest berbasis Grid 100% sejajar dengan hover row highlight,
  sel penonton 2 baris, tombol E-Ticket 110 px bebas terpotong, & actionable empty state.
"""

import tkinter as tk
from typing import Callable, Dict, Any, List, Optional
import customtkinter as ctk

from gui import theme
from gui.controller import TicketController
from gui.components.kpi_card import KPICard
from gui.components.ticket_modal import TicketModal
from gui.components.visual_utils import get_icon
from gui.components.motion import ease_out_cubic, animate_color


class OccupancyChartCanvas(tk.Canvas):
    """Grafik batang horizontal animatif okupansi kursi per konser (klik untuk memfilter)."""

    CHART_H = 104

    def __init__(self, master, on_select_event_name: Callable[[str], None], **kwargs):
        super().__init__(
            master,
            height=self.CHART_H,
            bg=theme.BG_SURFACE,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            **kwargs
        )
        self.on_select_event_name = on_select_event_name
        self._stats: List[Dict[str, Any]] = []
        self._active_filter: str = "Semua Event"
        self._hovered_idx: int = -1
        self._anim_progress: float = 1.0
        self._after_id: Optional[str] = None
        self._cw: int = 500
        self._row_boxes: List[tuple] = []

        self.bind("<Configure>", self._on_resize)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<Destroy>", self._on_destroy)

    def set_data(self, events_stats: List[Dict[str, Any]], active_filter: str = "Semua Event", animate: bool = True):
        self._stats = events_stats
        self._active_filter = active_filter
        if animate and theme.is_motion_enabled():
            self._start_anim()
        else:
            self._anim_progress = 1.0
            self._draw()

    def _start_anim(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        steps = 12
        self._anim_progress = 0.0

        def _step(i: int):
            if not self.winfo_exists():
                return
            self._anim_progress = ease_out_cubic(i / float(steps))
            self._draw()
            if i < steps:
                self._after_id = self.after(20, _step, i + 1)
            else:
                self._after_id = None

        _step(1)

    def _on_resize(self, event):
        if event.width > 120 and abs(event.width - self._cw) > 3:
            self._cw = event.width
            self._draw()

    def _on_motion(self, event):
        hit = -1
        for idx, (x0, y0, x1, y1) in enumerate(self._row_boxes):
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                hit = idx
                break
        if hit != self._hovered_idx:
            self._hovered_idx = hit
            self._draw()

    def _on_leave(self, event=None):
        if self._hovered_idx != -1:
            self._hovered_idx = -1
            self._draw()

    def _on_click(self, event):
        for idx, (x0, y0, x1, y1) in enumerate(self._row_boxes):
            if x0 <= event.x <= x1 and y0 <= event.y <= y1 and idx < len(self._stats):
                name = self._stats[idx]["nama"]
                # Toggle filter jika konser yang sama diklik ulang
                next_filter = "Semua Event" if self._active_filter == name else name
                self.on_select_event_name(next_filter)
                return

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        self._row_boxes.clear()
        if not self._stats:
            return

        w = max(260, self._cw)
        ui_f, mono_f = theme.resolve_fonts()
        row_h = self.CHART_H / max(1, len(self._stats))

        for idx, st in enumerate(self._stats):
            y0 = int(idx * row_h) + 2
            y1 = int((idx + 1) * row_h) - 2
            self._row_boxes.append((0, y0, w, y1))

            pal = theme.get_genre_palette(st["genre"])
            accent = pal["glow"]
            is_selected = (self._active_filter == st["nama"])
            is_hover = (idx == self._hovered_idx)

            # Highlight baris saat hover atau sedang menjadi filter aktif
            if is_selected or is_hover:
                bg_hl = theme.BG_SURFACE_ELEVATED if is_selected else theme.BG_ROW_ALT
                out_hl = accent if is_selected else theme.BORDER_SUBTLE
                self.create_rectangle(2, y0, w - 2, y1, fill=bg_hl, outline=out_hl, width=1)

            name_txt = st["nama"]
            if len(name_txt) > 28:
                name_txt = name_txt[:26] + "…"

            # Label nama konser (kiri atas baris) & statistik angka (kanan atas baris)
            self.create_text(
                10, y0 + 10, text=name_txt, anchor="w",
                fill=theme.TEXT_PRIMARY if (is_selected or is_hover) else theme.TEXT_SECONDARY,
                font=(ui_f, 10, "bold" if is_selected else "normal")
            )

            pct_num = st["okupansi"] * 100.0
            stat_txt = f"{st['terjual']} / {st['kapasitas_awal']} terjual ({pct_num:.1f}%)"
            self.create_text(
                w - 10, y0 + 10, text=stat_txt, anchor="e",
                fill=accent if st["terjual"] > 0 else theme.TEXT_MUTED,
                font=(mono_f, 9, "bold")
            )

            # Bar latar (track) & bar isi (fill animatif)
            bar_x0, bar_x1 = 10, w - 10
            bar_y0, bar_y1 = y0 + 21, y0 + 28
            self.create_rectangle(bar_x0, bar_y0, bar_x1, bar_y1, fill=theme.BG_INPUT, outline="")

            fill_ratio = max(0.0, min(1.0, st["okupansi"])) * self._anim_progress
            if st["terjual"] > 0:
                fill_w = max(14, int((bar_x1 - bar_x0) * fill_ratio))
                self.create_rectangle(bar_x0, bar_y0, bar_x0 + fill_w, bar_y1, fill=accent, outline="")

    def _on_destroy(self, event=None):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass


class RevenueDonutCanvas(tk.Canvas):
    """Donut Gauge animatif membandingkan proporsi pendapatan & tiket VIP vs Reguler."""

    CHART_H = 104

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            height=self.CHART_H,
            bg=theme.BG_SURFACE,
            highlightthickness=0,
            bd=0,
            **kwargs
        )
        self._vip_rev = 0.0
        self._reg_rev = 0.0
        self._vip_cnt = 0
        self._reg_cnt = 0
        self._anim_p = 1.0
        self._after_id: Optional[str] = None
        self._cw = 300

        self.bind("<Configure>", self._on_resize)
        self.bind("<Destroy>", self._on_destroy)

    def set_data(self, vip_rev: float, reg_rev: float, vip_cnt: int, reg_cnt: int, animate: bool = True):
        self._vip_rev = vip_rev
        self._reg_rev = reg_rev
        self._vip_cnt = vip_cnt
        self._reg_cnt = reg_cnt
        if animate and theme.is_motion_enabled():
            self._start_anim()
        else:
            self._anim_p = 1.0
            self._draw()

    def _start_anim(self):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        steps = 12
        self._anim_p = 0.0

        def _step(i: int):
            if not self.winfo_exists():
                return
            self._anim_p = ease_out_cubic(i / float(steps))
            self._draw()
            if i < steps:
                self._after_id = self.after(20, _step, i + 1)
            else:
                self._after_id = None

        _step(1)

    def _on_resize(self, event):
        if event.width > 120 and abs(event.width - self._cw) > 3:
            self._cw = event.width
            self._draw()

    def _draw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        ui_f, mono_f = theme.resolve_fonts()

        total_rev = self._vip_rev + self._reg_rev
        total_cnt = self._vip_cnt + self._reg_cnt

        # Ring Donut di sisi kiri (diameter 84 px)
        cx, cy, r_out, r_in = 54, self.CHART_H // 2, 41, 27
        self.create_oval(cx - r_out, cy - r_out, cx + r_out, cy + r_out,
                         fill=theme.BG_INPUT, outline=theme.BORDER_SUBTLE, width=1)

        if total_rev > 0:
            vip_ratio = self._vip_rev / total_rev
            vip_ext = 359.8 * vip_ratio * self._anim_p
            reg_ext = 359.8 * (1.0 - vip_ratio) * self._anim_p

            if vip_ext > 0.5:
                self.create_arc(
                    cx - r_out, cy - r_out, cx + r_out, cy + r_out,
                    start=90, extent=-vip_ext,
                    fill=theme.STATUS_VIP, outline=""
                )
            if reg_ext > 0.5:
                self.create_arc(
                    cx - r_out, cy - r_out, cx + r_out, cy + r_out,
                    start=90 - vip_ext, extent=-reg_ext,
                    fill=theme.ACCENT_BRIGHT, outline=""
                )

        # Lubang tengah donut
        self.create_oval(cx - r_in, cy - r_in, cx + r_in, cy + r_in, fill=theme.BG_SURFACE, outline="")
        self.create_text(cx, cy - 5, text=f"{total_cnt}", fill=theme.TEXT_PRIMARY, font=(mono_f, 13, "bold"))
        self.create_text(cx, cy + 10, text="tiket", fill=theme.TEXT_MUTED, font=(ui_f, 8, "normal"))

        # Legenda Terstruktur di kanan donut (tidak hanya mengandalkan warna)
        lx = 116
        vip_pct = (self._vip_rev / total_rev * 100.0) if total_rev > 0 else 0.0
        reg_pct = (self._reg_rev / total_rev * 100.0) if total_rev > 0 else 0.0

        # Baris VIP
        self.create_oval(lx, 18, lx + 10, 28, fill=theme.STATUS_VIP, outline="")
        self.create_text(lx + 16, 23, text=f"VIP ({self._vip_cnt} tiket  •  {vip_pct:.0f}%)",
                         anchor="w", fill=theme.TEXT_PRIMARY, font=(ui_f, 10, "bold"))
        self.create_text(lx + 16, 40, text=f"Rp{self._vip_rev:,.0f}",
                         anchor="w", fill=theme.STATUS_VIP, font=(mono_f, 10, "bold"))

        # Baris Reguler
        self.create_oval(lx, 62, lx + 10, 72, fill=theme.ACCENT_BRIGHT, outline="")
        self.create_text(lx + 16, 67, text=f"Reguler ({self._reg_cnt} tiket  •  {reg_pct:.0f}%)",
                         anchor="w", fill=theme.TEXT_PRIMARY, font=(ui_f, 10, "bold"))
        self.create_text(lx + 16, 84, text=f"Rp{self._reg_rev:,.0f}",
                         anchor="w", fill=theme.ACCENT_TEXT_SOFT, font=(mono_f, 10, "bold"))

    def _on_destroy(self, event=None):
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass


class ManifestView(ctk.CTkFrame):
    """View laporan analitik dan manifest tiket terpadu v3.0."""

    def __init__(self, master, controller: TicketController,
                 on_go_order: Optional[Callable[[], None]] = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.controller = controller
        self.on_go_order = on_go_order
        self.filter_event = "Semua Event"
        self.search_keyword = ""

        # Cache ikon vektor HighDPI
        self._ico_search = get_icon("search", theme.TEXT_MUTED, 14)
        self._ico_users = get_icon("users", theme.ACCENT_TEXT_SOFT, 14)
        self._ico_refresh = get_icon("refresh", theme.TEXT_SECONDARY, 14)

        self.controller.add_listener(self.refresh_manifest)
        self._build_ui()

    @staticmethod
    def _configure_table_grid(frame: ctk.CTkFrame):
        """Konfigurasi grid kolom 100% identik antara header dan setiap baris data."""
        frame.grid_columnconfigure(0, weight=0, minsize=105)
        frame.grid_columnconfigure(1, weight=2, minsize=210)
        frame.grid_columnconfigure(2, weight=2, minsize=200)
        frame.grid_columnconfigure(3, weight=0, minsize=90)
        frame.grid_columnconfigure(4, weight=0, minsize=115)
        frame.grid_columnconfigure(5, weight=0, minsize=130)

    def _build_ui(self):
        # 1. Baris KPI Atas (3 Kartu Metrik Animatif dengan Ikon Vektor)
        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.pack(fill="x", padx=theme.SPACE_2XL, pady=(theme.SPACE_MD, theme.SPACE_SM))
        kpi_row.grid_columnconfigure(0, weight=1, uniform="kpi")
        kpi_row.grid_columnconfigure(1, weight=1, uniform="kpi")
        kpi_row.grid_columnconfigure(2, weight=1, uniform="kpi")

        self.kpi_sold = KPICard(
            kpi_row,
            title="Total Tiket Terjual",
            value="0 Tiket",
            subtext="dari 3 event",
            accent_color=theme.ACCENT_BRIGHT,
            accent_bg=theme.ACCENT_TINT,
            icon_name="ticket"
        )
        self.kpi_sold.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.kpi_revenue = KPICard(
            kpi_row,
            title="Total Pendapatan",
            value="Rp0",
            subtext="terkonfirmasi",
            accent_color=theme.STATUS_SUCCESS,
            accent_bg=theme.STATUS_SUCCESS_BG,
            icon_name="revenue"
        )
        self.kpi_revenue.grid(row=0, column=1, sticky="nsew", padx=4)

        self.kpi_capacity = KPICard(
            kpi_row,
            title="Sisa Kapasitas Aktif",
            value="0 Kursi",
            subtext="seluruh venue",
            accent_color=theme.STATUS_VIP,
            accent_bg=theme.STATUS_VIP_BG,
            icon_name="seat"
        )
        self.kpi_capacity.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        # 2. Panel Analitik Live (Okupansi per Konser + Donut VIP/Reguler)
        analytics_row = ctk.CTkFrame(self, fg_color="transparent")
        analytics_row.pack(fill="x", padx=theme.SPACE_2XL, pady=(theme.SPACE_XS, theme.SPACE_MD))
        analytics_row.grid_columnconfigure(0, weight=60, uniform="anl")
        analytics_row.grid_columnconfigure(1, weight=40, uniform="anl")

        # Kartu Kiri: Okupansi Kursi per Konser
        occ_card = ctk.CTkFrame(
            analytics_row,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        occ_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        occ_head = ctk.CTkFrame(occ_card, fg_color="transparent")
        occ_head.pack(fill="x", padx=14, pady=(10, 4))

        ctk.CTkLabel(
            occ_head,
            text="Okupansi Kursi per Konser",
            font=theme.get_font("label_ui"),
            text_color=theme.TEXT_PRIMARY
        ).pack(side="left")

        ctk.CTkLabel(
            occ_head,
            text="Klik konser untuk filter tabel",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED
        ).pack(side="right")

        self.occ_chart = OccupancyChartCanvas(occ_card, on_select_event_name=self._select_event_from_chart)
        self.occ_chart.pack(fill="x", padx=8, pady=(0, 8))

        # Kartu Kanan: Proporsi Pendapatan VIP vs Reguler
        rev_card = ctk.CTkFrame(
            analytics_row,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        rev_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        ctk.CTkLabel(
            rev_card,
            text="Proporsi Pendapatan Tier",
            font=theme.get_font("label_ui"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", padx=14, pady=(10, 4))

        self.rev_donut = RevenueDonutCanvas(rev_card)
        self.rev_donut.pack(fill="x", padx=8, pady=(0, 8))

        # 3. Toolbar Filter & Pencarian
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=theme.SPACE_2XL, pady=(0, theme.SPACE_SM))

        events = self.controller.get_all_events()
        event_options = ["Semua Event"] + [e.nama for e in events]

        self.combo_filter = ctk.CTkOptionMenu(
            toolbar,
            values=event_options,
            width=215,
            height=36,
            font=theme.get_font("body_default"),
            fg_color=theme.BG_INPUT,
            button_color=theme.BG_SURFACE_ELEVATED,
            button_hover_color=theme.BG_SURFACE_HOVER,
            dropdown_fg_color=theme.BG_SURFACE_ELEVATED,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            command=self._on_filter_changed
        )
        self.combo_filter.pack(side="left", padx=(0, 10))

        self.search_box = ctk.CTkFrame(
            toolbar,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_MD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            width=270,
            height=36
        )
        self.search_box.pack(side="left", padx=(0, 10))
        self.search_box.pack_propagate(False)

        ctk.CTkLabel(self.search_box, text="", image=self._ico_search, width=16).pack(side="left", padx=(10, 6))

        self.entry_search = ctk.CTkEntry(
            self.search_box,
            placeholder_text="Cari ID tiket, nama, atau email...",
            font=theme.get_font("body_default"),
            fg_color="transparent",
            border_width=0,
            text_color=theme.TEXT_PRIMARY,
            placeholder_text_color=theme.TEXT_MUTED
        )
        self.entry_search.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.entry_search.bind("<KeyRelease>", self._on_search_changed)
        self.entry_search.bind(
            "<FocusIn>",
            lambda e: animate_color(self.search_box, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 130)
        )
        self.entry_search.bind(
            "<FocusOut>",
            lambda e: animate_color(self.search_box, "border_color", theme.BORDER_FOCUS, theme.BORDER_DEFAULT, 130)
        )

        btn_refresh = ctk.CTkButton(
            toolbar,
            text=" Refresh",
            image=self._ico_refresh,
            compound="left",
            width=102,
            height=36,
            font=theme.get_font("label_sm"),
            fg_color=theme.BG_SURFACE,
            hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_SECONDARY,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            corner_radius=theme.RADIUS_MD,
            command=self.refresh_manifest
        )
        btn_refresh.pack(side="right")

        # Lencana Pembeli Unik (Ikon Vektor Users — Bebas Emoji)
        unique_pill = ctk.CTkFrame(toolbar, fg_color="transparent")
        unique_pill.pack(side="right", padx=(0, 14))
        ctk.CTkLabel(unique_pill, text="", image=self._ico_users, width=16).pack(side="left", padx=(0, 6))
        self.lbl_unique_buyers = ctk.CTkLabel(
            unique_pill,
            text="0 Pembeli Unik",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY
        )
        self.lbl_unique_buyers.pack(side="left")

        # 4. Kontainer Tabel Manifest
        table_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        table_card.pack(fill="both", expand=True, padx=theme.SPACE_2XL, pady=(0, theme.SPACE_LG))

        # A. Header Kolom Tabel
        self.header_frame = ctk.CTkFrame(
            table_card,
            height=38,
            fg_color=theme.BG_SIDEBAR,
            corner_radius=theme.RADIUS_MD
        )
        self.header_frame.pack(fill="x", padx=(10, 33), pady=(10, 4))
        self.header_frame.pack_propagate(False)
        self.header_frame.grid_rowconfigure(0, weight=1)
        self._configure_table_grid(self.header_frame)

        headers = [
            ("ID Tiket", 0, "w", (12, 6)),
            ("Penonton", 1, "w", 6),
            ("Event Konser", 2, "w", 6),
            ("Tier", 3, "center", 6),
            ("Total", 4, "e", 6),
            ("Aksi", 5, "center", (6, 12)),
        ]
        for name, col_idx, align, px in headers:
            ctk.CTkLabel(
                self.header_frame,
                text=name,
                font=theme.get_font("label_sm"),
                text_color=theme.TEXT_SECONDARY,
                anchor=align
            ).grid(row=0, column=col_idx, sticky="ew", padx=px)

        # B. Area Gulir Baris Data Tabel
        self.table_scroll = ctk.CTkScrollableFrame(
            table_card,
            fg_color="transparent",
            scrollbar_button_color=theme.SCROLLBAR_THUMB,
            scrollbar_button_hover_color=theme.SCROLLBAR_HOVER
        )
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.refresh_manifest()

    def on_view_activated(self):
        """Dipanggil saat tab Manifest dibuka agar grafik & KPI menganimasi ulang dengan segar."""
        self.refresh_manifest(animate_charts=True)

    def _select_event_from_chart(self, event_name: str):
        self.filter_event = event_name
        self.combo_filter.set(event_name)
        self.refresh_manifest(animate_charts=False)

    def _on_filter_changed(self, choice: str):
        self.filter_event = choice
        self.refresh_manifest(animate_charts=False)

    def _on_search_changed(self, event=None):
        self.search_keyword = self.entry_search.get().strip()
        self.refresh_manifest(animate_charts=False)

    def _sync_table_alignment(self):
        """Pastikan lebar header sejajar 100% dengan baris tabel & sembunyikan scrollbar kosong."""
        try:
            self.table_scroll.update_idletasks()
            top, bottom = self.table_scroll._parent_canvas.yview()
            if top <= 0.0 and bottom >= 0.995:
                self.table_scroll._scrollbar.grid_remove()
                self.header_frame.pack_configure(padx=(10, 18))
            else:
                self.table_scroll._scrollbar.grid()
                self.header_frame.pack_configure(padx=(10, 33))
        except Exception:
            pass

    def refresh_manifest(self, animate_charts: bool = True):
        """Memperbarui KPI, grafik analitik, dan baris tabel manifest."""
        kpi = self.controller.get_kpi_summary()
        anl = self.controller.get_analytics_summary()

        self.kpi_sold.update_numeric(
            kpi["total_terjual"],
            lambda v: f"{int(round(v))} Tiket",
            f"dari {kpi['total_event_aktif']} event",
            animate=animate_charts
        )
        self.kpi_revenue.update_numeric(
            kpi["total_pendapatan"],
            lambda v: f"Rp{v:,.0f}",
            "terkonfirmasi",
            animate=animate_charts
        )
        self.kpi_capacity.update_numeric(
            kpi["sisa_kapasitas"],
            lambda v: f"{int(round(v))} Kursi",
            "seluruh venue",
            animate=animate_charts
        )
        self.lbl_unique_buyers.configure(
            text=f"{kpi['total_pembeli_unik']} Pembeli Unik"
        )

        # Update Grafik Analitik Live
        self.occ_chart.set_data(anl["events"], active_filter=self.filter_event, animate=animate_charts)
        self.rev_donut.set_data(
            anl["vip_revenue"], anl["reg_revenue"],
            anl["vip_count"], anl["reg_count"],
            animate=animate_charts
        )

        # Bersihkan baris tabel lama
        for w in self.table_scroll.winfo_children():
            w.destroy()

        rows = self.controller.get_manifest_rows(
            event_filter=self.filter_event,
            search_keyword=self.search_keyword
        )

        if not rows:
            self._show_empty_table()
            self.after(40, self._sync_table_alignment)
            return

        # Render baris data dengan Zebra Striping & Interactive Row Hover
        for i, row in enumerate(rows):
            base_bg = theme.BG_SURFACE if (i % 2 == 0) else theme.BG_ROW_ALT

            row_frame = ctk.CTkFrame(
                self.table_scroll,
                height=56,
                fg_color=base_bg,
                corner_radius=theme.RADIUS_SM,
                cursor="hand2"
            )
            row_frame.pack(fill="x", pady=2)
            row_frame.pack_propagate(False)
            row_frame.grid_rowconfigure(0, weight=1)
            self._configure_table_grid(row_frame)

            # Kolom 0: ID Tiket
            lbl_id = ctk.CTkLabel(
                row_frame,
                text=row["kode"],
                font=theme.get_font("data_mono"),
                text_color=theme.ACCENT_TEXT_SOFT,
                anchor="w"
            )
            lbl_id.grid(row=0, column=0, sticky="ew", padx=(12, 6))

            # Kolom 1: Penonton (Stacked 2 Baris)
            penonton_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            penonton_frame.grid(row=0, column=1, sticky="w", padx=6)

            lbl_nama = ctk.CTkLabel(
                penonton_frame,
                text=row["nama"],
                font=theme.get_font("body_strong"),
                text_color=theme.TEXT_PRIMARY,
                anchor="w"
            )
            lbl_nama.pack(anchor="w")

            lbl_email = ctk.CTkLabel(
                penonton_frame,
                text=row["email"],
                font=theme.get_font("data_mono_sm"),
                text_color=theme.TEXT_MUTED,
                anchor="w"
            )
            lbl_email.pack(anchor="w")

            # Kolom 2: Event Konser
            ev_name = row["event"]
            if len(ev_name) > 28:
                ev_name = ev_name[:25] + "…"

            lbl_ev = ctk.CTkLabel(
                row_frame,
                text=ev_name,
                font=theme.get_font("body_default"),
                text_color=theme.TEXT_PRIMARY,
                anchor="w"
            )
            lbl_ev.grid(row=0, column=2, sticky="ew", padx=6)

            # Kolom 3: Tier Badge
            tier_box = ctk.CTkFrame(row_frame, fg_color="transparent")
            tier_box.grid(row=0, column=3, sticky="ns", padx=6)

            is_vip = (row["tier"].upper() == "VIP")
            tier_text = "VIP" if is_vip else "Reguler"
            tier_color = theme.STATUS_VIP if is_vip else theme.ACCENT_TEXT_SOFT
            tier_bg = theme.STATUS_VIP_BG if is_vip else theme.ACCENT_TINT

            lbl_tier = ctk.CTkLabel(
                tier_box,
                text=tier_text,
                font=theme.get_font("label_sm"),
                text_color=tier_color,
                fg_color=tier_bg,
                corner_radius=theme.RADIUS_PILL,
                width=76,
                height=26
            )
            lbl_tier.pack(expand=True)

            # Kolom 4: Total Harga (Rata Kanan, Monospace Bold)
            lbl_harga = ctk.CTkLabel(
                row_frame,
                text=f"Rp{row['harga']:,.0f}",
                font=theme.get_font("data_mono"),
                text_color=theme.TEXT_PRIMARY,
                anchor="e"
            )
            lbl_harga.grid(row=0, column=4, sticky="ew", padx=6)

            # Kolom 5: Tombol E-Ticket Terkunci 110 px
            action_box = ctk.CTkFrame(row_frame, fg_color="transparent")
            action_box.grid(row=0, column=5, sticky="ns", padx=(6, 12))

            btn_view = ctk.CTkButton(
                action_box,
                text="E-Ticket",
                font=theme.get_font("label_sm"),
                width=110,
                height=30,
                fg_color=theme.BG_SURFACE_ELEVATED,
                hover_color=theme.ACCENT_PRIMARY,
                text_color=theme.TEXT_PRIMARY,
                border_width=1,
                border_color=theme.BORDER_DEFAULT,
                corner_radius=theme.RADIUS_SM,
                command=lambda k=row["kode"]: self._view_ticket(k)
            )
            btn_view.pack(expand=True)

            # Row Hover Highlight & Click-to-View
            self._bind_row_interactions(row_frame, base_bg, row["kode"])

        self.after(40, self._sync_table_alignment)

    def _bind_row_interactions(self, row_frame: ctk.CTkFrame, base_bg: str, kode: str):
        def _enter(e):
            row_frame.configure(fg_color=theme.BG_SURFACE_HOVER)

        def _leave(e):
            try:
                px, py = row_frame.winfo_pointerxy()
                rx, ry = row_frame.winfo_rootx(), row_frame.winfo_rooty()
                if not (rx <= px <= rx + row_frame.winfo_width() and ry <= py <= ry + row_frame.winfo_height()):
                    row_frame.configure(fg_color=base_bg)
            except Exception:
                pass

        def _attach(widget):
            widget.bind("<Enter>", _enter, add="+")
            widget.bind("<Leave>", _leave, add="+")
            if not isinstance(widget, ctk.CTkButton):
                widget.bind("<Button-1>", lambda e, k=kode: self._view_ticket(k), add="+")
            for ch in widget.winfo_children():
                _attach(ch)

        _attach(row_frame)

    def _view_ticket(self, kode_tiket: str):
        detail = self.controller.cari_detail_tiket(kode_tiket)
        if detail:
            TicketModal(self.winfo_toplevel(), ticket_data=detail)

    def _show_empty_table(self):
        """Actionable empty state yang mengundang aksi langsung."""
        wrap = ctk.CTkFrame(self.table_scroll, fg_color="transparent")
        wrap.pack(pady=32)

        ctk.CTkLabel(
            wrap,
            text="Belum ada tiket pada manifest ini",
            font=theme.get_font("h3_card"),
            text_color=theme.TEXT_PRIMARY
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            wrap,
            text="Terbitkan tiket konser pertama melalui halaman Pemesanan Cepat atau ubah filter pencarian.",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            justify="center"
        ).pack(pady=(0, 14))

        if self.on_go_order:
            ctk.CTkButton(
                wrap,
                text="Buka Pemesanan Cepat",
                font=theme.get_font("label_sm"),
                height=34,
                fg_color=theme.ACCENT_PRIMARY,
                hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_ON_ACCENT,
                corner_radius=theme.RADIUS_MD,
                command=self.on_go_order
            ).pack()
