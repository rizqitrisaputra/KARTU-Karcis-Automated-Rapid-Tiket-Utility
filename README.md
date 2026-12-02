<p align="center"><img src="assets/logo_kartu.png" alt="Logo KARTU" width="96"></p>

**Tema Proyek:** Sistem Pemesanan & Manifest E-Ticket Event Konser
# KARTU-Karcis-Automated-Rapid-Tiket-Utility
Kelompok 3

1. Fahri Maulana (60225039)
2. Raditya Satya Wardhana (60225071)
3. Rizqi Maulana Trisaputra (60225082)
4. ⁠Keisya Agung Nugroho (60225057)

# UML
<img width="1466" height="978" alt="WhatsApp Image 2026-11-11 at 12 31 31" src="https://github.com/user-attachments/assets/c5edfd89-d132-420b-ab3d-6fed9ffed842" />

LAPORAN WEEK 1
[LAPORAN PROGRES TUGAS BESAR.docx](https://github.com/user-attachments/files/35391886/LAPORAN.PROGRES.TUGAS.BESAR.docx)

LAPORAN WEEK 2
1. Fahri Maulana (60225039)
2. Raditya Satya Wardhana (60225071)
3. Rizqi Maulana Trisaputra (60225082)
   [LOGBOOK_MINGGU_2_RIZQI_MAULANA_TRISAPUTRA.docx](https://github.com/user-attachments/files/35395267/LOGBOOK_MINGGU_2_RIZQI_MAULANA_TRISAPUTRA.docx)

5. ⁠Keisya Agung Nugroho (60225057)
   [LOGBOOK_MINGGU_2_KEISYA_AGUNG_NUGROHO_SAPUTRA.docx](https://github.com/user-attachments/files/35395265/LOGBOOK_MINGGU_2_KEISYA_AGUNG_NUGROHO_SAPUTRA.docx)

LAPORAN WEEK 3
[Laporan_Unit_Testing_Tugas_Besar_PBO.pdf](https://github.com/user-attachments/files/35395275/Laporan_Unit_Testing_Tugas_Besar_PBO.pdf)

---

## Fitur Utama & Antarmuka (GUI & CLI)

Repositori ini berisi implementasi inti OOP (**4 Class Utama**) beserta antarmuka desktop modern berbasis **CustomTkinter** (*Velvet Arena Edition*):

- **Inti OOP (`tiket_event.py`, `penonton.py`, `pemesanan.py`, `manifest_tiket.py`)**:
  - `TiketEvent` (Abstract Base Class), `TiketReguler`, & `TiketVIP` — *Encapsulation, Abstraction, Inheritance, Polymorphism, & Tuple*.
  - `Penonton` & `PenontonTidakValidError` — validasi identitas/email dan riwayat pembelian (`List`).
  - `Pemesanan`, `KursiHabisError`, & `MelebihiBatasBeliError` — validasi transaksi (maks. 5 tiket/transaksi), kuota kursi, & kalkulasi harga polimorfik.
  - `ManifestTiket` & `TiketTidakDitemukanError` — pencatatan E-Ticket dengan `List`, `Dictionary` (pencarian kode cepat), `Set` (pembeli unik), serta cetak struk.
- **Antarmuka GUI Modern (`gui/` & `assets/`)**:
  - Katalog konser interaktif, peta panggung & pemilihan zona (VIP/Reguler), live preview boarding pass, modal E-Ticket dengan QR Code & ekspor PNG, serta dashboard manifest & KPI penjualan.
- **Mode Terminal Interaktif (`--cli`)**:
  - Alternatif CLI penuh dengan penanganan `try - except - else - finally`.

### Instalasi Dependensi (untuk Mode GUI)
```bash
pip install -r requirements.txt
```

### Cara Menjalankan Aplikasi
```bash
# Mode GUI Modern (Default)
python main.py

# Mode Terminal Interaktif (CLI)
python main.py --cli
```

### Menjalankan Unit Testing
```bash
# Unit Test & Integration Test OOP Inti (14 test)
python test_tiket.py

# Unit Test Ikon & Logo GUI (membutuhkan CustomTkinter + Pillow)
python -m unittest test_icons -v
```
