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
| 1 | Tambah tugas | Input judul, deskripsi, deadline, prioritas |
| 2 | Lihat semua tugas | Tabel ASCII berisi sisa waktu dan status otomatis |
| 3 | Detail tugas | Tampilan kartu untuk satu tugas |
| 4 | Ubah status | Belum, Dikerjakan, Selesai |
| 5 | Edit tugas | Ubah data tugas yang sudah ada |
| 6 | Hapus tugas | Dengan konfirmasi (y/n) |
| 7 | Mode AI (Gemini Live) | Perintah suara interaktif untuk membaca, menambah, mengubah, dan menghapus tugas |
| 8 | Kabar hari ini | Ringkasan tugas mendesak dan terlambat saat aplikasi dibuka |
| 9 | Penyimpanan | Data tersimpan di file JSON sehingga tidak hilang saat aplikasi ditutup |
 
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
|  [6] Mode AI (Gemini Live)                           |
|  [0] Keluar                                          |
+------------------------------------------------------+
```
 
### 4.2 Daftar Tugas

```
+----+-----------------------+------------------+------------------+-----------+------------+
| ID | Judul                 | Deadline         | Sisa Waktu       | Prioritas | Status     |
+----+-----------------------+------------------+------------------+-----------+------------+
| 1  | Kirim Laporan Bulanan | 2026-12-04 17:00 | 3 hr 9 jam       | Tinggi    | Dikerjakan |
| 2  | Presentasi Proyek     | 2026-12-02 06:00 | 0 hr 22 jam      | Tinggi    | Belum      |
| 3  | Belanja Bulanan       | 2026-12-08 23:59 | 7 hr 15 jam      | Sedang    | Belum      |
| 4  | Bayar Tagihan Listrik | 2026-11-30 23:59 | Lewat 0 hr 8 jam | Rendah    | Belum      |
| 5  | Rapikan Catatan Rapat | 2026-12-10 12:00 | Selesai          | Rendah    | Selesai    |
+----+-----------------------+------------------+------------------+-----------+------------+
```

### 4.3 Detail Tugas

```
+----------------------------------------------------------+
| DETAIL TUGAS #1                                          |
+----------------------------------------------------------+
| ID           : 1                                         |
| Judul        : Kirim Laporan Bulanan                     |
| Deskripsi    : Kirim rekap keuangan dan lampiran PDF     |
| Deadline     : 2026-12-04 17:00                          |
| Sisa waktu   : 3 hr 9 jam (Aman)                         |
| Prioritas    : Tinggi                                    |
| Status       : Dikerjakan                                |
| Dibuat pada  : 2026-11-26 09:00                          |
+----------------------------------------------------------+
```

### 4.4 Kabar Hari Ini (Fitur Khas Pawarta)

```
+----------------------------------------------------------+
| KABAR DARI PAWARTA | 01-12-2026                          |
+----------------------------------------------------------+
| Tugas mendesak (sisa <= 24 jam):                         |
|   [!] #2 Presentasi Proyek (0 hr 22 jam)                 |
|                                                          |
| Sudah lewat deadline:                                    |
|   [X] #4 Bayar Tagihan Listrik (Lewat 0 hr 8 jam)        |
+----------------------------------------------------------+
```
 
## 5. Pemetaan Data Setiap Tugas
 
Setiap tugas disimpan sebagai satu `dict` dengan data berikut.
 
| Field | Tipe data | Contoh | Keterangan |
|-------|-----------|--------|------------|
| `id` | int | `1` | Nomor unik, bertambah otomatis |
| `judul` | str | `"Kirim Laporan Bulanan"` | Wajib diisi |
| `deskripsi` | str | `"Kirim rekap keuangan"` | Boleh kosong |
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

| Sisa waktu | Label |
|------------|-------|
| Lebih dari 72 jam | Aman |
| 24 sampai 72 jam | Mendekati |
| 0 sampai 24 jam | Mendesak |
| Kurang dari 0 | Terlambat |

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
|    +----+-------------------+----------------+
|    |    |                   |                |
|    v    v                   v                v
|  Tambah Lihat          Ubah/Edit/        Mode AI
|  tugas  tugas          Hapus tugas    (Gemini Live)
|    |    |                   |                |
|    +----+-------------------+----------------+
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
| **Tipe data** | `str` (judul), `int` (id), `bool` (terlambat atau tidak), `dict` (satu tugas), `None` (belum selesai) |
| **Aritmatika** | Sisa jam, konversi ke hari dan jam (`//` dan `%`), id baru |
| **List** | Daftar tugas; menambah, mencari, dan menghapus item |
| **Tuple** | Data tetap: `PRIORITAS`, `STATUS` |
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
| Bahasa | Python 3.11+ | Disarankan 3.11/3.12 jika memakai `pyaudio` di Windows |
| Waktu | `datetime` (bawaan) | Menghitung sisa waktu |
| Penyimpanan | `json` dan `os` (bawaan) | Data disimpan ke `data.json` |
| Banner ASCII | `pyfiglet` (opsional) | Jika tidak terpasang, pakai banner teks tetap |
| Mode AI (Suara) | `google-genai`, `pyaudio`, `python-dotenv` (opsional) | Dipakai hanya di menu `[6] Mode AI (Gemini Live)` |
| Tabel dan kotak | Dibuat sendiri dengan perulangan dan `ljust()` | Murni materi dasar |

Menu `[1]`–`[5]` berjalan murni dengan modul bawaan Python. Library di `requirements.txt` hanya dibutuhkan untuk banner `pyfiglet` dan Mode AI (`[6]`).

## 10. Struktur Folder

```
pawarta/
|-- pawarta.py        # program utama dan menu CLI
|-- gemini_live.py    # modul Mode AI (Gemini Live) via suara
|-- test_pawarta.py   # pengujian unit
|-- .env.example      # contoh konfigurasi GEMINI_API_KEY
|-- .env              # dibuat otomatis saat menyimpan API key (diabaikan Git)
|-- data.json         # dibuat otomatis saat pertama kali dijalankan
|-- requirements.txt  # dependensi opsional (pyfiglet & Mode AI)
|-- README.md
```
 
## 11. Validasi dan Penanganan Input
 
- Judul tugas tidak boleh kosong.
- Format deadline harus `YYYY-MM-DD HH:MM`; jika salah, pengguna diminta mengulang.
- Deadline di masa lalu menampilkan peringatan dan meminta konfirmasi.
- Prioritas dan status dipilih dari daftar angka agar tidak salah ketik.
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
| 6 | Kabar Hari Ini (pengingat tenggat) | List, perulangan |
| 7 | Mode AI (Gemini Live) dengan tool calling & `.env` | Fungsi, async, API |
| 8 | Uji coba dan dokumentasi | Pengujian (`unittest`) |

## 13. Cara Menjalankan

```powershell
# 1. Masuk ke folder project
cd Pawarta

# 2. Jalankan langsung (menu 1-5 tanpa library tambahan)
python pawarta.py
```

Jika ingin mengaktifkan **Mode AI (Gemini Live)** dan banner `pyfiglet`:

```powershell
# 1. Buat & aktifkan virtual environment (disarankan Python 3.11)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Pasang dependensi opsional
pip install -r requirements.txt

# 3. Jalankan aplikasi (API key bisa diisi lewat .env atau langsung saat diminta)
python pawarta.py
```

Untuk menjalankan pengujian unit:

```powershell
python -m unittest discover -v
```

## 14. Skenario Demo

1. Buka aplikasi dan tunjukkan banner serta Kabar Hari Ini.
2. Tambah satu tugas baru dan tunjukkan datanya terisi lengkap.
3. Lihat daftar tugas, buka detail tugas lewat ID, dan jelaskan sisa waktu serta status otomatis.
4. Ubah status tugas menjadi Dikerjakan, lalu Selesai.
5. Buka menu `[6] Mode AI (Gemini Live)` dan perintahkan AI lewat suara untuk membaca atau menambah tugas.
6. Tutup aplikasi, buka lagi, dan tunjukkan data masih tersimpan di `data.json`.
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
 
