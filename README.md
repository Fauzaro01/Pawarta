# Pawarta CLI
 
```
 ____   ___        ___    ____ _____  _    
|  _ \ / \ \      / / \  |  _ \_   _|/ \   
| |_) / _ \ \ /\ / / _ \ | |_) || | / _ \  
|  __/ ___ \ V  V / ___ \|  _ < | |/ ___ \ 
|_| /_/   \_\_/\_/_/   \_\_| \_\|_/_/   \_\
        pembawa kabar untuk setiap tenggatmu
```
 
**Pawarta** adalah aplikasi **CLI (terminal) berbasis Python** untuk mencatat dan mengelola daftar tugas (*to-do*) sehari-hari secara umum, lalu membawa kabar tentang tenggat yang mendekat. Aplikasi ini dibuat dengan **materi dasar Python** (variabel, tipe data, aritmatika, list, perulangan, pengkondisian) dan dipercantik dengan tabel serta huruf ASCII supaya tampilan terminalnya menarik.
 
---
 
## 1. Makna Nama
 
**Pawarta** berarti *pembawa kabar*. Di aplikasi ini, Pawarta membawa kabar tentang tugas dan tenggat setiap kali dibuka, sebelum waktunya terlewat.
 
## 2. Tujuan
 
1. Menerapkan materi dasar Python dalam aplikasi yang nyata dan berguna.
2. Mencatat tugas (*to-do*) dengan data yang lengkap dan terstruktur.
3. Menghitung sisa waktu dan menentukan status tugas secara otomatis.
4. Menampilkan informasi dengan antarmuka terminal yang rapi dan kreatif.
## 3. Fitur
 
| No | Fitur | Keterangan |
|----|-------|------------|
| 1 | Tambah tugas | Input judul, deskripsi, kategori, deadline, prioritas |
| 2 | Lihat semua tugas | Tabel ASCII berisi sisa waktu dan status otomatis |
| 3 | Detail tugas | Tampilan kartu untuk satu tugas |
| 4 | Ubah status | Belum, Dikerjakan, Selesai |
| 5 | Edit tugas | Ubah data tugas yang sudah ada |
| 6 | Hapus tugas | Dengan konfirmasi (y/n) |
| 7 | Kabar hari ini | Ringkasan tugas mendesak dan tugas terlambat |
| 8 | Cari dan filter | Berdasarkan kata kunci, kategori, prioritas, atau status |
| 9 | Statistik | Jumlah tugas per status dan progres dalam bentuk bar |
| 10 | Penyimpanan | Data tersimpan di file JSON sehingga tidak hilang saat aplikasi ditutup |
 
## 4. Gambaran Tampilan Terminal
 
### 4.1 Menu Utama
 
```
+------------------------------------------------------+
| MENU UTAMA                                           |
+------------------------------------------------------+
|  [1] Tambah tugas baru                               |
|  [2] Lihat semua tugas                               |
|  [3] Ubah status tugas                               |
|  [4] Edit tugas                                      |
|  [5] Hapus tugas                                     |
|  [6] Kabar hari ini (pengingat)                      |
|  [7] Cari dan filter tugas                           |
|  [8] Statistik dan progres                           |
|  [0] Keluar                                          |
+------------------------------------------------------+
```
 
### 4.2 Daftar Tugas
 
```
+----+-----------------------+--------------+------------------+-----------+------------+
| ID | Judul                 | Deadline     | Sisa Waktu       | Prioritas | Status     |
+----+-----------------------+--------------+------------------+-----------+------------+
| 1  | Kirim Laporan Bulanan | 04 Des 17:00 | 3 hr 9 jam       | Tinggi    | Dikerjakan |
| 2  | Presentasi Proyek     | 02 Des 06:00 | 0 hr 22 jam      | Tinggi    | Belum      |
| 3  | Belanja Bulanan       | 08 Des 23:59 | 7 hr 15 jam      | Sedang    | Belum      |
| 4  | Bayar Tagihan Listrik | 30 Nov 23:59 | Lewat 0 hr 8 jam | Rendah    | Belum      |
| 5  | Rapikan Catatan Rapat | 10 Des 12:00 | Selesai          | Rendah    | Selesai    |
+----+-----------------------+--------------+------------------+-----------+------------+
```
 
### 4.3 Detail Tugas
 
```
+----------------------------------------------------------+
| DETAIL TUGAS #1                                          |
+----------------------------------------------------------+
| ID           : 1                                         |
| Judul        : Kirim Laporan Bulanan                     |
| Kategori     : Pekerjaan                                 |
| Deskripsi    : Kirim rekap keuangan dan lampiran PDF     |
| Deadline     : 04 Des 2026, 17:00                        |
| Sisa waktu   : 3 hr 9 jam (Aman)                         |
| Prioritas    : Tinggi                                    |
| Status       : Dikerjakan                                |
| Dibuat pada  : 26 Nov 2026                               |
+----------------------------------------------------------+
```
 
### 4.4 Kabar Hari Ini (Fitur Khas Pawarta)
 
```
+----------------------------------------------------------+
| KABAR DARI PAWARTA | Selasa, 01 Des 2026                 |
+----------------------------------------------------------+
| Tugas mendesak (sisa <= 24 jam):                         |
|   [!] #2 Presentasi Proyek ....... 0 hr 22 jam           |
|                                                          |
| Sudah lewat deadline:                                    |
|   [X] #4 Bayar Tagihan Listrik ... Lewat 0 hr 8 jam      |
+----------------------------------------------------------+
```
 
### 4.5 Statistik
 
```
+------------------------------------------------------+
| STATISTIK TUGAS                                      |
+------------------------------------------------------+
| Total tugas        : 5                               |
| Selesai            : 1                               |
| Dikerjakan         : 1                               |
| Belum dikerjakan   : 3                               |
| Terlambat          : 1                               |
| Progres keseluruhan: [####----------------] 20%      |
+------------------------------------------------------+
```
 
> Warna (opsional): status **Mendesak** dan **Terlambat** ditampilkan merah, **Mendekati** kuning, **Aman** hijau, memakai kode warna ANSI.
 
## 5. Pemetaan Data Setiap Tugas
 
Setiap tugas disimpan sebagai satu `dict` dengan data berikut.
 
| Field | Tipe data | Contoh | Keterangan |
|-------|-----------|--------|------------|
| `id` | int | `1` | Nomor unik, bertambah otomatis |
| `judul` | str | `"Kirim Laporan Bulanan"` | Wajib diisi |
| `deskripsi` | str | `"Kirim rekap keuangan"` | Boleh kosong |
| `kategori` | str | `"Pekerjaan"` | Pilihan: Pribadi, Pekerjaan, Proyek, Lainnya |
| `deadline` | str (`YYYY-MM-DD HH:MM`) | `"2026-12-04 17:00"` | Diubah ke `datetime` saat dihitung |
| `prioritas` | str | `"Tinggi"` | Pilihan: Tinggi, Sedang, Rendah |
| `status` | str | `"Dikerjakan"` | Pilihan: Belum, Dikerjakan, Selesai |
| `dibuat_pada` | str | `"2026-11-26 09:00"` | Terisi otomatis |
| `selesai_pada` | str / null | `null` | Terisi saat status menjadi Selesai |
 
Contoh isi file `data.json`:
 
```json
{
  "tugas": [
    {
      "id": 1,
      "judul": "Kirim Laporan Bulanan",
      "deskripsi": "Kirim rekap keuangan dan lampiran PDF",
      "kategori": "Pekerjaan",
      "deadline": "2026-12-04 17:00",
      "prioritas": "Tinggi",
      "status": "Dikerjakan",
      "dibuat_pada": "2026-11-26 09:00",
      "selesai_pada": null
    }
  ]
}
```
 
## 6. Aturan Status Otomatis
 
Status tenggat dihitung dari sisa waktu. Tugas yang sudah **Selesai** tidak dihitung lagi.
 
| Sisa waktu | Label | Warna |
|------------|-------|-------|
| Lebih dari 72 jam | Aman | Hijau |
| 24 sampai 72 jam | Mendekati | Kuning |
| 0 sampai 24 jam | Mendesak | Merah |
| Kurang dari 0 | Terlambat | Merah tebal |
 
## 7. Alur Aplikasi
 
```
Mulai
  |
  v
Muat data.json (jika belum ada, buat data kosong)
  |
  v
Tampilkan banner ASCII + Kabar Hari Ini
  |
  v
+--> Tampilkan Menu Utama
|         |
|         v
|    Baca pilihan pengguna
|         |
|    +----+-------------------------------+
|    |    |         |                     |
|    v    v         v                     v
|  Tambah Lihat   Ubah/Edit/       Statistik / Cari / Kabar
|  tugas  tugas   Hapus tugas
|    |    |         |                     |
|    +----+---------+---------------------+
|         |
|         v
|    Simpan ke data.json
|         |
+---------+   (ulangi sampai pilih [0] Keluar)
          |
          v
        Selesai
```
 
## 8. Pemetaan Materi Dasar Python
 
| Materi | Penerapan di Pawarta |
|--------|----------------------|
| **Variabel** | Menyimpan judul, deadline, nama file data, lebar tabel |
| **Tipe data** | `str` (judul), `int` (id), `float` (sisa jam), `bool` (tugas selesai atau belum), `dict` (satu tugas), `None` (belum selesai) |
| **Aritmatika** | Sisa jam, konversi ke hari dan jam (`//` dan `%`), persentase progres, id baru |
| **List** | Daftar tugas; hasil filter; menambah dan menghapus item |
| **Tuple** | Data tetap: `NAMA_HARI`, `NAMA_BULAN_SINGKAT`, `PRIORITAS`, `STATUS`, `KATEGORI` |
| **Perulangan** | Loop menu utama (`while`), menampilkan baris tabel (`for`), mencari tugas |
| **Pengkondisian** | Validasi input, menentukan status tenggat, menu `if/elif/else` |
| **Fungsi** | Memecah program menjadi bagian kecil yang bisa dipakai ulang |
 
Potongan kode inti sebagai gambaran:
 
```python
from datetime import datetime
 
# TUPLE: data tetap
PRIORITAS = ("Tinggi", "Sedang", "Rendah")
STATUS = ("Belum", "Dikerjakan", "Selesai")
 
# LIST berisi DICT: setiap tugas
daftar_tugas = []
 
def hitung_sisa(deadline_str):
    """Mengembalikan (hari, jam, terlambat)."""
    deadline = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
    selisih = int((deadline - datetime.now()).total_seconds())   # ARITMATIKA
    terlambat = selisih < 0
    total_jam = abs(selisih) // 3600
    return total_jam // 24, total_jam % 24, terlambat
 
def label_tenggat(deadline_str):
    hari, jam, terlambat = hitung_sisa(deadline_str)
    total_jam = hari * 24 + jam
    # PENGKONDISIAN
    if terlambat:
        return "Terlambat"
    elif total_jam <= 24:
        return "Mendesak"
    elif total_jam <= 72:
        return "Mendekati"
    else:
        return "Aman"
 
# PERULANGAN
for tugas in daftar_tugas:
    print(tugas["id"], tugas["judul"], label_tenggat(tugas["deadline"]))
```
 
## 9. Teknologi
 
| Bagian | Yang dipakai | Keterangan |
|--------|--------------|------------|
| Bahasa | Python 3.10+ | |
| Waktu | `datetime` (bawaan) | Menghitung sisa waktu |
| Penyimpanan | `json` dan `os` (bawaan) | Data disimpan ke `data.json` |
| Banner ASCII | `pyfiglet` (opsional) | Jika tidak terpasang, pakai banner teks tetap |
| Tabel dan kotak | Dibuat sendiri dengan perulangan dan `ljust()` | Murni materi dasar |
| Warna | Kode ANSI | Tanpa library tambahan |
 
Dengan begitu, hampir semuanya memakai modul bawaan Python. `pyfiglet` hanya bonus untuk huruf ASCII.
 
## 10. Struktur Folder
 
Versi sederhana (satu file, cocok untuk pengumpulan tugas):
 
```
pawarta/
|-- pawarta.py        # seluruh program
|-- data.json         # dibuat otomatis saat pertama kali dijalankan
|-- requirements.txt  # berisi: pyfiglet (opsional)
|-- README.md
```
 
Versi terpisah per bagian (lebih rapi untuk dikembangkan):
 
```
pawarta/
|-- pawarta.py        # titik masuk dan loop menu
|-- tampilan.py       # banner, kotak, tabel, warna
|-- tugas.py          # tambah, ubah, edit, hapus, cari, statistik
|-- waktu.py          # hitung sisa waktu dan status
|-- penyimpanan.py    # baca dan tulis data.json
|-- test_pawarta.py   # pengujian unit
|-- data.json         # dibuat otomatis saat pertama kali dijalankan
|-- requirements.txt  # berisi: pyfiglet (opsional)
|-- README.md
```
 
## 11. Validasi dan Penanganan Input
 
- Judul tugas tidak boleh kosong.
- Format deadline harus `YYYY-MM-DD HH:MM`; jika salah, pengguna diminta mengulang.
- Deadline di masa lalu menampilkan peringatan dan meminta konfirmasi.
- Prioritas, status, dan kategori dipilih dari daftar angka agar tidak salah ketik.
- Pilihan menu selain angka yang tersedia ditolak dengan pesan yang jelas.
- Hapus tugas selalu meminta konfirmasi `y/n`.
- Jika `data.json` rusak atau kosong, aplikasi membuat data baru, bukan berhenti.
## 12. Tahapan Pengerjaan
 
| Tahap | Pekerjaan | Materi yang dilatih |
|-------|-----------|---------------------|
| 1 | Banner, kotak, dan tabel ASCII | Variabel, string, perulangan |
| 2 | Tambah dan lihat tugas (data di memori) | List, dict, input |
| 3 | Hitung sisa waktu dan status otomatis | Aritmatika, pengkondisian |
| 4 | Ubah status, edit, dan hapus | Perulangan, pengkondisian, validasi |
| 5 | Simpan dan muat `data.json` | Fungsi, file |
| 6 | Kabar Hari Ini (pengingat tenggat) | List, perulangan, filter |
| 7 | Cari, filter, dan statistik | Perulangan, aritmatika |
| 8 | Warna ANSI dan penyempurnaan tampilan | Kreativitas |
| 9 | Uji coba dan dokumentasi | Pengujian |
 
## 13. Cara Menjalankan (Rencana)
 
```bash
# 1. Masuk ke folder project
cd pawarta
 
# 2. (Opsional) pasang pyfiglet untuk banner ASCII
pip install pyfiglet
 
# 3. Jalankan aplikasi
python pawarta.py
```
 
## 14. Skenario Demo
 
1. Buka aplikasi dan tunjukkan banner serta Kabar Hari Ini.
2. Tambah satu tugas baru dan tunjukkan datanya terisi lengkap.
3. Lihat daftar tugas dan jelaskan sisa waktu serta status otomatis.
4. Ubah status tugas menjadi Dikerjakan, lalu Selesai.
5. Buka Statistik dan tunjukkan bar progres.
6. Tutup aplikasi, buka lagi, dan tunjukkan data masih tersimpan.
7. Tunjukkan satu potongan kode (`hitung_sisa`) dan jelaskan materi dasar yang dipakai.
## 15. Rencana Pengembangan
 
- Versi web (Flask) dengan notifikasi web dan WhatsApp.
- Sinkronisasi dengan Google Tasks / Calendar.
- Tugas berulang (*recurring to-do*) dan pengingat otomatis.
- Ekspor daftar tugas ke CSV.
- Library tampilan `rich` untuk tabel dan warna yang lebih kaya.
## 16. Pengembang
 
- **Nama:** Muhamad Fauzaan
- **NIM:** 15260750
- **Program Studi:** Informatika
- **Universitas:** Universitas Bina Sarana Informatika (BSI), Kampus Cikampek
- **Kelas:** 15.1A.15
 
