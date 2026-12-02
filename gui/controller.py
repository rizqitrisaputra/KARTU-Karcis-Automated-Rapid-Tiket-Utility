"""
Controller Utama KARTU (gui/controller.py)
Bertindak sebagai jembatan (Bridge / Controller) antara Antarmuka Pengguna (GUI)
dan Modul Logika Bisnis OOP (tiket_event, penonton, pemesanan, manifest_tiket).

Prinsip:
- Backend adalah Source of Truth.
- Menangkap Custom Exception dan menerjemahkannya ke format UI terstruktur.
- Menerapkan Observer Pattern (listener callbacks) untuk auto-refresh lintas halaman.
"""

from typing import Callable, Dict, List, Optional, Any

from tiket_event import TiketReguler, TiketVIP, TiketEvent
from penonton import Penonton, PenontonTidakValidError
from pemesanan import (
    Pemesanan,
    KursiHabisError,
    MelebihiBatasBeliError
)
from manifest_tiket import ManifestTiket, TiketTidakDitemukanError


class EventItem:
    """Wrapper presentasi untuk satu event konser yang menaungi tier Reguler dan VIP."""

    def __init__(self, event_id: str, nama: str, genre: str, tanggal: str,
                 venue: str, harga_dasar: int, kuota_reguler: int, kuota_vip: int,
                 tagline: str = "", waktu: str = "19:30 WIB", target_iso: str = "2026-12-12 19:30:00"):
        self.id = event_id
        self.nama = nama
        self.genre = genre
        self.tanggal = tanggal
        self.venue = venue
        self.tagline = tagline or f"Pertunjukan live {genre} di {venue}"
        self.waktu = waktu
        self.target_iso = target_iso

        # Parse hari & bulan singkat untuk stempel poster
        parts = tanggal.split()
        self.day_num = parts[0] if parts else "01"
        self.month_short = parts[1].upper() if len(parts) > 1 else "DES"

        # Objek OOP Asli
        self.tiket_reguler = TiketReguler(
            nama_event=nama,
            harga_dasar=harga_dasar,
            kapasitas_kursi=kuota_reguler,
            lokasi=(venue, "Zona Reguler")
        )

        self.tiket_vip = TiketVIP(
            nama_event=nama,
            harga_dasar=harga_dasar,
            kapasitas_kursi=kuota_vip,
            pajak_persen=0.10,
            biaya_fasilitas=50000,
            lokasi=(venue, "Zona VIP")
        )

        # Kapasitas awal untuk menghitung persentase progress bar
        self.kapasitas_awal_reguler = kuota_reguler
        self.kapasitas_awal_vip = kuota_vip
        self.kapasitas_total_awal = kuota_reguler + kuota_vip

    @property
    def sisa_kapasitas_total(self) -> int:
        return self.tiket_reguler.get_kapasitas() + self.tiket_vip.get_kapasitas()

    @property
    def terjual_total(self) -> int:
        return max(0, self.kapasitas_total_awal - self.sisa_kapasitas_total)

    @property
    def persentase_sisa(self) -> float:
        if self.kapasitas_total_awal <= 0:
            return 0.0
        return max(0.0, min(1.0, self.sisa_kapasitas_total / self.kapasitas_total_awal))

    @property
    def persentase_okupansi(self) -> float:
        if self.kapasitas_total_awal <= 0:
            return 0.0
        return max(0.0, min(1.0, self.terjual_total / self.kapasitas_total_awal))

    @property
    def is_sold_out(self) -> bool:
        return self.sisa_kapasitas_total <= 0

    @property
    def harga_mulai(self) -> float:
        return self.tiket_reguler.hitung_harga()


class TicketController:
    """
    State manager dan perantara transaksi GUI KARTU.
    Mengelola siklus hidup data OOP, memvalidasi transaksi,
    dan menyiarkan pembaruan data ke seluruh tampilan (views).
    """

    _instance = None

    def __new__(cls, *args, **kwargs):
        # Singleton pattern untuk memastikan state terpusat dan konsisten
        if cls._instance is None:
            cls._instance = super(TicketController, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return

        self._initialized = True
        self.manifest = ManifestTiket()
        self._listeners: List[Callable[[], None]] = []
        self._riwayat_transaksi: List[Dict[str, Any]] = []
        self._total_pendapatan: float = 0.0

        # Inisialisasi Katalog Konser (Event Utama sesuai main.py + event tambahan yang kaya)
        self._events: Dict[str, EventItem] = {}
        self._init_default_events()

    def _init_default_events(self):
        """Membuat daftar event konser awal."""
        events_data = [
            {
                "id": "EVT-01",
                "nama": "Konser Musik Informatika",
                "genre": "Rock & Indie",
                "tanggal": "12 Des 2026",
                "waktu": "19:30 WIB",
                "target_iso": "2026-12-12 19:30:00",
                "venue": "Main Hall Informatika",
                "tagline": "Panggung rock alternatif dan band indie kampus dengan tata cahaya penuh.",
                "harga_dasar": 150000,
                "kuota_reguler": 100,
                "kuota_vip": 20
            },
            {
                "id": "EVT-02",
                "nama": "Malam Apresiasi Seni PBO",
                "genre": "Jazz & Acoustic",
                "tanggal": "20 Des 2026",
                "waktu": "20:00 WIB",
                "target_iso": "2026-12-20 20:00:00",
                "venue": "Auditorium Rektorat",
                "tagline": "Sesi akustik intim, kwartet jazz modern, dan pertunjukan orkestra kamar.",
                "harga_dasar": 100000,
                "kuota_reguler": 80,
                "kuota_vip": 15
            },
            {
                "id": "EVT-03",
                "nama": "Informatics Soundfest 2026",
                "genre": "Electronic & Pop",
                "tanggal": "30 Des 2026",
                "waktu": "21:00 WIB",
                "target_iso": "2026-12-30 21:00:00",
                "venue": "Stadion Utama Kampus",
                "tagline": "Festival akhir tahun dengan live synth set, visual laser 360°, dan panggung utama.",
                "harga_dasar": 200000,
                "kuota_reguler": 120,
                "kuota_vip": 25
            }
        ]

        for item in events_data:
            ev = EventItem(
                event_id=item["id"],
                nama=item["nama"],
                genre=item["genre"],
                tanggal=item["tanggal"],
                venue=item["venue"],
                harga_dasar=item["harga_dasar"],
                kuota_reguler=item["kuota_reguler"],
                kuota_vip=item["kuota_vip"],
                tagline=item["tagline"],
                waktu=item["waktu"],
                target_iso=item["target_iso"]
            )
            self._events[ev.id] = ev

    # ==========================================================================
    # MANAJEMEN EVENT & KATALOG
    # ==========================================================================

    def get_all_events(self) -> List[EventItem]:
        """Mengembalikan daftar seluruh event konser yang terdaftar."""
        return list(self._events.values())

    def get_event_by_id(self, event_id: str) -> Optional[EventItem]:
        """Mencari event berdasarkan ID event."""
        return self._events.get(event_id)

    def get_event_by_name(self, event_name: str) -> Optional[EventItem]:
        """Mencari event berdasarkan nama event."""
        for ev in self._events.values():
            if ev.nama.strip().lower() == event_name.strip().lower():
                return ev
        return None

    def filter_events(self, keyword: str = "") -> List[EventItem]:
        """Menyaring event konser berdasarkan kata kunci pencarian."""
        clean_kw = keyword.strip().lower()
        if not clean_kw:
            return self.get_all_events()

        hasil = []
        for ev in self._events.values():
            if (clean_kw in ev.nama.lower() or
                clean_kw in ev.genre.lower() or
                clean_kw in ev.venue.lower() or
                clean_kw in ev.tanggal.lower()):
                hasil.append(ev)
        return hasil

    # ==========================================================================
    # TRANSAKSI PEMESANAN & PENANGANAN EXCEPTION
    # ==========================================================================

    def hitung_estimasi_harga(self, event_id: str, tier: str, jumlah: int) -> Dict[str, Any]:
        """
        Menghitung estimasi subtotal dan total harga tanpa melakukan transaksi.
        Menerapkan Dynamic Method Dispatch polymorphism tiket.hitung_harga().
        """
        ev = self.get_event_by_id(event_id)
        if not ev:
            return {"error": "Event tidak ditemukan", "harga_satuan": 0, "total": 0}

        tiket: TiketEvent = ev.tiket_vip if tier.upper() == "VIP" else ev.tiket_reguler
        harga_satuan = tiket.hitung_harga()
        total = harga_satuan * max(0, jumlah)
        sisa_kursi = tiket.get_kapasitas()

        return {
            "nama_event": ev.nama,
            "tier": tier,
            "venue": ev.venue,
            "zona": tiket.lokasi[1],
            "harga_satuan": harga_satuan,
            "jumlah": jumlah,
            "total": total,
            "sisa_kursi": sisa_kursi,
            "cukup_kursi": sisa_kursi >= jumlah
        }

    def eksekusi_pemesanan(self, event_id: str, tier: str, nama: str,
                           email: str, jumlah: int) -> Dict[str, Any]:
        """
        Mengeksekusi proses transaksi pemesanan tiket dengan penanganan
        lengkap Custom Exception sesuai materi Pertemuan 10 & 11.
        """
        # 1. Validasi keberadaan event
        ev = self.get_event_by_id(event_id)
        if not ev:
            return {
                "success": False,
                "error": "Event konser yang dipilih tidak valid!",
                "field": "event"
            }

        # 2. Objek tiket sesuai tier
        tiket: TiketEvent = ev.tiket_vip if tier.upper() == "VIP" else ev.tiket_reguler
        jenis_label = "VIP" if tier.upper() == "VIP" else "Reguler"

        # 3. Validasi penonton & pembuatan objek
        try:
            penonton = Penonton(nama=nama, email=email, akun_valid=True)
            # Jalankan setter untuk memicu validasi dini format nama & email
            penonton.nama = nama
            penonton.email = email
            penonton.validasi_akun()
        except PenontonTidakValidError as e:
            field = "email" if "email" in str(e).lower() else "nama"
            return {
                "success": False,
                "error": str(e),
                "field": field
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Kesalahan data penonton: {e}",
                "field": "penonton"
            }

        # 4. Validasi dan eksekusi via Class Pemesanan
        try:
            pesanan = Pemesanan(penonton=penonton, tiket=tiket, jumlah=jumlah)
            total_bayar = pesanan.proses_pemesanan()
            harga_satuan = tiket.hitung_harga()
        except MelebihiBatasBeliError as e:
            return {
                "success": False,
                "error": str(e),
                "field": "jumlah"
            }
        except KursiHabisError as e:
            return {
                "success": False,
                "error": str(e),
                "field": "kursi"
            }
        except ValueError as e:
            return {
                "success": False,
                "error": str(e),
                "field": "jumlah"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Gagal memproses pemesanan: {e}",
                "field": "umum"
            }

        # 5. Catat ke ManifestTiket (Collection: List, Dict, Set)
        try:
            kode_list = self.manifest.tambah_tiket(
                penonton=penonton,
                nama_event=ev.nama,
                jenis_tiket=jenis_label,
                jumlah=jumlah
            )
        except Exception as e:
            return {
                "success": False,
                "error": f"Gagal mencatat tiket ke manifest: {e}",
                "field": "manifest"
            }

        # 6. Catat riwayat transaksi finansial & metadata untuk detail E-Ticket
        record = {
            "kode_list": kode_list,
            "event_id": ev.id,
            "nama_event": ev.nama,
            "genre": ev.genre,
            "tanggal": ev.tanggal,
            "venue": ev.venue,
            "zona": tiket.lokasi[1],
            "tier": jenis_label,
            "nama_pembeli": penonton.nama,
            "email_pembeli": penonton.email,
            "jumlah": jumlah,
            "harga_satuan": harga_satuan,
            "total_harga": total_bayar
        }
        self._riwayat_transaksi.append(record)
        self._total_pendapatan += total_bayar

        # 7. Beritahu seluruh listener untuk pembaruan tampilan
        self.notify_listeners()

        return {
            "success": True,
            "kode_tiket": kode_list,
            "total_harga": total_bayar,
            "harga_satuan": harga_satuan,
            "penonton": penonton,
            "tiket": tiket,
            "event": ev,
            "tier": jenis_label,
            "jumlah": jumlah,
            "detail": record
        }

    # ==========================================================================
    # LAPORAN MANIFEST & METRIK KPI
    # ==========================================================================

    def get_kpi_summary(self) -> Dict[str, Any]:
        """Mengembalikan metrik KPI terpadu untuk dashboard Manifest."""
        total_terjual = len(self.manifest.daftar_tiket)
        sisa_kapasitas = sum(ev.sisa_kapasitas_total for ev in self._events.values())
        kapasitas_awal_total = sum(ev.kapasitas_total_awal for ev in self._events.values())
        total_pembeli_unik = len(self.manifest.email_pembeli_unik)

        return {
            "total_terjual": total_terjual,
            "total_pendapatan": self._total_pendapatan,
            "sisa_kapasitas": sisa_kapasitas,
            "kapasitas_awal_total": kapasitas_awal_total,
            "total_pembeli_unik": total_pembeli_unik,
            "total_event_aktif": len(self._events)
        }

    def get_analytics_summary(self) -> Dict[str, Any]:
        """Mengembalikan data analitik okupansi per konser dan proporsi tier VIP vs Reguler."""
        events_stats = []
        for ev in self._events.values():
            events_stats.append({
                "id": ev.id,
                "nama": ev.nama,
                "genre": ev.genre,
                "terjual": ev.terjual_total,
                "kapasitas_awal": ev.kapasitas_total_awal,
                "sisa": ev.sisa_kapasitas_total,
                "okupansi": ev.persentase_okupansi,
            })

        vip_count = 0
        reg_count = 0
        vip_revenue = 0.0
        reg_revenue = 0.0
        for row in self.get_manifest_rows():
            if row["tier"].upper() == "VIP":
                vip_count += 1
                vip_revenue += float(row["harga"])
            else:
                reg_count += 1
                reg_revenue += float(row["harga"])

        return {
            "events": events_stats,
            "vip_count": vip_count,
            "reg_count": reg_count,
            "vip_revenue": vip_revenue,
            "reg_revenue": reg_revenue,
            "total_revenue": vip_revenue + reg_revenue,
        }

    def get_manifest_rows(self, event_filter: Optional[str] = None,
                          search_keyword: str = "") -> List[Dict[str, Any]]:
        """
        Mengambil baris data manifest terstruktur yang telah diperkaya
        dengan nominal harga, nama venue, dan informasi tier.
        """
        clean_kw = search_keyword.strip().lower()
        hasil = []

        # Peta cepat kode tiket -> detail transaksi finansial
        detail_map: Dict[str, Dict[str, Any]] = {}
        for tx in self._riwayat_transaksi:
            for k in tx["kode_list"]:
                detail_map[k] = tx

        for kode in self.manifest.daftar_tiket:
            data = self.manifest.data_tiket.get(kode, {})
            nama_event = data.get("event", "-")
            tier = data.get("jenis", "-")
            nama_pembeli = data.get("nama", "-")
            email_pembeli = data.get("email", "-")

            # Filter berdasarkan dropdown event jika dipilih
            if event_filter and event_filter != "Semua Event":
                if nama_event.lower() != event_filter.strip().lower():
                    continue

            # Filter berdasarkan kata kunci pencarian
            if clean_kw:
                cocok = (
                    clean_kw in kode.lower() or
                    clean_kw in nama_pembeli.lower() or
                    clean_kw in email_pembeli.lower() or
                    clean_kw in nama_event.lower() or
                    clean_kw in tier.lower()
                )
                if not cocok:
                    continue

            # Dapatkan nominal harga
            tx_detail = detail_map.get(kode)
            if tx_detail:
                harga_tiket = tx_detail["harga_satuan"]
                venue = tx_detail["venue"]
                zona = tx_detail["zona"]
                tanggal = tx_detail["tanggal"]
            else:
                # Fallback kalkulasi harga dari event
                ev = self.get_event_by_name(nama_event)
                if ev:
                    t_obj = ev.tiket_vip if tier.upper() == "VIP" else ev.tiket_reguler
                    harga_tiket = t_obj.hitung_harga()
                    venue = ev.venue
                    zona = t_obj.lokasi[1]
                    tanggal = ev.tanggal
                else:
                    harga_tiket = 0.0
                    venue = "-"
                    zona = "-"
                    tanggal = "-"

            hasil.append({
                "kode": kode,
                "nama": nama_pembeli,
                "email": email_pembeli,
                "penonton_display": f"{nama_pembeli} ({email_pembeli})",
                "event": nama_event,
                "tier": tier,
                "harga": harga_tiket,
                "venue": venue,
                "zona": zona,
                "tanggal": tanggal
            })

        return hasil

    def cari_detail_tiket(self, kode: str) -> Optional[Dict[str, Any]]:
        """
        Mencari detail satu tiket berdasarkan kodenya.
        Mengembalikan None jika tidak ditemukan.
        """
        try:
            data = self.manifest.cari_tiket(kode)
        except TiketTidakDitemukanError:
            return None

        # Lengkapi dengan detail tanggal, venue, zona, dan harga
        kode_bersih = kode.strip().upper()
        for tx in self._riwayat_transaksi:
            if kode_bersih in tx["kode_list"]:
                return {
                    "kode": kode_bersih,
                    "nama": tx["nama_pembeli"],
                    "email": tx["email_pembeli"],
                    "event": tx["nama_event"],
                    "tier": tx["tier"],
                    "harga": tx["harga_satuan"],
                    "venue": tx["venue"],
                    "zona": tx["zona"],
                    "tanggal": tx["tanggal"]
                }

        # Fallback jika tidak tercatat di tx ledger
        ev = self.get_event_by_name(data["event"])
        harga = 0.0
        venue = "-"
        zona = "-"
        tanggal = "-"
        if ev:
            t = ev.tiket_vip if data["jenis"].upper() == "VIP" else ev.tiket_reguler
            harga = t.hitung_harga()
            venue = ev.venue
            zona = t.lokasi[1]
            tanggal = ev.tanggal

        return {
            "kode": kode_bersih,
            "nama": data["nama"],
            "email": data["email"],
            "event": data["event"],
            "tier": data["jenis"],
            "harga": harga,
            "venue": venue,
            "zona": zona,
            "tanggal": tanggal
        }

    def verifikasi_tiket(self, kode: str) -> Dict[str, Any]:
        """
        Memverifikasi keabsahan kode tiket menggunakan manifest.cari_tiket().
        Menangkap TiketTidakDitemukanError dan mengembalikan status terstruktur.
        """
        kode_bersih = str(kode).strip().upper()
        if not kode_bersih:
            return {"valid": False, "error": "Kode tiket tidak boleh kosong!"}

        try:
            data = self.manifest.cari_tiket(kode_bersih)
            detail = self.cari_detail_tiket(kode_bersih)
            return {
                "valid": True,
                "kode": kode_bersih,
                "data": data,
                "detail": detail or data
            }
        except TiketTidakDitemukanError as e:
            return {
                "valid": False,
                "kode": kode_bersih,
                "error": str(e)
            }
        except Exception as e:
            return {
                "valid": False,
                "kode": kode_bersih,
                "error": f"Kesalahan verifikasi: {e}"
            }

    # ==========================================================================
    # OBSERVER PATTERN: REFRESH LISTENERS
    # ==========================================================================

    def add_listener(self, listener: Callable[[], None]):
        """Mendaftarkan fungsi callback yang akan dipanggil saat data berubah."""
        if listener not in self._listeners:
            self._listeners.append(listener)

    def remove_listener(self, listener: Callable[[], None]):
        """Menghapus fungsi callback dari daftar listener."""
        if listener in self._listeners:
            self._listeners.remove(listener)

    def notify_listeners(self):
        """Memanggil seluruh listener callback terdaftar."""
        for callback in list(self._listeners):
            try:
                callback()
            except Exception as e:
                print(f"[TicketController] Listener error: {e}")
