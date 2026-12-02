"""
Halaman Katalog Konser v3.0 (gui/views/katalog_view.py)
Menampilkan:
1. Interactive Headliner Spotlight Hero Banner (carousel 3 konser, countdown live,
   sorot lampu panggung prosedural, & tombol cepat Pesan Sekarang).
2. Toolbar pencarian dengan ikon vektor HighDPI & chip filter genre responsif.
3. Grid kartu konser editorial (3 kolom di 1280 px, 2 kolom di 1024 px) dengan
   auto-hide scrollbar saat konten muat penuh.
"""

from datetime import datetime
import math
import tkinter as tk
from typing import Callable, List, Optional
from PIL import ImageTk
import customtkinter as ctk

from gui import theme
from gui.controller import TicketController, EventItem
from gui.components.event_card import EventCard
from gui.components.visual_utils import create_hero_banner, get_icon
from gui.components.motion import animate_color, draw_rounded_rect


class HeadlinerHero(ctk.CTkFrame):
    """
    Banner Hero Headliner Interaktif di puncak Katalog Konser.
    Menggunakan Canvas murni untuk teks ber-transparansi & kontrol tombol bebas artefak kotak,
    dilengkapi live countdown timer, carousel controls, dan pause-on-hover.
    """

    HERO_HEIGHT = 180

    def __init__(self, master, controller: TicketController,
                 on_select_event: Callable[[str], None], **kwargs):
        super().__init__(
            master,
            height=self.HERO_HEIGHT,
            fg_color=theme.BG_CANVAS,
            corner_radius=theme.RADIUS_CARD,
            **kwargs
        )
        self.pack_propagate(False)

        self.controller = controller
        self.on_select_event = on_select_event
        self._events: List[EventItem] = self.controller.get_all_events()
        self._index: int = 0
        self._hovered: bool = False
        self._hover_ctrl: Optional[str] = None
        self._cur_w: int = 960
        self._hero_photo: Optional[ImageTk.PhotoImage] = None
        self._hero_ctk_ref = None
        self._tick_after_id: Optional[str] = None
        self._cycle_after_id: Optional[str] = None
        self._wave_phase: float = 0.0

        self._bbox_cta = (0, 0, 0, 0)
        self._bbox_prev = (0, 0, 0, 0)
        self._bbox_next = (0, 0, 0, 0)

        self.canvas = tk.Canvas(
            self,
            height=self.HERO_HEIGHT,
            bg=theme.BG_CANVAS,
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Motion>", self._on_canvas_motion)
        self.canvas.bind("<Enter>", self._on_enter)
        self.canvas.bind("<Leave>", self._on_leave)
        self.bind("<Destroy>", self._on_destroy)
        theme.add_motion_listener(self._on_motion_changed)

        self._render_canvas()
        self._schedule_tick()
        self._schedule_cycle()

    def refresh_data(self):
        self._events = self.controller.get_all_events()
        if self._events:
            self._index %= len(self._events)
        self._render_canvas()

    def _current_event(self) -> Optional[EventItem]:
        if not self._events:
            return None
        return self._events[self._index % len(self._events)]

    def _book_featured(self):
        ev = self._current_event()
        if ev and not ev.is_sold_out:
            self.on_select_event(ev.id)

    def _prev_slide(self):
        if not self._events:
            return
        self._index = (self._index - 1) % len(self._events)
        self._render_canvas()
        self._schedule_cycle()

    def _next_slide(self):
        if not self._events:
            return
        self._index = (self._index + 1) % len(self._events)
        self._render_canvas()
        self._schedule_cycle()

    def _on_resize(self, event):
        if event.width > 200 and abs(event.width - self._cur_w) > 4:
            self._cur_w = event.width
            self._render_canvas()

    def _hit_ctrl(self, x: int, y: int) -> Optional[str]:
        for name, (x0, y0, x1, y1) in (
            ("cta", self._bbox_cta),
            ("prev", self._bbox_prev),
            ("next", self._bbox_next),
        ):
            if x0 <= x <= x1 and y0 <= y <= y1:
                return name
        if self._events:
            dot_y = self.HERO_HEIGHT - 20
            if abs(y - dot_y) <= 12 and 20 <= x <= 140:
                return "dots"
        return None

    def _on_canvas_motion(self, event):
        hit = self._hit_ctrl(event.x, event.y)
        self.canvas.configure(cursor="hand2" if hit else "")
        if hit != self._hover_ctrl:
            self._hover_ctrl = hit
            self._draw_hero_buttons()

    def _on_canvas_click(self, event):
        hit = self._hit_ctrl(event.x, event.y)
        if hit == "cta":
            self._book_featured()
            return
        if hit == "prev":
            self._prev_slide()
            return
        if hit == "next":
            self._next_slide()
            return
        # Cek klik indikator titik carousel di kiri bawah
        if not self._events:
            return
        dot_y = self.HERO_HEIGHT - 20
        if abs(event.y - dot_y) <= 14:
            x = 26
            for idx in range(len(self._events)):
                w_pill = 26 if idx == self._index else 10
                if x - 4 <= event.x <= x + w_pill + 4:
                    self._index = idx
                    self._render_canvas()
                    self._schedule_cycle()
                    return
                x += w_pill + 8

    def _on_enter(self, event=None):
        self._hovered = True

    def _on_leave(self, event=None):
        self._hovered = False
        if self._hover_ctrl is not None:
            self._hover_ctrl = None
            self.canvas.configure(cursor="")
            self._draw_hero_buttons()

    def _compute_countdown(self, target_iso: str):
        try:
            target = datetime.strptime(target_iso, "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = max(0, int((target - now).total_seconds()))
        except Exception:
            diff = 86400 * 14
        days = diff // 86400
        rem = diff % 86400
        hours = rem // 3600
        rem %= 3600
        mins = rem // 60
        secs = rem % 60
        return days, hours, mins, secs

    def _draw_rounded_rect(self, x0, y0, x1, y1, r, fill, outline="", width=1, tags=None):
        return draw_rounded_rect(self.canvas, x0, y0, x1, y1, r, fill=fill, outline=outline, width=width, tags=tags)

    def _draw_hero_buttons(self):
        """Menggambar tombol CTA & panah carousel murni di atas Canvas (nol artefak kotak)."""
        self.canvas.delete("hero_btn")
        ev = self._current_event()
        if not ev:
            return
        w = max(480, self._cur_w)
        h = self.HERO_HEIGHT
        ui_f, _ = theme.resolve_fonts()

        # Panah Prev & Next (kanan atas)
        r_btn = 15
        ny = 30
        nx_next = w - 38
        nx_prev = w - 76
        self._bbox_prev = (nx_prev - r_btn, ny - r_btn, nx_prev + r_btn, ny + r_btn)
        self._bbox_next = (nx_next - r_btn, ny - r_btn, nx_next + r_btn, ny + r_btn)

        for key, cx in (("prev", nx_prev), ("next", nx_next)):
            hov = (self._hover_ctrl == key)
            bg = theme.BG_SURFACE_HOVER if hov else "#191624"
            bd = theme.TEXT_SECONDARY if hov else theme.BORDER_DEFAULT
            self.canvas.create_oval(
                cx - r_btn, ny - r_btn, cx + r_btn, ny + r_btn,
                fill=bg, outline=bd, width=1, tags="hero_btn"
            )
            if key == "prev":
                self.canvas.create_line(cx + 3, ny - 5, cx - 3, ny, cx + 3, ny + 5,
                                        fill=theme.TEXT_PRIMARY, width=1.8, tags="hero_btn")
            else:
                self.canvas.create_line(cx - 3, ny - 5, cx + 3, ny, cx - 3, ny + 5,
                                        fill=theme.TEXT_PRIMARY, width=1.8, tags="hero_btn")

        # Tombol CTA "Pesan Sekarang" (kanan bawah)
        cta_w, cta_h = 148, 38
        cx1 = w - 24
        cy1 = h - 16
        cx0 = cx1 - cta_w
        cy0 = cy1 - cta_h
        self._bbox_cta = (cx0, cy0, cx1, cy1)

        if ev.is_sold_out:
            cta_bg = theme.ACCENT_DISABLED
            cta_txt = "Tiket Habis"
        else:
            cta_bg = theme.ACCENT_HOVER if self._hover_ctrl == "cta" else theme.ACCENT_PRIMARY
            cta_txt = "Pesan Sekarang"

        self._draw_rounded_rect(cx0, cy0, cx1, cy1, 9, fill=cta_bg, outline="", tags="hero_btn")
        self.canvas.create_text(
            (cx0 + cx1) / 2, (cy0 + cy1) / 2,
            text=cta_txt, fill=theme.TEXT_ON_ACCENT,
            font=(ui_f, 11, "bold"), tags="hero_btn"
        )

    def _render_canvas(self):
        if not self.winfo_exists():
            return
        ev = self._current_event()
        if not ev:
            return

        w = max(480, self._cur_w)
        h = self.HERO_HEIGHT
        pal = theme.get_genre_palette(ev.genre)
        glow = pal["glow"]

        # 1. Backdrop Poster Hero Prosedural
        ctk_hero = create_hero_banner(ev.genre, width=w, height=h, radius=14)
        self._hero_ctk_ref = ctk_hero
        pil_img = ctk_hero._dark_image.resize((w, h))
        self._hero_photo = ImageTk.PhotoImage(pil_img)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self._hero_photo)
        self._draw_rounded_rect(1, 1, w - 1, h - 1, 14, fill="", outline=theme.BORDER_DEFAULT, width=1)

        ui_f, mono_f = theme.resolve_fonts()
        disp_f = theme.resolve_display_font()

        # 2. Pill Tag Atas Kiri
        tag_text = f"Sorotan Utama   •   {ev.genre}"
        self._draw_rounded_rect(26, 16, 250, 40, 12, fill="#12101A", outline=glow, width=1)
        self.canvas.create_oval(36, 24, 44, 32, fill=glow, outline="")
        self.canvas.create_text(
            52, 28, text=tag_text, anchor="w",
            fill=pal["badge_text"], font=(ui_f, 10, "bold")
        )

        # 3. Judul Editorial Konser (Responsif di 1024px & 1280px)
        is_compact = (w < 820)
        title_sz = 19 if is_compact else 23
        self.canvas.create_text(
            26, 63, text=ev.nama, anchor="w",
            fill=theme.TEXT_PRIMARY, font=(disp_f, title_sz, "bold")
        )

        # 4. Tagline Konser (dibatasi agar tidak menabrak panel countdown kanan)
        box_w, box_h, gap = 50, 46, 8
        total_cd_w = 4 * box_w + 3 * gap
        cd_x0 = w - 24 - total_cd_w
        max_left_w = max(240, cd_x0 - 44)

        self.canvas.create_text(
            26, 95, text=ev.tagline, anchor="w",
            fill=theme.TEXT_SECONDARY, font=(ui_f, 10 if is_compact else 11, "normal"),
            width=max_left_w
        )

        # 5. Metadata Jadwal & Harga Mulai (ringkas di lebar sempit agar tidak tumpang tindih CTA)
        if is_compact:
            meta_str = f"{ev.tanggal}  •  {ev.venue}  •  Rp{ev.harga_mulai:,.0f}"
        else:
            meta_str = f"{ev.tanggal}  •  {ev.waktu}  •  {ev.venue}   |   Mulai Rp{ev.harga_mulai:,.0f}"
        self.canvas.create_text(
            26, 130, text=meta_str, anchor="w",
            fill=theme.TEXT_PRIMARY, font=(mono_f, 9 if is_compact else 10, "bold")
        )

        # 6. Indikator Carousel Interaktif (Kiri Bawah)
        dot_x = 26
        dot_y = h - 20
        for idx in range(len(self._events)):
            is_cur = (idx == self._index)
            pw = 26 if is_cur else 9
            col = glow if is_cur else theme.BORDER_DEFAULT
            self._draw_rounded_rect(dot_x, dot_y - 4, dot_x + pw, dot_y + 4, 4, fill=col)
            dot_x += pw + 8

        self.canvas.create_text(
            dot_x + 8, dot_y,
            text=f"{ev.sisa_kapasitas_total} kursi tersisa",
            anchor="w",
            fill=theme.STATUS_SUCCESS if ev.sisa_kapasitas_total > 15 else theme.STATUS_VIP,
            font=(mono_f, 10, "bold")
        )

        # 7. Panel Countdown Live di Kanan Tengah
        days, hours, mins, secs = self._compute_countdown(ev.target_iso)
        cd_items = [(f"{days:02d}", "HARI"), (f"{hours:02d}", "JAM"), (f"{mins:02d}", "MNT"), (f"{secs:02d}", "DTK")]
        box_w, box_h, gap = 50, 46, 8
        total_cd_w = len(cd_items) * box_w + (len(cd_items) - 1) * gap
        cd_x0 = w - 24 - total_cd_w
        cd_y0 = 58

        self.canvas.create_text(
            cd_x0, cd_y0 - 11, text="Menuju pertunjukan", anchor="w",
            fill=theme.TEXT_SECONDARY, font=(ui_f, 10, "bold")
        )

        for i, (val, lbl) in enumerate(cd_items):
            bx = cd_x0 + i * (box_w + gap)
            self._draw_rounded_rect(bx, cd_y0, bx + box_w, cd_y0 + box_h, 8, fill="#110F18", outline=theme.BORDER_DEFAULT, width=1)
            self.canvas.create_text(
                bx + box_w // 2, cd_y0 + 17,
                text=val, fill=theme.TEXT_PRIMARY, font=(mono_f, 14, "bold"), tags="cd_val"
            )
            self.canvas.create_text(
                bx + box_w // 2, cd_y0 + 35,
                text=lbl, fill=theme.TEXT_MUTED, font=(ui_f, 8, "bold")
            )

        # 8. Mini Spektrum Gelombang Panggung & Tombol Interaktif Murni Canvas
        self._draw_stage_wave(cd_x0, h - 19, 62, 18, glow)
        self._draw_hero_buttons()

    def _draw_stage_wave(self, x0: int, base_y: int, width: int, max_h: int, color: str):
        self.canvas.delete("stage_wave")
        bars = 10
        bw = 4
        gap = 3
        for i in range(bars):
            if theme.is_motion_enabled():
                amp = 0.25 + 0.72 * (0.5 + 0.5 * math.sin(self._wave_phase + i * 0.65))
            else:
                amp = [0.35, 0.70, 0.50, 0.90, 0.60, 0.80, 0.45, 0.75, 0.55, 0.35][i]
            bh = max(4, int(max_h * amp))
            bx = x0 + i * (bw + gap)
            self.canvas.create_rectangle(
                bx, base_y - bh, bx + bw, base_y,
                fill=color if i % 3 != 0 else theme.STATUS_VIP,
                outline="",
                tags="stage_wave"
            )

    def _schedule_tick(self):
        if self._tick_after_id:
            try:
                self.after_cancel(self._tick_after_id)
            except Exception:
                pass
        if self.winfo_exists():
            # Tick setiap 1 detik untuk countdown (dan 120ms untuk gelombang jika motion ON)
            self._tick_after_id = self.after(220 if theme.is_motion_enabled() else 1000, self._on_tick)

    def _on_tick(self):
        self._tick_after_id = None
        if not self.winfo_exists():
            return
        ev = self._current_event()
        if ev:
            w = max(480, self._cur_w)
            pal = theme.get_genre_palette(ev.genre)
            if theme.is_motion_enabled():
                self._wave_phase += 0.38
                cd_x0 = w - 24 - (4 * 50 + 3 * 8)
                self._draw_stage_wave(cd_x0, self.HERO_HEIGHT - 19, 62, 18, pal["glow"])

            # Perbarui angka detik/menit countdown dengan ringan
            days, hours, mins, secs = self._compute_countdown(ev.target_iso)
            vals = [f"{days:02d}", f"{hours:02d}", f"{mins:02d}", f"{secs:02d}"]
            items = self.canvas.find_withtag("cd_val")
            for item_id, v in zip(items, vals):
                self.canvas.itemconfigure(item_id, text=v)

        self._schedule_tick()

    def _schedule_cycle(self):
        if self._cycle_after_id:
            try:
                self.after_cancel(self._cycle_after_id)
            except Exception:
                pass
            self._cycle_after_id = None
        if self.winfo_exists() and theme.is_motion_enabled():
            self._cycle_after_id = self.after(7500, self._auto_cycle)

    def _auto_cycle(self):
        self._cycle_after_id = None
        if not self.winfo_exists():
            return
        if theme.is_motion_enabled() and not self._hovered and len(self._events) > 1:
            self._index = (self._index + 1) % len(self._events)
            self._render_canvas()
        self._schedule_cycle()

    def _on_motion_changed(self, enabled: bool):
        if not self.winfo_exists():
            return
        self._render_canvas()
        if enabled:
            self._schedule_cycle()
        elif self._cycle_after_id:
            try:
                self.after_cancel(self._cycle_after_id)
            except Exception:
                pass
            self._cycle_after_id = None

    def _on_destroy(self, event=None):
        theme.remove_motion_listener(self._on_motion_changed)
        for aid in (self._tick_after_id, self._cycle_after_id):
            if aid:
                try:
                    self.after_cancel(aid)
                except Exception:
                    pass


class KatalogView(ctk.CTkFrame):
    """View utama Katalog Konser v3.0 dengan Headliner Hero + Grid Poster Kartu."""

    def __init__(self, master, controller: TicketController,
                 on_select_event: Callable[[str], None], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.controller = controller
        self.on_select_event = on_select_event
        self.active_genre_filter = "Semua"
        self.search_keyword = ""
        self._ico_search = get_icon("search", theme.TEXT_MUTED, 15)

        self.controller.add_listener(self._on_controller_update)
        self._build_ui()

    def _build_ui(self):
        # Kontainer Gulir Utama (Scrollbar otomatis tersembunyi jika muat di 1280x760)
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=theme.SCROLLBAR_THUMB,
            scrollbar_button_hover_color=theme.SCROLLBAR_HOVER
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=(theme.SPACE_2XL, 12), pady=(theme.SPACE_MD, theme.SPACE_MD))

        # 1. Interactive Headliner Spotlight Hero
        self.hero = HeadlinerHero(
            self.scroll_frame,
            controller=self.controller,
            on_select_event=self.on_select_event
        )
        self.hero.pack(fill="x", padx=(0, 12), pady=(0, theme.SPACE_LG))

        # 2. Bar Pencarian & Filter Genre
        toolbar = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        toolbar.pack(fill="x", padx=(0, 12), pady=(0, theme.SPACE_MD))

        self.search_box = ctk.CTkFrame(
            toolbar,
            fg_color=theme.BG_INPUT,
            corner_radius=theme.RADIUS_MD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            height=40
        )
        self.search_box.pack(side="left", fill="x", expand=True, padx=(0, theme.SPACE_MD))
        self.search_box.pack_propagate(False)

        ctk.CTkLabel(self.search_box, text="", image=self._ico_search, width=18).pack(side="left", padx=(12, 6))

        self.entry_search = ctk.CTkEntry(
            self.search_box,
            placeholder_text="Cari konser, venue, atau tanggal (Ctrl+K)...",
            font=theme.get_font("body_default"),
            fg_color="transparent",
            border_width=0,
            text_color=theme.TEXT_PRIMARY,
            placeholder_text_color=theme.TEXT_MUTED
        )
        self.entry_search.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", self._on_search_change)
        self.entry_search.bind(
            "<FocusIn>",
            lambda e: animate_color(self.search_box, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 130)
        )
        self.entry_search.bind(
            "<FocusOut>",
            lambda e: animate_color(self.search_box, "border_color", theme.BORDER_FOCUS, theme.BORDER_DEFAULT, 130)
        )

        # Chip Filter Genre
        self.chip_buttons = {}
        genres = ["Semua", "Rock & Indie", "Jazz & Acoustic", "Electronic & Pop"]
        chip_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        chip_frame.pack(side="right")

        for g in genres:
            is_active = (g == self.active_genre_filter)
            btn = ctk.CTkButton(
                chip_frame,
                text=g,
                font=theme.get_font("label_sm"),
                height=38,
                width=0,
                corner_radius=theme.RADIUS_MD,
                fg_color=theme.ACCENT_PRIMARY if is_active else theme.BG_SURFACE,
                hover_color=theme.ACCENT_HOVER if is_active else theme.BG_SURFACE_HOVER,
                text_color=theme.TEXT_ON_ACCENT if is_active else theme.TEXT_SECONDARY,
                border_width=0 if is_active else 1,
                border_color=theme.BORDER_DEFAULT,
                command=lambda genre=g: self._on_chip_click(genre)
            )
            btn.pack(side="left", padx=4)
            self.chip_buttons[g] = btn

        # 3. Grid Kartu Konser
        self.grid_container = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.grid_container.pack(fill="both", expand=True, padx=(0, 4))

        self.bind("<Configure>", self._on_resize)
        self.refresh_catalog()

    def _on_controller_update(self):
        self.hero.refresh_data()
        self.refresh_catalog()

    def _on_search_change(self, event=None):
        self.search_keyword = self.entry_search.get().strip()
        self.refresh_catalog()

    def _on_chip_click(self, genre: str):
        self.active_genre_filter = genre
        for g, btn in self.chip_buttons.items():
            is_active = (g == genre)
            btn.configure(
                fg_color=theme.ACCENT_PRIMARY if is_active else theme.BG_SURFACE,
                hover_color=theme.ACCENT_HOVER if is_active else theme.BG_SURFACE_HOVER,
                text_color=theme.TEXT_ON_ACCENT if is_active else theme.TEXT_SECONDARY,
                border_width=0 if is_active else 1
            )
        self.refresh_catalog()

    def _on_resize(self, event):
        if hasattr(self, "_last_width") and abs(self._last_width - event.width) < 24:
            return
        self._last_width = event.width
        self.refresh_catalog()

    def _sync_scrollbar(self):
        """Sembunyikan scrollbar jika seluruh konten sudah muat di layar."""
        try:
            self.scroll_frame.update_idletasks()
            top, bottom = self.scroll_frame._parent_canvas.yview()
            if top <= 0.0 and bottom >= 0.995:
                self.scroll_frame._scrollbar.grid_remove()
            else:
                self.scroll_frame._scrollbar.grid()
        except Exception:
            pass

    def refresh_catalog(self):
        """Merender ulang kartu konser sesuai filter dan lebar layar."""
        for widget in self.grid_container.winfo_children():
            widget.destroy()

        events = self.controller.filter_events(self.search_keyword)
        if self.active_genre_filter != "Semua":
            events = [e for e in events if self.active_genre_filter.lower() in e.genre.lower()]

        if not events:
            self._show_empty_state()
            self.after(40, self._sync_scrollbar)
            return

        top_w = self.winfo_toplevel().winfo_width() if self.winfo_toplevel() else 1280
        current_w = self.winfo_width()
        num_columns = 3 if (current_w >= 920 or top_w >= 1150) else 2

        for i in range(3):
            self.grid_container.grid_columnconfigure(i, weight=0, uniform="")
        for i in range(num_columns):
            self.grid_container.grid_columnconfigure(i, weight=1, uniform="katalog_col")

        for idx, ev in enumerate(events):
            row = idx // num_columns
            col = idx % num_columns
            card = EventCard(
                self.grid_container,
                event_item=ev,
                on_select=self.on_select_event
            )
            px_l = 0 if col == 0 else 8
            px_r = 8 if col < num_columns - 1 else 8
            card.grid(row=row, column=col, padx=(px_l, px_r), pady=(0, 14), sticky="nsew")

        self.after(50, self._sync_scrollbar)

    def _show_empty_state(self):
        empty_box = ctk.CTkFrame(
            self.grid_container,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            height=190
        )
        empty_box.grid(row=0, column=0, columnspan=3, sticky="ew", padx=(0, 8), pady=12)
        empty_box.pack_propagate(False)

        ctk.CTkLabel(
            empty_box,
            text="Konser yang dicari tidak ditemukan",
            font=theme.get_font("h2_section"),
            text_color=theme.TEXT_PRIMARY
        ).pack(pady=(40, 4))

        ctk.CTkLabel(
            empty_box,
            text="Coba ubah kata kunci pencarian atau pilih filter 'Semua' untuk menampilkan seluruh jadwal.",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY
        ).pack(pady=(0, 14))

        ctk.CTkButton(
            empty_box,
            text="Reset Pencarian",
            font=theme.get_font("label_sm"),
            height=34,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_HOVER,
            text_color=theme.TEXT_ON_ACCENT,
            corner_radius=theme.RADIUS_MD,
            command=self._reset_filters
        ).pack()

    def _reset_filters(self):
        self.entry_search.delete(0, "end")
        self.search_keyword = ""
        self._on_chip_click("Semua")
