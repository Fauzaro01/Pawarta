"""Modul penyimpanan untuk membaca dan menulis file data.json."""

import json
import os

NAMA_FILE_DEFAULT = "data.json"

# TUPLE: daftar field dan kategori yang valid untuk tugas umum
FIELD_TUGAS_VALID = (
    "id",
    "judul",
    "deskripsi",
    "kategori",
    "deadline",
    "prioritas",
    "status",
    "dibuat_pada",
    "selesai_pada",
)
KATEGORI_VALID = ("Pribadi", "Pekerjaan", "Proyek", "Lainnya")


def buat_data_kosong():
    """Mengembalikan struktur data kosong baru untuk Pawarta."""
    return {
        "tugas": [],
    }


def _bersihkan_item_tugas(item):
    """Menyaring field tugas agar hanya menyimpan field skema yang valid."""
    item_bersih = {}
    for kunci in FIELD_TUGAS_VALID:
        if kunci in item:
            item_bersih[kunci] = item[kunci]

    if "kategori" in item_bersih and item_bersih["kategori"] not in KATEGORI_VALID:
        item_bersih["kategori"] = "Lainnya"

    return item_bersih


def _saring_daftar_dict(daftar):
    """Menyaring elemen list agar hanya menyimpan item bertipe dict yang sudah dinormalisasi."""
    if not isinstance(daftar, list):
        return []
    hasil = []
    for item in daftar:
        if isinstance(item, dict):
            hasil.append(_bersihkan_item_tugas(item))
    return hasil


def _validasi_struktur(data):
    """Memastikan struktur data berupa dict dengan list 'tugas'."""
    if not isinstance(data, dict):
        return buat_data_kosong()

    daftar_tugas = _saring_daftar_dict(data.get("tugas"))

    return {
        "tugas": daftar_tugas,
    }


def muat_data(nama_file=NAMA_FILE_DEFAULT):
    """Memuat data dari file JSON. Jika belum ada, kosong, atau rusak, buat data baru."""
    if not os.path.exists(nama_file):
        data_baru = buat_data_kosong()
        simpan_data(data_baru, nama_file)
        return data_baru

    try:
        with open(nama_file, "r", encoding="utf-8") as berkas:
            isi = berkas.read().strip()
            if not isi:
                data_baru = buat_data_kosong()
                simpan_data(data_baru, nama_file)
                return data_baru
            data = json.loads(isi)
            return _validasi_struktur(data)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        data_baru = buat_data_kosong()
        simpan_data(data_baru, nama_file)
        return data_baru


def simpan_data(data, nama_file=NAMA_FILE_DEFAULT):
    """Menyimpan dict data ke file JSON dengan format rapi."""
    data_aman = _validasi_struktur(data)
    with open(nama_file, "w", encoding="utf-8") as berkas:
        json.dump(data_aman, berkas, indent=2, ensure_ascii=False)
