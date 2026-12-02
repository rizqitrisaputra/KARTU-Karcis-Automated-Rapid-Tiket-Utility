"""
Modul Pengujian Aplikasi (Unit Testing & Integration Testing)
Menggunakan library bawaan 'unittest' sesuai materi Pertemuan 11 & Tugas Besar PBO.
Mencakup:
1. TestTiketEvent     : Unit Test Class TiketEvent, TiketReguler, TiketVIP (Anggota 1)
2. TestPenonton       : Unit Test Class Penonton & PenontonTidakValidError (Anggota 2)
3. TestPemesanan      : Unit Test Class Pemesanan, KursiHabisError, MelebihiBatasBeliError (Anggota 3)
4. TestManifestTiket  : Unit Test Class ManifestTiket (List, Dict, Set) & TiketTidakDitemukanError (Anggota 4)
5. TestIntegrasiSistem: Integration Testing kerja sama ke-4 class secara utuh (Pertemuan 11)
"""

import unittest

from tiket_event import TiketEvent, TiketReguler, TiketVIP
from penonton import Penonton, PenontonTidakValidError
from pemesanan import (
    Pemesanan,
    KursiHabisError,
    MelebihiBatasBeliError
)
from manifest_tiket import ManifestTiket, TiketTidakDitemukanError


# 1. Unit Test Anggota 1: Class TiketEvent (Abstraction, Inheritance, Polymorphism, Encapsulation)
class TestTiketEvent(unittest.TestCase):
    def setUp(self):
        self.reguler = TiketReguler("Konser Musik", 150000, 10)
        self.vip = TiketVIP("Konser Musik", 150000, 5)

    def test_abstract_class_tidak_bisa_diinstansiasi(self):
        # Menguji Abstraction (Pertemuan 6): TiketEvent adalah ABC
        with self.assertRaises(TypeError):
            TiketEvent("Konser Musik", 150000, 10)

    def test_harga_reguler(self):
        self.assertEqual(self.reguler.hitung_harga(), 150000)
        self.assertIsInstance(self.reguler.lokasi, tuple)

    def test_harga_vip(self):
        self.assertEqual(self.vip.hitung_harga(), 215000)

    def test_validasi_setter_harga_negatif(self):
        with self.assertRaises(ValueError):
            self.reguler.harga_dasar = -50000

    def test_kurangi_kursi_melebihi_kapasitas(self):
        with self.assertRaises(ValueError):
            self.vip.kurangi_kursi(10)


# 2. Unit Test Anggota 2: Class Penonton (Encapsulation, List Riwayat, Custom Exception)
class TestPenonton(unittest.TestCase):
    def setUp(self):
        self.penonton = Penonton("Raditya", "raditya@gmail.com")

    def test_tambah_riwayat(self):
        self.penonton.tambah_riwayat("TKT-0001")
        self.assertIn("TKT-0001", self.penonton.get_riwayat())

    def test_akun_tidak_valid(self):
        penonton_invalid = Penonton("Budi", "budi@gmail.com", False)
        with self.assertRaises(PenontonTidakValidError):
            penonton_invalid.validasi_akun()

    def test_format_email_salah(self):
        penonton_email_salah = Penonton("Budi", "budigmail.com")
        with self.assertRaises(PenontonTidakValidError):
            penonton_email_salah.validasi_akun()


# 3. Unit Test Anggota 3: Class Pemesanan (Transaksi & Custom Exception)
class TestPemesanan(unittest.TestCase):
    def setUp(self):
        self.reguler = TiketReguler("Konser Musik", 150000, 10)
        self.tiket_sisa_sedikit = TiketReguler("Konser Mini", 100000, 2)
        self.penonton = Penonton("Raditya", "raditya@gmail.com")

    def test_pemesanan_berhasil(self):
        pemesanan = Pemesanan(self.penonton, self.reguler, 2)
        total = pemesanan.proses_pemesanan()
        self.assertEqual(total, 300000)
        self.assertEqual(self.reguler.get_kapasitas(), 8)

    def test_kursi_habis(self):
        # Kapasitas sisa 2 kursi, dibeli 3 tiket (di bawah batas 5 tiket)
        pemesanan = Pemesanan(self.penonton, self.tiket_sisa_sedikit, 3)
        with self.assertRaises(KursiHabisError):
            pemesanan.proses_pemesanan()

    def test_melebihi_batas_beli(self):
        pemesanan = Pemesanan(self.penonton, self.reguler, 6)
        with self.assertRaises(MelebihiBatasBeliError):
            pemesanan.proses_pemesanan()


# 4. Unit Test Anggota 4: Class ManifestTiket (Collection: List, Dict, Set & Custom Exception)
class TestManifestTiket(unittest.TestCase):
    def setUp(self):
        self.manifest = ManifestTiket()
        self.penonton = Penonton("Raditya", "raditya@gmail.com")

    def test_tambah_tiket_ke_manifest(self):
        kode_list = self.manifest.tambah_tiket(
            self.penonton, "Konser Musik", "VIP", 2
        )
        self.assertEqual(len(kode_list), 2)
        self.assertEqual(kode_list[0], "TKT-0001")
        self.assertEqual(len(self.manifest.daftar_tiket), 2)
        self.assertEqual(len(self.penonton.get_riwayat()), 2)
        # Menguji Set: 2 tiket dibeli oleh 1 email yang sama -> pembeli unik tetap 1
        self.assertEqual(len(self.manifest.email_pembeli_unik), 1)

    def test_cari_tiket_berhasil_dan_gagal(self):
        self.manifest.tambah_tiket(self.penonton, "Konser Musik", "Reguler", 1)
        detail = self.manifest.cari_tiket("TKT-0001")
        self.assertEqual(detail["nama"], "Raditya")

        with self.assertRaises(TiketTidakDitemukanError):
            self.manifest.cari_tiket("TKT-9999")


# 5. Integration Testing: Menguji kerja sama ke-4 Class (Pertemuan 11 Slide 24)
class TestIntegrasiSistem(unittest.TestCase):
    def test_alur_integrasi_penuh(self):
        event_vip = TiketVIP("Konser Akbar", 200000, 10)
        penonton = Penonton("Keisya Agung", "keisya@gmail.com")
        manifest = ManifestTiket()

        # Proses transaksi via Pemesanan
        pesanan = Pemesanan(penonton, event_vip, 2)
        total_bayar = pesanan.proses_pemesanan()

        # Catat ke ManifestTiket
        kode_terbit = manifest.tambah_tiket(
            penonton, event_vip.nama_event, "VIP", pesanan.jumlah
        )

        # Verifikasi integrasi lintas objek
        self.assertEqual(total_bayar, 540000)          # (200000 + 20000 + 50000) * 2
        self.assertEqual(event_vip.get_kapasitas(), 8) # Kursi berkurang dari 10 -> 8
        self.assertEqual(penonton.get_riwayat(), ["TKT-0001", "TKT-0002"])
        self.assertEqual(manifest.cari_tiket(kode_terbit[0])["jenis"], "VIP")


if __name__ == "__main__":
    unittest.main(verbosity=2)
