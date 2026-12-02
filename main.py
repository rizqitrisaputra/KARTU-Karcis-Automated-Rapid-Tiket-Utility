"""
Program Utama / Integrasi Sistem Tiket Event (KARTU)
Mengintegrasikan ke-4 Class Utama:
1. TiketEvent (TiketReguler & TiketVIP) - tiket_event.py
2. Penonton (beserta PenontonTidakValidError) - penonton.py
3. Pemesanan (beserta KursiHabisError & MelebihiBatasBeliError) - pemesanan.py
4. ManifestTiket (beserta TiketTidakDitemukanError) - manifest_tiket.py

Mendukung 2 Mode:
- Default: GUI Dashboard Modern (CustomTkinter)
- Flag '--cli': Mode Terminal Interaktif (Pertemuan 9 & 10)
"""

import sys
from tiket_event import TiketReguler, TiketVIP
from penonton import Penonton, PenontonTidakValidError
from pemesanan import (
    Pemesanan,
    KursiHabisError,
    MelebihiBatasBeliError
)
from manifest_tiket import ManifestTiket, TiketTidakDitemukanError

# Membuat data event awal (Inheritance & Polymorphism)
event_reguler = TiketReguler("Konser Musik Informatika", 150000, 100)
event_vip = TiketVIP("Konser Musik Informatika", 150000, 20)

# Membuat manifest tiket (Collection: List, Dict, Set)
manifest = ManifestTiket()


def tampilkan_menu():
    print("\n================================")
    print("       SISTEM TIKET EVENT")
    print("================================")
    print("1. Beli Tiket Reguler")
    print("2. Beli Tiket VIP")
    print("3. Lihat Sisa Kursi")
    print("4. Lihat Daftar Tiket Terjual")
    print("5. Keluar")
    print("6. Cari Tiket (Berdasarkan Kode)")
    print("================================")


def jalankan_cli():
    """Menjalankan antarmuka terminal interaktif CLI."""
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ").strip()

        if pilihan in ("1", "2"):
            nama = input("Masukkan nama: ")
            email = input("Masukkan email: ")
            penonton = Penonton(nama, email)

            # Struktur lengkap try - except - else - finally (Pertemuan 10)
            try:
                jumlah = int(input("Jumlah tiket: "))

                if pilihan == "1":
                    tiket = event_reguler
                    jenis = "Reguler"
                else:
                    tiket = event_vip
                    jenis = "VIP"

                pemesanan = Pemesanan(penonton, tiket, jumlah)
                total = pemesanan.proses_pemesanan()
                harga_satuan = tiket.hitung_harga()

            except PenontonTidakValidError as e:
                print(f"\nValidasi gagal: {e}")
            except (KursiHabisError, MelebihiBatasBeliError) as e:
                print(f"\nPemesanan gagal: {e}")
            except ValueError as e:
                print(f"\nTerjadi kesalahan input: {e}")
            except Exception as e:
                print(f"\nKesalahan lainnya: {e}")
            else:
                # Blok else: dijalankan HANYA JIKA blok try berhasil tanpa error
                kode = manifest.tambah_tiket(
                    penonton,
                    tiket.nama_event,
                    jenis,
                    jumlah
                )

                manifest.cetak_struk(
                    penonton,
                    tiket.nama_event,
                    jenis,
                    jumlah,
                    harga_satuan,
                    total,
                    kode
                )
            finally:
                # Blok finally: SELALU dijalankan baik sukses maupun error
                print("[Info] Proses transaksi selesai.")

        elif pilihan == "3":
            print("\nSISA KURSI & INFO EVENT")
            # Polymorphism: memanggil info_tiket() pada masing-masing objek tiket
            for item_tiket in (event_reguler, event_vip):
                print(f"- {item_tiket.info_tiket()}")
            print(f"Reguler: {event_reguler.get_kapasitas()}")
            print(f"VIP    : {event_vip.get_kapasitas()}")

        elif pilihan == "4":
            print("\nDAFTAR TIKET TERJUAL")
            if not manifest.daftar_tiket:
                print("Belum ada tiket terjual.")
            else:
                # Iterasi Dictionary menggunakan .items() (Pertemuan 9)
                for kode, data in manifest.data_tiket.items():
                    print(
                        f"{kode} | {data['nama']} ({data['email']}) | "
                        f"{data['event']} | {data['jenis']}"
                    )
                # Menampilkan data Set (pembeli unik tanpa duplikat - Pertemuan 9)
                print(f"\nTotal Tiket Terjual : {len(manifest.daftar_tiket)} tiket")
                print(f"Total Pembeli Unik  : {len(manifest.email_pembeli_unik)} orang")

        elif pilihan == "5":
            print("\nTerima kasih telah menggunakan program!")
            break

        elif pilihan == "6":
            kode_cari = input("Masukkan Kode E-Ticket (contoh: TKT-0001): ")
            try:
                detail = manifest.cari_tiket(kode_cari)
            except TiketTidakDitemukanError as e:
                print(f"\nPencarian gagal: {e}")
            else:
                print("\nDETAIL E-TICKET DITEMUKAN")
                print(f"Kode   : {detail['kode']}")
                print(f"Nama   : {detail['nama']}")
                print(f"Email  : {detail['email']}")
                print(f"Event  : {detail['event']}")
                print(f"Jenis  : {detail['jenis']}")

        else:
            print("\nPilihan tidak valid!")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        jalankan_cli()
    else:
        try:
            from gui.app import launch_gui
            launch_gui()
        except Exception as e:
            print(f"\n[Info] Gagal meluncurkan GUI: {e}")
            print("[Info] Beralih ke antarmuka terminal interaktif CLI...\n")
            jalankan_cli()
