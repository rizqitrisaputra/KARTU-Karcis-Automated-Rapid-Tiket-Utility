"""
Kerangka Utama Aplikasi (gui/app.py — v3.0 Velvet Arena Dynamic Edition)
Mengelola Window utama (1280x760 min 1024x680), Sidebar Editorial dengan
LiveEqualizer panggung & ikon vektor HighDPI, Top Header 68px,
Dialog Verifikasi Tiket, Kontrol Reduced Motion, Pintasan Keyboard, dan View Router.
"""

from typing import Dict, Any, Optional
import customtkinter as ctk

from gui import theme
from gui.controller import TicketController
from gui.views.katalog_view import KatalogView
from gui.views.pemesanan_view import PemesananView
from gui.views.manifest_view import ManifestView
from gui.components.ticket_modal import TicketModal
from gui.components.visual_utils import get_icon, get_app_icon_photo_image, get_brand_logo
from gui.components.motion import LiveEqualizer, LivePulseDot, animate_color, pulse_error_border

# Konfigurasi mode CustomTkinter global
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class TicketVerifyDialog(ctk.CTkToplevel):
    """Dialog verifikasi cepat keabsahan kode tiket konser."""

    def __init__(self, master, controller: TicketController, on_open_ticket=None, **kwargs):
        super().__init__(master, **kwargs)

        self.controller = controller
        self.on_open_ticket = on_open_ticket
        self._ico_verify = get_icon("verify", theme.ACCENT_BRIGHT, 18)
        self._ico_search = get_icon("search", theme.TEXT_ON_ACCENT, 14)

        self.title("KARTU — Verifikasi Kode E-Ticket")
        self.geometry("464x420")
        self.resizable(False, False)
        self.configure(fg_color=theme.BG_CANVAS)

        self.transient(master)
        self.grab_set()

        # Pusatkan modal terhadap jendela induk
        self.update_idletasks()
        try:
            m_x = master.winfo_rootx()
            m_y = master.winfo_rooty()
            m_w = master.winfo_width()
            m_h = master.winfo_height()
            x = m_x + (m_w - 464) // 2
            y = m_y + (m_h - 420) // 2
            self.geometry(f"464x420+{max(0, x)}+{max(0, y)}")
        except Exception:
            pass

        self._build_ui()
        self.bind("<Escape>", lambda e: self.destroy())
        self.after(100, lambda: self.entry_code.focus_set())

    def _build_ui(self):
        # Header dialog
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 12))

        title_row = ctk.CTkFrame(head, fg_color="transparent")
        title_row.pack(fill="x")

        ctk.CTkLabel(title_row, text="", image=self._ico_verify).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            title_row,
            text="Verifikasi Kode Tiket",
            font=theme.get_font("h2_section"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(side="left")

        ctk.CTkLabel(
            head,
            text="Masukkan ID tiket (contoh: TKT-0001) untuk mengecek keabsahan manifest.",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(4, 0))

        # Baris Input & Tombol Cek
        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=24, pady=(0, 14))

        self.entry_code = ctk.CTkEntry(
            search_row,
            placeholder_text="Ketik kode tiket (mis. TKT-0001)...",
            font=theme.get_font("data_mono"),
            height=42,
            fg_color=theme.BG_INPUT,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD
        )
        self.entry_code.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_code.bind("<Return>", lambda e: self._check_ticket())
        self.entry_code.bind("<FocusIn>", lambda e: animate_color(self.entry_code, "border_color", theme.BORDER_DEFAULT, theme.BORDER_FOCUS, 140))
        self.entry_code.bind("<FocusOut>", lambda e: animate_color(self.entry_code, "border_color", theme.BORDER_FOCUS, theme.BORDER_DEFAULT, 140))

        btn_check = ctk.CTkButton(
            search_row,
            text="Cek Tiket",
            image=self._ico_search,
            compound="left",
            font=theme.get_font("label_ui"),
            width=112,
            height=42,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_HOVER,
            text_color=theme.TEXT_ON_ACCENT,
            corner_radius=theme.RADIUS_MD,
            command=self._check_ticket
        )
        btn_check.pack(side="right")

        # Area Hasil Verifikasi
        self.result_box = ctk.CTkFrame(
            self,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_CARD,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            height=210
        )
        self.result_box.pack(fill="both", expand=True, padx=24, pady=(0, 14))
        self.result_box.pack_propagate(False)

        self._show_initial_state()

        # Tombol Tutup Bawah
        btn_close = ctk.CTkButton(
            self,
            text="Tutup",
            font=theme.get_font("label_ui"),
            height=36,
            fg_color=theme.BG_SURFACE_ELEVATED,
            hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_MD,
            command=self.destroy
        )
        btn_close.pack(fill="x", padx=24, pady=(0, 18))

    def _show_initial_state(self):
        for w in self.result_box.winfo_children():
            w.destroy()
        self.result_box.configure(border_color=theme.BORDER_DEFAULT)

        ctk.CTkLabel(
            self.result_box,
            text="Siap memindai manifest tiket.\nKetik kode E-Ticket lalu tekan Enter atau klik Cek Tiket.",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            justify="center"
        ).pack(expand=True)

    def _check_ticket(self):
        kode = self.entry_code.get().strip().upper()
        if not kode:
            pulse_error_border(self.entry_code)
            self._show_initial_state()
            return

        res = self.controller.verifikasi_tiket(kode)
        for w in self.result_box.winfo_children():
            w.destroy()

        if res["valid"]:
            data = res["data"]
            detail = res["detail"]
            self.result_box.configure(border_color=theme.STATUS_SUCCESS)

            top_status = ctk.CTkFrame(self.result_box, fg_color="transparent")
            top_status.pack(fill="x", padx=16, pady=(14, 8))

            ctk.CTkLabel(
                top_status,
                text="Tiket Valid & Terdaftar",
                font=theme.get_font("label_sm"),
                text_color=theme.STATUS_SUCCESS,
                fg_color=theme.STATUS_SUCCESS_BG,
                corner_radius=theme.RADIUS_PILL,
                padx=12,
                pady=3
            ).pack(side="left")

            ctk.CTkLabel(
                top_status,
                text=kode,
                font=theme.get_font("data_mono"),
                text_color=theme.TEXT_PRIMARY
            ).pack(side="right")

            ctk.CTkLabel(
                self.result_box,
                text=data.get("nama", "-"),
                font=theme.get_font("h3_card"),
                text_color=theme.TEXT_PRIMARY,
                anchor="w"
            ).pack(fill="x", padx=16, pady=(2, 2))

            ctk.CTkLabel(
                self.result_box,
                text=f"{data.get('event', '-')}  •  Tier {data.get('jenis', '-')}",
                font=theme.get_font("caption_error"),
                text_color=theme.TEXT_SECONDARY,
                anchor="w"
            ).pack(fill="x", padx=16, pady=(0, 12))

            ctk.CTkButton(
                self.result_box,
                text="Buka E-Ticket Pass",
                font=theme.get_font("label_ui"),
                height=36,
                fg_color=theme.ACCENT_PRIMARY,
                hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_ON_ACCENT,
                corner_radius=theme.RADIUS_MD,
                command=lambda: self._open_ticket(detail)
            ).pack(fill="x", padx=16, pady=(0, 12))
        else:
            pulse_error_border(self.entry_code)
            self.result_box.configure(border_color=theme.STATUS_DANGER)

            top_status = ctk.CTkFrame(self.result_box, fg_color="transparent")
            top_status.pack(fill="x", padx=16, pady=(16, 8))

            ctk.CTkLabel(
                top_status,
                text="Tidak Ditemukan",
                font=theme.get_font("label_sm"),
                text_color=theme.STATUS_DANGER,
                fg_color=theme.STATUS_DANGER_BG,
                corner_radius=theme.RADIUS_PILL,
                padx=12,
                pady=3
            ).pack(side="left")

            ctk.CTkLabel(
                self.result_box,
                text=f"Kode '{kode}' tidak ada di manifest penjualan saat ini.",
                font=theme.get_font("body_strong"),
                text_color=theme.TEXT_PRIMARY,
                wraplength=380,
                justify="left",
                anchor="w"
            ).pack(fill="x", padx=16, pady=(6, 4))

            ctk.CTkLabel(
                self.result_box,
                text="Periksa kembali penulisan kode (misal TKT-0001) atau cek daftar di menu Manifest & KPI.",
                font=theme.get_font("caption_error"),
                text_color=theme.TEXT_MUTED,
                wraplength=380,
                justify="left",
                anchor="w"
            ).pack(fill="x", padx=16, pady=(0, 14))

    def _open_ticket(self, detail: Dict[str, Any]):
        self.destroy()
        if self.on_open_ticket:
            self.on_open_ticket(detail)


class App(ctk.CTk):
    """Jendela utama aplikasi KARTU — Velvet Arena Concert Box Office v3.0."""

    def __init__(self):
        super().__init__()

        # 1. Konfigurasi Jendela Utama
        self.title("KARTU — Rapid Ticket Utility")
        self.geometry(f"{theme.WINDOW_DEFAULT_WIDTH}x{theme.WINDOW_DEFAULT_HEIGHT}")
        self.minsize(theme.WINDOW_MIN_WIDTH, theme.WINDOW_MIN_HEIGHT)
        self.configure(fg_color=theme.BG_CANVAS)

        # Ikon aplikasi kustom Velvet Crimson pada title bar (diwariskan ke semua modal)
        self._app_icon = None
        try:
            self._app_icon = get_app_icon_photo_image(64)
            self.iconphoto(True, self._app_icon)
        except Exception:
            self._app_icon = None

        # Simpan cache referensi ikon agar bebas GC
        self._nav_icons: Dict[str, Dict[str, ctk.CTkImage]] = {}
        self._ico_verify = get_icon("verify", theme.ACCENT_TEXT_SOFT, 15)
        self._ico_logout = get_icon("logout", theme.STATUS_DANGER, 15)
        self._ico_spark_on = get_icon("spark", theme.STATUS_VIP, 14)
        self._ico_spark_off = get_icon("spark", theme.TEXT_MUTED, 14)

        # Controller OOP
        self.controller = TicketController()

        # State navigasi
        self.active_view_name = "katalog"
        self.nav_items_widgets: Dict[str, Dict[str, Any]] = {}
        self._active_modal: Optional[Any] = None

        # 2. Layout Grid Utama (Kolom 0: Sidebar 240px, Kolom 1: Konten)
        self.grid_columnconfigure(0, weight=0, minsize=theme.SIDEBAR_WIDTH)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()
        self._init_views()
        self._setup_keybindings()

        # Daftarkan listener controller
        self.controller.add_listener(self._update_sidebar_stats)
        self._update_sidebar_stats()

        # Tampilkan view awal
        self.navigate_to("katalog")

    def _build_sidebar(self):
        """Membangun panel navigasi kiri dengan equalizer hidup, ikon vektor, dan kontrol animasi."""
        self.sidebar = ctk.CTkFrame(
            self,
            width=theme.SIDEBAR_WIDTH,
            fg_color=theme.BG_SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=theme.BORDER_SUBTLE
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.pack_propagate(False)

        # A. Brand Logo + Live Equalizer Panggung
        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=20, pady=(22, 18))

        logo_row = ctk.CTkFrame(brand_frame, fg_color="transparent")
        logo_row.pack(fill="x")

        # Logo KARTU (sama dengan ikon title bar)
        self._brand_logo = get_brand_logo(32)
        ctk.CTkLabel(logo_row, text="", image=self._brand_logo, width=32, height=32).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            logo_row,
            text="KARTU",
            font=theme.get_font("brand_logo"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        ).pack(side="left")

        # Equalizer audio panggung hidup di kanan logo
        self.brand_eq = LiveEqualizer(
            logo_row,
            bg_color=theme.BG_SIDEBAR,
            bar_color=theme.ACCENT_BRIGHT,
            secondary_color=theme.STATUS_VIP,
            width=28,
            height=18,
            bars=5
        )
        self.brand_eq.pack(side="right", pady=(2, 0))

        ctk.CTkLabel(
            brand_frame,
            text="Concert Box Office Studio",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="w"
        ).pack(fill="x", pady=(6, 0))

        # Pemisah halus
        ctk.CTkFrame(self.sidebar, height=1, fg_color=theme.BORDER_SUBTLE).pack(fill="x", padx=18, pady=(0, 16))

        # B. Menu Navigasi Editorial Pill dengan Ikon Vektor & Shortcut Hint
        nav_items = [
            ("katalog", "catalog", "Katalog Konser", "^1"),
            ("pemesanan", "ticket", "Pemesanan Cepat", "^2"),
            ("manifest", "manifest", "Manifest & KPI", "^3"),
        ]

        for view_name, icon_key, label_text, shortcut in nav_items:
            self._nav_icons[view_name] = {
                "active": get_icon(icon_key, theme.ACCENT_BRIGHT, 16),
                "inactive": get_icon(icon_key, theme.TEXT_SECONDARY, 16),
            }

            pill = ctk.CTkFrame(
                self.sidebar,
                height=44,
                corner_radius=theme.RADIUS_LG,
                fg_color="transparent",
                border_width=0,
                cursor="hand2"
            )
            pill.pack(fill="x", padx=14, pady=3)
            pill.pack_propagate(False)

            # Indikator Strip Vertikal Kiri (3 px x 22 px)
            strip = ctk.CTkFrame(
                pill,
                width=3,
                height=22,
                fg_color="transparent",
                corner_radius=2
            )
            strip.pack(side="left", padx=(5, 10), pady=11)

            # Ikon Vektor HighDPI
            lbl_icon = ctk.CTkLabel(
                pill,
                text="",
                image=self._nav_icons[view_name]["inactive"],
                width=18
            )
            lbl_icon.pack(side="left", padx=(0, 10))

            # Teks Menu
            lbl_text = ctk.CTkLabel(
                pill,
                text=label_text,
                font=theme.get_font("body_default"),
                text_color=theme.TEXT_SECONDARY,
                anchor="w"
            )
            lbl_text.pack(side="left", fill="both", expand=True)

            # Hint Shortcut Keyboard Kecil
            lbl_hint = ctk.CTkLabel(
                pill,
                text=shortcut,
                font=theme.get_font("data_mono_sm"),
                text_color=theme.TEXT_MUTED,
                width=24
            )
            lbl_hint.pack(side="right", padx=(0, 10))

            for widget in (pill, strip, lbl_icon, lbl_text, lbl_hint):
                widget.bind("<Button-1>", lambda e, vn=view_name: self.navigate_to(vn))
                widget.bind("<Enter>", lambda e, vn=view_name: self._on_nav_hover(vn, True))
                widget.bind("<Leave>", lambda e, vn=view_name: self._on_nav_hover(vn, False))

            self.nav_items_widgets[view_name] = {
                "pill": pill,
                "strip": strip,
                "icon": lbl_icon,
                "label": lbl_text,
                "hint": lbl_hint,
            }

        # Spacer fleksibel
        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(fill="both", expand=True)

        # C. Kartu Status Box Office Hidup (Footer Sidebar)
        self.status_card = ctk.CTkFrame(
            self.sidebar,
            fg_color=theme.BG_SURFACE,
            corner_radius=theme.RADIUS_LG,
            border_width=1,
            border_color=theme.BORDER_DEFAULT
        )
        self.status_card.pack(fill="x", padx=14, pady=(0, 10))

        live_row = ctk.CTkFrame(self.status_card, fg_color="transparent")
        live_row.pack(fill="x", padx=12, pady=(10, 2))

        self.live_dot = LivePulseDot(
            live_row,
            bg_color=theme.BG_SURFACE,
            dot_color=theme.STATUS_SUCCESS,
            size=14
        )
        self.live_dot.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            live_row,
            text="Box Office Aktif",
            font=theme.get_font("label_sm"),
            text_color=theme.STATUS_SUCCESS,
            anchor="w"
        ).pack(side="left")

        self.lbl_status_metric = ctk.CTkLabel(
            self.status_card,
            text="3 Event  •  360 Kursi",
            font=theme.get_font("data_mono_regular"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        )
        self.lbl_status_metric.pack(fill="x", padx=14, pady=(2, 8))

        # Tombol Toggle Animasi (Reduced Motion Accessibility Control)
        self.btn_motion = ctk.CTkButton(
            self.status_card,
            text="Animasi: Aktif",
            image=self._ico_spark_on,
            compound="left",
            font=theme.get_font("caption_error"),
            height=28,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_SECONDARY,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_SM,
            anchor="w",
            command=self._toggle_motion
        )
        self.btn_motion.pack(fill="x", padx=10, pady=(0, 10))

        # Tombol Keluar
        btn_exit = ctk.CTkButton(
            self.sidebar,
            text="  Keluar Aplikasi",
            image=self._ico_logout,
            compound="left",
            font=theme.get_font("caption_error"),
            height=36,
            corner_radius=theme.RADIUS_MD,
            fg_color="transparent",
            hover_color=theme.STATUS_DANGER_BG,
            text_color=theme.STATUS_DANGER,
            anchor="w",
            command=self._confirm_exit
        )
        btn_exit.pack(fill="x", padx=14, pady=(0, 14))

    def _build_main_area(self):
        """Membangun area kanan: Top Header 68 px dan viewport kontainer view."""
        self.main_container = ctk.CTkFrame(self, fg_color=theme.BG_CANVAS, corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=0, minsize=theme.HEADER_HEIGHT)
        self.main_container.grid_rowconfigure(1, weight=1)

        # Top Header (Tinggi 68 px)
        self.header = ctk.CTkFrame(
            self.main_container,
            height=theme.HEADER_HEIGHT,
            fg_color=theme.BG_CANVAS,
            corner_radius=0,
            border_width=1,
            border_color=theme.BORDER_SUBTLE
        )
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.pack_propagate(False)

        # Header Sisi Kiri: Judul & Subjudul
        head_left = ctk.CTkFrame(self.header, fg_color="transparent")
        head_left.pack(side="left", fill="y", padx=theme.SPACE_2XL, pady=10)

        self.lbl_page_title = ctk.CTkLabel(
            head_left,
            text="Katalog Konser",
            font=theme.get_font("h1_page"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w"
        )
        self.lbl_page_title.pack(anchor="w")

        self.lbl_page_subtitle = ctk.CTkLabel(
            head_left,
            text="Temukan pertunjukan live dan amankan posisi terbaikmu.",
            font=theme.get_font("caption_error"),
            text_color=theme.TEXT_MUTED,
            anchor="w"
        )
        self.lbl_page_subtitle.pack(anchor="w")

        # Header Sisi Kanan: Tombol Verifikasi Tiket & Badge OOP Rapi
        head_right = ctk.CTkFrame(self.header, fg_color="transparent")
        head_right.pack(side="right", fill="y", padx=theme.SPACE_2XL, pady=16)

        lbl_badge_oop = ctk.CTkLabel(
            head_right,
            text="PBO INF2516  •  OOP Engine",
            font=theme.get_font("caption_error"),
            text_color=theme.ACCENT_TEXT_SOFT,
            fg_color=theme.ACCENT_TINT,
            corner_radius=theme.RADIUS_PILL,
            padx=12,
            pady=4
        )
        lbl_badge_oop.pack(side="right", padx=(10, 0))

        btn_verify = ctk.CTkButton(
            head_right,
            text=" Cek Kode Tiket",
            image=self._ico_verify,
            compound="left",
            font=theme.get_font("label_sm"),
            width=138,
            height=34,
            fg_color=theme.BG_SURFACE_ELEVATED,
            hover_color=theme.BG_SURFACE_HOVER,
            text_color=theme.TEXT_PRIMARY,
            border_width=1,
            border_color=theme.BORDER_DEFAULT,
            corner_radius=theme.RADIUS_MD,
            command=self.open_verify_ticket_dialog
        )
        btn_verify.pack(side="right")

        # Viewport Kontainer View
        self.view_container = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.view_container.grid(row=1, column=0, sticky="nsew")
        self.view_container.grid_columnconfigure(0, weight=1)
        self.view_container.grid_rowconfigure(0, weight=1)

    def _init_views(self):
        """Membuat instance halaman-halaman (views)."""
        self.views = {}

        self.views["katalog"] = KatalogView(
            self.view_container,
            controller=self.controller,
            on_select_event=self._on_select_event_from_catalog
        )

        self.views["pemesanan"] = PemesananView(
            self.view_container,
            controller=self.controller,
            on_order_success=self._on_order_success
        )

        self.views["manifest"] = ManifestView(
            self.view_container,
            controller=self.controller,
            on_go_order=lambda: self.navigate_to("pemesanan")
        )

    def _setup_keybindings(self):
        """Mendaftarkan pintasan keyboard global (Ctrl+1, Ctrl+2, Ctrl+3, Ctrl+K, Escape)."""
        self.bind("<Control-Key-1>", lambda e: self.navigate_to("katalog"))
        self.bind("<Control-Key-2>", lambda e: self.navigate_to("pemesanan"))
        self.bind("<Control-Key-3>", lambda e: self.navigate_to("manifest"))
        self.bind("<Control-Key-k>", self._on_ctrl_k)
        self.bind("<Control-Key-K>", self._on_ctrl_k)
        self.bind("<Escape>", self._on_escape)

    def _toggle_motion(self):
        """Toggle mode Reduced Motion secara live."""
        new_state = not theme.is_motion_enabled()
        theme.set_motion_enabled(new_state)
        if new_state:
            self.btn_motion.configure(
                text="Animasi: Aktif",
                image=self._ico_spark_on,
                text_color=theme.TEXT_SECONDARY
            )
        else:
            self.btn_motion.configure(
                text="Animasi: Mati",
                image=self._ico_spark_off,
                text_color=theme.TEXT_MUTED
            )

    def _on_ctrl_k(self, event=None):
        """Fokuskan ke pencarian aktif atau buka dialog verifikasi."""
        if self.active_view_name == "katalog":
            self.views["katalog"].entry_search.focus_set()
        elif self.active_view_name == "manifest":
            self.views["manifest"].entry_search.focus_set()
        else:
            self.open_verify_ticket_dialog()
        return "break"

    def _on_escape(self, event=None):
        """Tutup modal atau dialog yang sedang aktif jika ada."""
        if self._active_modal and self._active_modal.winfo_exists():
            self._active_modal.destroy()
            self._active_modal = None

    def navigate_to(self, view_name: str):
        """Menukar view aktif pada App Shell."""
        if view_name not in self.views:
            return

        self.active_view_name = view_name

        for name, view in self.views.items():
            if name == view_name:
                view.grid(row=0, column=0, sticky="nsew")
                if hasattr(view, "on_view_activated"):
                    view.on_view_activated()
            else:
                view.grid_forget()

        # Perbarui gaya Editorial Pill pada sidebar
        for name, widgets in self.nav_items_widgets.items():
            pill = widgets["pill"]
            strip = widgets["strip"]
            ico_lbl = widgets["icon"]
            lbl = widgets["label"]
            hint = widgets["hint"]

            if name == view_name:
                pill.configure(
                    fg_color=theme.ACCENT_TINT,
                    border_width=1,
                    border_color=theme.ACCENT_TINT_BORDER
                )
                strip.configure(fg_color=theme.ACCENT_BRIGHT)
                ico_lbl.configure(image=self._nav_icons[name]["active"])
                lbl.configure(
                    text_color=theme.TEXT_PRIMARY,
                    font=theme.get_font("body_strong")
                )
                hint.configure(text_color=theme.ACCENT_TEXT_SOFT)
            else:
                pill.configure(
                    fg_color="transparent",
                    border_width=0
                )
                strip.configure(fg_color="transparent")
                ico_lbl.configure(image=self._nav_icons[name]["inactive"])
                lbl.configure(
                    text_color=theme.TEXT_SECONDARY,
                    font=theme.get_font("body_default")
                )
                hint.configure(text_color=theme.TEXT_MUTED)

        # Perbarui Header Teks
        headers_info = {
            "katalog": ("Katalog Konser", "Temukan pertunjukan live dan amankan posisi terbaikmu."),
            "pemesanan": ("Pemesanan Cepat", "Pilih zona di peta panggung & pantau preview tiket langsung."),
            "manifest": ("Manifest & Laporan", "Pantau okupansi venue, rasio tier, dan riwayat e-ticket."),
        }
        title, sub = headers_info.get(view_name, ("KARTU", ""))
        self.lbl_page_title.configure(text=title)
        self.lbl_page_subtitle.configure(text=sub)

    def _on_nav_hover(self, view_name: str, is_hover: bool):
        """Transisi hover halus pada tombol menu sidebar tidak aktif."""
        if view_name == self.active_view_name:
            return
        widgets = self.nav_items_widgets.get(view_name)
        if not widgets:
            return
        pill = widgets["pill"]
        if is_hover:
            animate_color(pill, "fg_color", theme.BG_SIDEBAR, theme.BG_SURFACE_HOVER, 120, 6)
        else:
            pill.configure(fg_color="transparent")

    def open_verify_ticket_dialog(self):
        """Membuka dialog verifikasi tiket cepat."""
        dlg = TicketVerifyDialog(
            self,
            controller=self.controller,
            on_open_ticket=self._open_ticket_modal_from_verify
        )
        self._active_modal = dlg

    def _open_ticket_modal_from_verify(self, detail: Dict[str, Any]):
        modal = TicketModal(self, ticket_data=detail)
        self._active_modal = modal

    def _on_select_event_from_catalog(self, event_id: str):
        """Dipanggil saat tombol 'Pilih Tiket' di kartu atau Hero diklik."""
        self.views["pemesanan"].set_selected_event(event_id)
        self.navigate_to("pemesanan")

    def _on_order_success(self):
        """Dipanggil setelah transaksi pemesanan tiket berhasil."""
        self.controller.notify_listeners()

    def _update_sidebar_stats(self):
        """Memperbarui indikator status kuota di sidebar bawah."""
        kpi = self.controller.get_kpi_summary()
        self.lbl_status_metric.configure(
            text=f"{kpi['total_event_aktif']} Event  •  {kpi['sisa_kapasitas']} Kursi"
        )

    def _confirm_exit(self):
        """Keluar dari aplikasi secara bersih."""
        self.quit()


def launch_gui():
    """Fungsi pembuka aplikasi KARTU GUI."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    launch_gui()
