"""Pengujian unit dan integrasi untuk Pawarta CLI (versi 1 file)."""

import ast
from datetime import datetime
import io
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import pawarta
import gemini_live


class TestPawarta(unittest.TestCase):
    def setUp(self):
        self.sekarang = datetime(2026, 12, 1, 8, 0)

    def test_validasi_dan_hitung_sisa(self):
        self.assertTrue(pawarta.validasi_deadline("2026-12-04 17:00"))
        self.assertFalse(pawarta.validasi_deadline("2026-13-01 10:00"))
        self.assertFalse(pawarta.validasi_deadline("bukan-tanggal"))

        hari, jam, terlambat = pawarta.hitung_sisa("2026-12-04 17:00", self.sekarang)
        self.assertEqual((hari, jam, terlambat), (3, 9, False))
        self.assertEqual(pawarta.label_tenggat("2026-12-04 17:00", "Belum", self.sekarang), "Aman")
        self.assertEqual(pawarta.label_tenggat("2026-12-02 10:00", "Belum", self.sekarang), "Mendekati")
        self.assertEqual(pawarta.label_tenggat("2026-12-02 06:00", "Belum", self.sekarang), "Mendesak")
        self.assertEqual(pawarta.label_tenggat("2026-11-30 23:59", "Belum", self.sekarang), "Terlambat")
        self.assertEqual(pawarta.label_tenggat("2026-11-30 23:59", "Selesai", self.sekarang), "Selesai")

    def test_penyimpanan_dan_pemulihan_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")

            # Belum ada -> buat otomatis
            data = pawarta.muat_data(path_json)
            self.assertEqual(data, {"tugas": []})
            self.assertTrue(os.path.exists(path_json))

            # Simpan & muat ulang
            data["tugas"].append({"id": 1, "judul": "Tes", "status": "Belum"})
            pawarta.simpan_data(data, path_json)
            self.assertEqual(len(pawarta.muat_data(path_json)["tugas"]), 1)

            # JSON rusak -> pulih otomatis
            with open(path_json, "w", encoding="utf-8") as berkas:
                berkas.write("{rusak")
            self.assertEqual(pawarta.muat_data(path_json), {"tugas": []})

            # Byte non-UTF8 -> pulih otomatis
            with open(path_json, "wb") as berkas:
                berkas.write(b"\xff\xfe\x00\x01")
            self.assertEqual(pawarta.muat_data(path_json), {"tugas": []})

    def test_kabar_hari_ini(self):
        daftar = [
            {
                "id": 1,
                "judul": "Presentasi",
                "deskripsi": "",
                "deadline": "2026-12-02 06:00",
                "prioritas": "Tinggi",
                "status": "Belum",
                "dibuat_pada": "2026-11-26 09:00",
                "selesai_pada": None,
            },
            {
                "id": 2,
                "judul": "Bayar Tagihan",
                "deskripsi": "",
                "deadline": "2026-11-30 23:59",
                "prioritas": "Sedang",
                "status": "Dikerjakan",
                "dibuat_pada": "2026-11-26 09:00",
                "selesai_pada": None,
            },
            {
                "id": 3,
                "judul": "Selesai Lama",
                "deskripsi": "",
                "deadline": "2026-11-20 10:00",
                "prioritas": "Rendah",
                "status": "Selesai",
                "dibuat_pada": "2026-11-10 09:00",
                "selesai_pada": "2026-11-19 10:00",
            },
        ]

        out_kabar = io.StringIO()
        with patch("sys.stdout", new=out_kabar):
            pawarta.tampilkan_kabar_hari_ini(daftar, self.sekarang)
        teks_kabar = out_kabar.getvalue()
        self.assertIn("KABAR DARI PAWARTA", teks_kabar)
        self.assertIn("Presentasi", teks_kabar)
        self.assertIn("Bayar Tagihan", teks_kabar)
        self.assertNotIn("Selesai Lama", teks_kabar)

    def test_sesi_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            masukan = [
                # [1] Tambah tugas
                "1",
                "",                     # judul kosong -> ditolak
                "Rapikan Workspace",    # judul valid
                "Susun file proyek",    # deskripsi
                "salah-format",         # deadline salah -> ditolak
                "2099-12-20 17:00",     # deadline valid
                "1",                    # Tinggi
                "",                     # Enter lanjut
                # [2] Lihat semua tugas + detail ID 1
                "2",
                "1",
                "",
                # [3] Ubah status tugas #1 -> Selesai
                "3",
                "1",
                "3",
                "",
                # [4] Edit tugas #1 (kosongkan deskripsi dengan '-')
                "4",
                "1",
                "",
                "-",
                "",
                "",
                "",
                # [6] Mode AI (mock)
                "6",
                "",
                # Pilihan tidak valid (7 tidak ada)
                "7",
                "",
                # [5] Hapus tugas #1 -> batal lalu konfirmasi
                "5",
                "1",
                "n",
                "",
                "5",
                "1",
                "y",
                "",
                # [0] Keluar
                "0",
            ]

            keluaran = io.StringIO()
            with patch("builtins.input", side_effect=masukan), \
                 patch("sys.stdout", new=keluaran), \
                 patch("pawarta.bersihkan_layar"), \
                 patch("gemini_live.jalankan_mode_ai") as mock_ai:
                pawarta.jalankan_aplikasi(path_json)

            mock_ai.assert_called_once()

            teks_out = keluaran.getvalue()
            self.assertIn("DETAIL TUGAS #1", teks_out)
            self.assertIn("Pilihan tidak tersedia", teks_out)
            self.assertIn("Penghapusan dibatalkan", teks_out)
            self.assertEqual(pawarta.muat_data(path_json)["tugas"], [])

    def test_ctrl_c_menyimpan_data(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            masukan = ["1", KeyboardInterrupt()]
            keluaran = io.StringIO()
            with patch("builtins.input", side_effect=masukan), \
                 patch("sys.stdout", new=keluaran), \
                 patch("pawarta.bersihkan_layar"):
                pawarta.jalankan_aplikasi(path_json)

            self.assertIn("Data tersimpan", keluaran.getvalue())
            self.assertTrue(os.path.exists(path_json))

    def test_tanpa_class_dan_type_hints(self):
        for nama_file in ("pawarta.py", "gemini_live.py"):
            path_file = os.path.join(os.path.dirname(__file__), nama_file)
            with open(path_file, "r", encoding="utf-8") as berkas:
                pohon = ast.parse(berkas.read(), filename=nama_file)

            for node in ast.walk(pohon):
                self.assertNotIsInstance(node, ast.ClassDef)
                self.assertNotIsInstance(node, ast.AnnAssign)
                if isinstance(node, ast.FunctionDef):
                    self.assertIsNone(node.returns)
                    for arg in node.args.args:
                        self.assertIsNone(arg.annotation)

    def test_gemini_live_tools_crud_dan_validasi(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_json = os.path.join(temp_dir, "data.json")
            data = pawarta.muat_data(path_json)

            # Tambah tugas via tool
            hasil_tambah = gemini_live.jalankan_tool_pawarta(
                "tambah_tugas",
                {
                    "judul": "Belajar Asyncio",
                    "deadline": "2099-12-25 18:00",
                    "prioritas": "Tinggi",
                    "deskripsi": "Latihan Gemini Live",
                },
                data,
                path_json,
            )
            self.assertTrue(hasil_tambah["berhasil"])
            self.assertEqual(len(pawarta.muat_data(path_json)["tugas"]), 1)

            # Lihat semua & detail
            hasil_lihat = gemini_live.jalankan_tool_pawarta("lihat_semua_tugas", {}, data, path_json)
            self.assertEqual(hasil_lihat["jumlah"], 1)
            hasil_detail = gemini_live.jalankan_tool_pawarta(
                "lihat_detail_tugas", {"id_tugas": 1}, data, path_json
            )
            self.assertEqual(hasil_detail["tugas"]["judul"], "Belajar Asyncio")

            # Ubah status & edit
            hasil_status = gemini_live.jalankan_tool_pawarta(
                "ubah_status_tugas", {"id_tugas": 1, "status_baru": "Selesai"}, data, path_json
            )
            self.assertEqual(hasil_status["tugas"]["status"], "Selesai")
            self.assertIsNotNone(hasil_status["tugas"]["selesai_pada"])

            hasil_edit = gemini_live.jalankan_tool_pawarta(
                "edit_tugas", {"id_tugas": 1, "prioritas": "Rendah"}, data, path_json
            )
            self.assertEqual(hasil_edit["tugas"]["prioritas"], "Rendah")

            # Validasi error deadline & hapus tugas
            hasil_gagal = gemini_live.jalankan_tool_pawarta(
                "tambah_tugas", {"judul": "Salah", "deadline": "besok"}, data, path_json
            )
            self.assertIn("error", hasil_gagal)

            hasil_hapus = gemini_live.jalankan_tool_pawarta(
                "hapus_tugas", {"id_tugas": 1}, data, path_json
            )
            self.assertTrue(hasil_hapus["berhasil"])
            self.assertEqual(pawarta.muat_data(path_json)["tugas"], [])

    def test_gemini_live_dependensi_atau_key_kosong(self):
        data = {"tugas": []}
        with patch("gemini_live.cek_dependensi", return_value=["google-genai", "pyaudio"]), \
             patch("sys.stdout", new=io.StringIO()) as out:
            gemini_live.jalankan_mode_ai(data)
        self.assertIn("Library belum terpasang", out.getvalue())

        with patch("gemini_live.cek_dependensi", return_value=[]), \
             patch("gemini_live.ambil_api_key", return_value=""), \
             patch("sys.stdout", new=io.StringIO()) as out:
            gemini_live.jalankan_mode_ai(data)
        self.assertIn("Mode AI dibatalkan", out.getvalue())

    def test_gemini_live_baca_dan_simpan_env(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path_env = os.path.join(temp_dir, ".env")
            fake_dotenv = type(os)("dotenv")
            fake_dotenv.load_dotenv = lambda p=None: None

            with patch.dict("sys.modules", {"dotenv": fake_dotenv}):
                # Belum ada .env & env var kosong -> minta input lalu simpan otomatis ke .env
                with patch.dict(os.environ, {}, clear=True), \
                     patch("builtins.input", return_value="kunci-rahasia-1"), \
                     patch("sys.stdout", new=io.StringIO()):
                    key = gemini_live.ambil_api_key(path_env)
                self.assertEqual(key, "kunci-rahasia-1")
                with open(path_env, "r", encoding="utf-8") as berkas:
                    self.assertEqual(berkas.read().strip(), "GEMINI_API_KEY=kunci-rahasia-1")

                # Env var tersedia -> langsung dikembalikan
                with patch.dict(os.environ, {"GEMINI_API_KEY": "dari-env"}, clear=True):
                    self.assertEqual(gemini_live.ambil_api_key(path_env), "dari-env")


if __name__ == "__main__":
    unittest.main()
