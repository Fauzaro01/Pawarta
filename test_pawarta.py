"""Suite unit test untuk memverifikasi seluruh fitur inti Pawarta CLI."""

import ast
from datetime import datetime
import io
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import pawarta
import penyimpanan
import tampilan
import tugas
import waktu


class TestWaktu(unittest.TestCase):
    """Pengujian modul waktu.py."""

    def setUp(self):
        self.sekarang = datetime(2026, 12, 1, 8, 0)  # Selasa, 01 Des 2026 08:00

    def test_validasi_deadline(self):
        self.assertTrue(waktu.validasi_deadline("2026-12-04 17:00"))
        self.assertFalse(waktu.validasi_deadline("2026-1-4 7:0"))
        self.assertFalse(waktu.validasi_deadline("04-12-2026 17:00"))
        self.assertFalse(waktu.validasi_deadline("2026-02-30 10:00"))
        self.assertFalse(waktu.validasi_deadline(""))
        self.assertFalse(waktu.validasi_deadline(None))

    def test_deadline_rusak_dan_spasi_aman(self):
        self.assertEqual(waktu.hitung_sisa(" 2026-12-04 17:00 ", self.sekarang), (3, 9, False))
        self.assertEqual(waktu.label_tenggat("format-salah", "Belum", self.sekarang), "Tidak valid")
        self.assertEqual(waktu.format_sisa_waktu("format-salah", "Belum", self.sekarang), "-")

    def test_hitung_sisa_dan_label_tenggat(self):
        # Aman: > 72 jam (3 hr 9 jam = 81 jam)
        hari, jam, terlambat = waktu.hitung_sisa("2026-12-04 17:00", self.sekarang)
        self.assertEqual((hari, jam, terlambat), (3, 9, False))
        self.assertEqual(waktu.label_tenggat("2026-12-04 17:00", "Belum", self.sekarang), "Aman")

        # Mendekati: 48 jam
        self.assertEqual(
            waktu.label_tenggat("2026-12-03 08:00", "Dikerjakan", self.sekarang),
            "Mendekati",
        )

        # Mendesak: tepat 24 jam dan kurang dari 1 jam
        self.assertEqual(
            waktu.label_tenggat("2026-12-02 08:00", "Belum", self.sekarang),
            "Mendesak",
        )
        self.assertEqual(
            waktu.label_tenggat("2026-12-01 08:30", "Belum", self.sekarang),
            "Mendesak",
        )

        # Terlambat: 8 jam lewat
        hari_t, jam_t, is_late = waktu.hitung_sisa("2026-11-30 23:59", self.sekarang)
        self.assertEqual((hari_t, jam_t, is_late), (0, 8, True))
        self.assertEqual(
            waktu.label_tenggat("2026-11-30 23:59", "Belum", self.sekarang),
            "Terlambat",
        )

        # Selesai: tidak dihitung terlambat meski lewat deadline
        self.assertEqual(
            waktu.label_tenggat("2026-11-30 23:59", "Selesai", self.sekarang),
            "Selesai",
        )

    def test_format_tanggal_dan_sisa(self):
        self.assertEqual(waktu.format_deadline_singkat("2026-12-04 17:00"), "04 Des 17:00")
        self.assertEqual(waktu.format_deadline_lengkap("2026-12-04 17:00"), "04 Des 2026, 17:00")
        self.assertEqual(waktu.format_tanggal_saja("2026-11-26 09:00"), "26 Nov 2026")
        self.assertEqual(waktu.tanggal_hari_ini_teks(self.sekarang), "Selasa, 01 Des 2026")
        self.assertEqual(
            waktu.format_sisa_waktu("2026-12-04 17:00", "Belum", self.sekarang),
            "3 hr 9 jam",
        )
        self.assertEqual(
            waktu.format_sisa_waktu("2026-11-30 23:59", "Belum", self.sekarang),
            "Lewat 0 hr 8 jam",
        )
        self.assertEqual(
            waktu.format_sisa_waktu("2026-11-30 23:59", "Selesai", self.sekarang),
            "Selesai",
        )


class TestPenyimpanan(unittest.TestCase):
    """Pengujian modul penyimpanan.py termasuk pemulihan file kosong/rusak."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path_file = os.path.join(self.temp_dir.name, "data_uji.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_buat_otomatis_saat_file_belum_ada(self):
        data = penyimpanan.muat_data(self.path_file)
        self.assertEqual(data, {"tugas": []})
        self.assertTrue(os.path.exists(self.path_file))

    def test_pulih_dari_file_kosong(self):
        with open(self.path_file, "w", encoding="utf-8") as berkas:
            berkas.write("   ")
        data = penyimpanan.muat_data(self.path_file)
        self.assertEqual(data, {"tugas": []})

    def test_pulih_dari_json_rusak(self):
        with open(self.path_file, "w", encoding="utf-8") as berkas:
            berkas.write("{ini bukan json valid")
        data = penyimpanan.muat_data(self.path_file)
        self.assertEqual(data, {"tugas": []})

    def test_normalisasi_struktur_tidak_lengkap(self):
        with open(self.path_file, "w", encoding="utf-8") as berkas:
            json.dump(["bukan", "dict"], berkas)
        self.assertEqual(penyimpanan.muat_data(self.path_file), {"tugas": []})

    def test_simpan_dan_muat_ulang(self):
        data_awal = {
            "tugas": [{"id": 1, "judul": "Bayar Tagihan Listrik"}],
        }
        penyimpanan.simpan_data(data_awal, self.path_file)
        data_muat = penyimpanan.muat_data(self.path_file)
        self.assertEqual(data_muat, data_awal)

    def test_abaikan_key_lama_jadwal_saat_muat(self):
        with open(self.path_file, "w", encoding="utf-8") as berkas:
            json.dump(
                {
                    "tugas": [
                        {
                            "id": 1,
                            "judul": "Belanja Bulanan",
                            "mata_kuliah": "Algoritma",
                            "kategori": "Kuis",
                            "deadline": "2099-12-10 10:00",
                            "prioritas": "Tinggi",
                            "status": "Belum",
                        },
                        {
                            "id": 2,
                            "judul": "Rilis Aplikasi",
                            "kategori": "Proyek",
                            "deadline": "2099-12-11 10:00",
                            "prioritas": "Sedang",
                            "status": "Belum",
                        },
                    ],
                    "jadwal": [{"id": 1, "hari": "Senin"}],
                },
                berkas,
            )
        data = penyimpanan.muat_data(self.path_file)
        self.assertNotIn("jadwal", data)
        self.assertEqual(len(data["tugas"]), 2)
        self.assertNotIn("mata_kuliah", data["tugas"][0])
        self.assertEqual(data["tugas"][0]["kategori"], "Lainnya")
        self.assertEqual(data["tugas"][1]["kategori"], "Proyek")
        # Tugas hasil migrasi harus bisa difilter dengan kategori baru
        self.assertEqual(len(tugas.filter_tugas(data["tugas"], kategori="Lainnya")), 1)

    def test_pulih_dari_bytes_non_utf8(self):
        with open(self.path_file, "wb") as berkas:
            berkas.write(b"\xff\xfe\x00\x01")
        data = penyimpanan.muat_data(self.path_file)
        self.assertEqual(data, {"tugas": []})

    def test_data_korup_parsial_tidak_membuat_crash(self):
        with open(self.path_file, "w", encoding="utf-8") as berkas:
            json.dump(
                {
                    "tugas": [
                        "bukan_dict",
                        {"id": "abc", "judul": "Tanpa deadline"},
                        {"id": 2, "judul": "Deadline rusak", "deadline": "tidak-valid"},
                    ],
                },
                berkas,
            )
        data = penyimpanan.muat_data(self.path_file)
        self.assertEqual(len(data["tugas"]), 2)
        self.assertEqual(tugas.id_tugas_berikutnya(data["tugas"]), 3)
        stat = tugas.hitung_statistik(data["tugas"], datetime(2026, 12, 1, 8, 0))
        self.assertEqual(stat["total"], 2)
        kabar = pawarta.buat_kabar_hari_ini(data, datetime(2026, 12, 1, 8, 0))
        self.assertIn("KABAR DARI PAWARTA", kabar)


class TestTampilan(unittest.TestCase):
    """Pengujian modul tampilan.py untuk ANSI, kotak, tabel, dan progress bar."""

    def test_hapus_ansi_dan_panjang_tampil(self):
        teks_berwarna = tampilan.warnai("Terlambat", tampilan.MERAH_TEBAL)
        self.assertEqual(tampilan.hapus_ansi(teks_berwarna), "Terlambat")
        self.assertEqual(tampilan.panjang_tampil(teks_berwarna), len("Terlambat"))

    def test_kotak_dan_tabel_rata_dengan_ansi(self):
        kotak = tampilan.buat_kotak(
            "UJI KOTAK",
            [
                "Baris biasa",
                "Status: " + tampilan.warnai("Mendesak", tampilan.MERAH),
            ],
        )
        baris_kotak = kotak.splitlines()
        lebar_pertama = tampilan.panjang_tampil(baris_kotak[0])
        for baris in baris_kotak:
            self.assertEqual(tampilan.panjang_tampil(baris), lebar_pertama)

        tabel = tampilan.buat_tabel(
            ["ID", "Status"],
            [
                ["1", tampilan.warnai("Aman", tampilan.HIJAU)],
                ["2", tampilan.warnai("Terlambat", tampilan.MERAH_TEBAL)],
            ],
        )
        baris_tabel = tabel.splitlines()
        lebar_tabel = tampilan.panjang_tampil(baris_tabel[0])
        for baris in baris_tabel:
            self.assertEqual(tampilan.panjang_tampil(baris), lebar_tabel)

    def test_progress_bar(self):
        self.assertEqual(tampilan.buat_progress_bar(0), "[--------------------] 0%")
        self.assertEqual(tampilan.buat_progress_bar(20), "[####----------------] 20%")
        self.assertEqual(tampilan.buat_progress_bar(100), "[####################] 100%")
        self.assertEqual(tampilan.buat_progress_bar(-10), "[--------------------] 0%")
        self.assertEqual(tampilan.buat_progress_bar(150), "[####################] 100%")

    def test_banner_mengandung_tagline(self):
        banner = tampilan.buat_banner()
        self.assertIn("pembawa kabar untuk setiap tenggatmu", banner)

    def test_banner_fallback_dan_pyfiglet_mock(self):
        with patch.dict("sys.modules", {"pyfiglet": None}):
            banner_fallback = tampilan.buat_banner()
            self.assertIn(tampilan.BANNER_FALLBACK, banner_fallback)
            self.assertIn(tampilan.TAGLINE, banner_fallback)

        class _PalsuPyfiglet:
            @staticmethod
            def figlet_format(teks):
                return "FIGLET:" + teks + "\n"

        with patch.dict("sys.modules", {"pyfiglet": _PalsuPyfiglet}):
            banner_figlet = tampilan.buat_banner()
            self.assertIn("FIGLET:PAWARTA", banner_figlet)
            self.assertIn(tampilan.TAGLINE, banner_figlet)


class TestTugas(unittest.TestCase):
    """Pengujian modul tugas.py (CRUD, filter, detail, statistik, ringkasan tenggat)."""

    def setUp(self):
        self.sekarang = datetime(2026, 12, 1, 8, 0)
        self.daftar = []
        tugas.tambah_tugas_data(
            self.daftar,
            "Kirim Laporan Bulanan",
            "Rekap keuangan dan lampiran PDF",
            "Pekerjaan",
            "2026-12-04 17:00",
            "Tinggi",
            self.sekarang,
        )
        tugas.tambah_tugas_data(
            self.daftar,
            "Presentasi Proyek",
            "Slide 10 halaman",
            "Proyek",
            "2026-12-02 06:00",
            "Tinggi",
            self.sekarang,
        )
        tugas.tambah_tugas_data(
            self.daftar,
            "Bayar Tagihan Listrik",
            "",
            "Pribadi",
            "2026-11-30 23:59",
            "Rendah",
            self.sekarang,
        )

    def test_crud_tugas(self):
        self.assertEqual(len(self.daftar), 3)
        self.assertEqual(self.daftar[0]["id"], 1)
        self.assertEqual(self.daftar[0]["status"], "Belum")
        self.assertIsNone(self.daftar[0]["selesai_pada"])
        self.assertNotIn("mata_kuliah", self.daftar[0])

        # Ubah status -> Selesai -> tetap Selesai (timestamp dipertahankan) -> Dikerjakan
        tugas.ubah_status_data(self.daftar, 1, "Selesai", self.sekarang)
        self.assertEqual(self.daftar[0]["status"], "Selesai")
        self.assertEqual(self.daftar[0]["selesai_pada"], "2026-12-01 08:00")

        waktu_nanti = datetime(2026, 12, 2, 15, 30)
        tugas.ubah_status_data(self.daftar, 1, "Selesai", waktu_nanti)
        self.assertEqual(self.daftar[0]["selesai_pada"], "2026-12-01 08:00")

        tugas.ubah_status_data(self.daftar, 1, "Dikerjakan", self.sekarang)
        self.assertEqual(self.daftar[0]["status"], "Dikerjakan")
        self.assertIsNone(self.daftar[0]["selesai_pada"])

        # Edit
        hasil_edit = tugas.edit_tugas_data(
            self.daftar, 2, judul="Presentasi Final", kategori="Lainnya", prioritas="Sedang"
        )
        self.assertIsNotNone(hasil_edit)
        self.assertEqual(hasil_edit["judul"], "Presentasi Final")
        self.assertEqual(hasil_edit["kategori"], "Lainnya")
        self.assertEqual(hasil_edit["prioritas"], "Sedang")

        # Hapus & ID berikutnya tidak bentrok
        self.assertTrue(tugas.hapus_tugas_data(self.daftar, 2))
        self.assertFalse(tugas.hapus_tugas_data(self.daftar, 99))
        baru = tugas.tambah_tugas_data(
            self.daftar,
            "Servis Motor",
            "Ganti oli rutin",
            "Pribadi",
            "2026-12-10 10:00",
            "Sedang",
            self.sekarang,
        )
        self.assertEqual(baru["id"], 4)

    def test_filter_tugas(self):
        self.assertEqual(len(tugas.filter_tugas(self.daftar, kata_kunci="laporan")), 1)
        self.assertEqual(len(tugas.filter_tugas(self.daftar, kategori="Pribadi")), 1)
        self.assertEqual(len(tugas.filter_tugas(self.daftar, kategori="pekerjaan")), 1)
        self.assertEqual(len(tugas.filter_tugas(self.daftar, prioritas="Tinggi")), 2)
        self.assertEqual(len(tugas.filter_tugas(self.daftar, status="Belum")), 3)
        self.assertEqual(len(tugas.filter_tugas(self.daftar, kata_kunci="tidakada")), 0)

    def test_detail_tugas_umum_tanpa_mata_kuliah(self):
        keluaran = io.StringIO()
        with patch("sys.stdout", new=keluaran):
            tugas.tampilkan_detail_tugas(self.daftar[0], self.sekarang)
        teks = tampilan.hapus_ansi(keluaran.getvalue())
        self.assertIn("DETAIL TUGAS #1", teks)
        self.assertIn("Kategori     : Pekerjaan", teks)
        self.assertNotIn("Mata kuliah", teks)

    def test_nilai_none_dan_dict_parsial_tidak_membuat_crash(self):
        tugas_none = {
            "id": 1,
            "judul": None,
            "deskripsi": None,
            "kategori": None,
            "deadline": None,
            "prioritas": None,
            "status": None,
            "dibuat_pada": None,
        }
        self.assertEqual(tugas.filter_tugas([tugas_none], kata_kunci="uji"), [])
        self.assertEqual(tugas.filter_tugas([tugas_none], kategori="Pribadi"), [])
        self.assertEqual(waktu.format_deadline_singkat(None), "")
        self.assertEqual(waktu.format_deadline_lengkap(None), "")
        self.assertEqual(waktu.format_tanggal_saja(None), "")

        keluaran = io.StringIO()
        with patch("sys.stdout", new=keluaran):
            tugas.tampilkan_tabel_tugas([tugas_none], self.sekarang)
            tugas.tampilkan_detail_tugas(tugas_none, self.sekarang)
        teks = tampilan.hapus_ansi(keluaran.getvalue())
        self.assertIn("DETAIL TUGAS #1", teks)
        self.assertNotIn("None", teks)

        # Dict parsial tanpa key 'status' dan 'judul' di menu ubah status & hapus
        data_parsial = {"tugas": [{"id": 2}]}
        with patch("builtins.input", side_effect=["2", "2"]), patch("sys.stdout", new=io.StringIO()):
            berubah = tugas.menu_ubah_status(data_parsial)
        self.assertTrue(berubah)
        self.assertEqual(data_parsial["tugas"][0]["status"], "Dikerjakan")

        with patch("builtins.input", side_effect=["2", "n"]), patch("sys.stdout", new=io.StringIO()):
            terhapus = tugas.menu_hapus_tugas(data_parsial)
        self.assertFalse(terhapus)

    def test_statistik_dan_ringkasan_tenggat(self):
        tugas.ubah_status_data(self.daftar, 1, "Dikerjakan", self.sekarang)
        stat = tugas.hitung_statistik(self.daftar, self.sekarang)
        self.assertEqual(stat["total"], 3)
        self.assertEqual(stat["selesai"], 0)
        self.assertEqual(stat["dikerjakan"], 1)
        self.assertEqual(stat["belum"], 2)
        self.assertEqual(stat["terlambat"], 1)

        mendesak, terlambat = tugas.ambil_ringkasan_tenggat(self.daftar, self.sekarang)
        self.assertEqual([t["id"] for t in mendesak], [2])
        self.assertEqual([t["id"] for t in terlambat], [3])

        # Tandai tugas terlambat (#3) menjadi Selesai -> tidak lagi terlambat
        tugas.ubah_status_data(self.daftar, 3, "Selesai", self.sekarang)
        stat2 = tugas.hitung_statistik(self.daftar, self.sekarang)
        self.assertEqual(stat2["selesai"], 1)
        self.assertEqual(stat2["terlambat"], 0)
        self.assertAlmostEqual(stat2["persentase"], 33.333333, places=3)

        # Daftar kosong
        stat_kosong = tugas.hitung_statistik([], self.sekarang)
        self.assertEqual(stat_kosong["total"], 0)
        self.assertEqual(stat_kosong["persentase"], 0.0)


class TestAlurCLIDanGayaKode(unittest.TestCase):
    """Pengujian integrasi alur CLI Pawarta dan kepatuhan gaya kode dasar Python."""

    def test_kabar_hari_ini_fokus_todos(self):
        sekarang = datetime(2026, 12, 1, 8, 0)  # Selasa
        data = penyimpanan.buat_data_kosong()
        tugas.tambah_tugas_data(
            data["tugas"], "Presentasi Proyek", "", "Proyek", "2026-12-02 07:00", "Tinggi", sekarang
        )
        tugas.tambah_tugas_data(
            data["tugas"], "Bayar Tagihan", "", "Pribadi", "2026-11-30 20:00", "Rendah", sekarang
        )

        teks = tampilan.hapus_ansi(pawarta.buat_kabar_hari_ini(data, sekarang))
        self.assertIn("KABAR DARI PAWARTA | Selasa, 01 Des 2026", teks)
        self.assertIn("Presentasi Proyek", teks)
        self.assertIn("Bayar Tagihan", teks)
        self.assertNotIn("Jadwal", teks)

    def test_sesi_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            masukan_pengguna = [
                # Menu [1] Tambah tugas (uji validasi judul kosong & deadline salah)
                "1",
                "",                     # judul kosong -> ditolak
                "Rapikan Workspace",    # judul valid
                "Susun file proyek",    # deskripsi
                "2",                    # kategori: Pekerjaan
                "salah-format",         # deadline salah -> ditolak
                "2099-12-20 17:00",     # deadline masa depan
                "1",                    # prioritas: Tinggi
                "",                     # tekan Enter lanjut
                # Menu [2] Lihat semua tugas + buka Detail Tugas #1 lalu kembali
                "2",
                "1",                    # lihat detail ID 1
                "",                     # kembali ke menu utama
                # Menu [3] Ubah status tugas #1 -> Selesai
                "3",
                "1",
                "3",                    # Selesai
                "",                     # tekan Enter lanjut
                # Menu [6] Kabar hari ini
                "6",
                "",                     # tekan Enter lanjut
                # Menu [7] Cari dan filter tugas (filter kategori) + buka Detail Tugas #1
                "7",
                "2",                    # filter berdasarkan kategori
                "2",                    # Pekerjaan
                "1",                    # lihat detail ID 1
                "",                     # kembali
                # Menu [8] Statistik
                "8",
                "",                     # Enter lanjut
                # Pilihan tidak valid (termasuk 9 yang dulu ada)
                "9",
                "",                     # Enter lanjut
                # Menu [0] Keluar
                "0",
            ]

            keluaran = io.StringIO()
            with patch("builtins.input", side_effect=masukan_pengguna), \
                 patch("sys.stdout", new=keluaran), \
                 patch("tampilan.bersihkan_layar"), \
                 patch("tampilan.aktifkan_warna_windows"):
                pawarta.jalankan_aplikasi(path_json)

            teks_out = tampilan.hapus_ansi(keluaran.getvalue())
            self.assertIn("DETAIL TUGAS #1", teks_out)
            self.assertIn("Rapikan Workspace", teks_out)
            self.assertIn("STATISTIK TUGAS", teks_out)
            self.assertIn("100%", teks_out)
            self.assertIn("Pilihan menu tidak tersedia", teks_out)

            # Verifikasi data benar-benar tersimpan ke JSON
            data_tersimpan = penyimpanan.muat_data(path_json)
            self.assertEqual(len(data_tersimpan["tugas"]), 1)
            self.assertEqual(data_tersimpan["tugas"][0]["kategori"], "Pekerjaan")
            self.assertEqual(data_tersimpan["tugas"][0]["status"], "Selesai")
            self.assertIsNotNone(data_tersimpan["tugas"][0]["selesai_pada"])
            self.assertNotIn("jadwal", data_tersimpan)

    def test_interaksi_edit_hapus_dan_deadline_lampau(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            masukan_pengguna = [
                # Menu [1] Tambah tugas dengan deadline masa lalu (tolak dulu, lalu terima)
                "1",
                "Bayar Internet",
                "",
                "1",                    # Pribadi
                "2020-01-01 10:00",     # masa lalu -> konfirmasi
                "n",                    # tolak
                "2020-01-02 10:00",     # masa lalu lagi -> konfirmasi
                "y",                    # terima
                "2",                    # Sedang
                "",                     # Enter lanjut
                # Menu [4] Edit tugas #1 (ubah judul saja, sisanya Enter)
                "4",
                "1",
                "Bayar Internet Bulanan",  # judul baru
                "",                        # pertahankan deskripsi
                "",                        # pertahankan kategori
                "",                        # pertahankan deadline
                "",                        # pertahankan prioritas
                "",                        # Enter lanjut
                # Menu [5] Hapus tugas #1: batal (n), lalu hapus (y)
                "5",
                "1",
                "n",                    # batal
                "",                     # Enter lanjut
                "5",
                "1",
                "y",                    # hapus
                "",                     # Enter lanjut
                # Keluar
                "0",
            ]

            keluaran = io.StringIO()
            with patch("builtins.input", side_effect=masukan_pengguna), \
                 patch("sys.stdout", new=keluaran), \
                 patch("tampilan.bersihkan_layar"), \
                 patch("tampilan.aktifkan_warna_windows"):
                pawarta.jalankan_aplikasi(path_json)

            teks_out = tampilan.hapus_ansi(keluaran.getvalue())
            self.assertIn("Deadline yang dimasukkan sudah lewat", teks_out)
            self.assertIn("Penghapusan dibatalkan", teks_out)

            data_tersimpan = penyimpanan.muat_data(path_json)
            self.assertEqual(len(data_tersimpan["tugas"]), 0)

    def test_edit_kosongkan_deskripsi_dan_ctrl_c(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            data_awal = penyimpanan.buat_data_kosong()
            tugas.tambah_tugas_data(
                data_awal["tugas"],
                "Tugas Awal",
                "Catatan lama",
                "Pribadi",
                "2099-12-20 17:00",
                "Tinggi",
            )
            penyimpanan.simpan_data(data_awal, path_json)

            masukan = [
                # Edit tugas #1: kosongkan deskripsi pakai '-'
                "4",
                "1",
                "",
                "-",
                "",
                "",
                "",
                "",
                # Masuk menu [1] lalu tekan Ctrl+C -> harus keluar rapi dan tersimpan
                "1",
                KeyboardInterrupt(),
            ]

            keluaran = io.StringIO()
            with patch("builtins.input", side_effect=masukan), \
                 patch("sys.stdout", new=keluaran), \
                 patch("tampilan.bersihkan_layar"), \
                 patch("tampilan.aktifkan_warna_windows"):
                pawarta.jalankan_aplikasi(path_json)

            data_akhir = penyimpanan.muat_data(path_json)
            self.assertEqual(data_akhir["tugas"][0]["deskripsi"], "")
            self.assertIn("Data tersimpan", tampilan.hapus_ansi(keluaran.getvalue()))

    def test_modul_aplikasi_tanpa_class_tanpa_type_hints_dan_tanpa_kuliah(self):
        modul_aplikasi = [
            "pawarta.py",
            "tampilan.py",
            "tugas.py",
            "waktu.py",
            "penyimpanan.py",
        ]
        folder = os.path.dirname(os.path.abspath(__file__))
        self.assertFalse(os.path.exists(os.path.join(folder, "jadwal.py")))

        kata_terlarang = ("jadwal", "kuliah", "mata_kuliah", "matkul", "kuis", "ujian", "belajar")

        for nama in modul_aplikasi:
            path_modul = os.path.join(folder, nama)
            with open(path_modul, "r", encoding="utf-8") as berkas:
                isi = berkas.read()

            isi_lower = isi.lower()
            for kata in kata_terlarang:
                self.assertNotIn(
                    kata,
                    isi_lower,
                    msg="Ditemukan kata '" + kata + "' di " + nama,
                )

            pohon = ast.parse(isi, filename=nama)
            for node in ast.walk(pohon):
                self.assertNotIsInstance(
                    node,
                    ast.ClassDef,
                    msg="Ditemukan class di " + nama + ", padahal harus tanpa OOP.",
                )
                self.assertNotIsInstance(
                    node,
                    ast.AnnAssign,
                    msg="Ditemukan variable type hint di " + nama,
                )
                if isinstance(node, ast.FunctionDef):
                    self.assertIsNone(
                        node.returns,
                        msg="Ditemukan return type hint di " + nama + ":" + node.name,
                    )
                    for arg in node.args.args:
                        self.assertIsNone(
                            arg.annotation,
                            msg="Ditemukan arg type hint di " + nama + ":" + node.name,
                        )


if __name__ == "__main__":
    unittest.main()
