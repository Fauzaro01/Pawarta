"""Pawarta CLI - Aplikasi pengelola tugas (to-do) berbasis terminal."""

import penyimpanan
import tampilan
import tugas
import waktu


def _format_baris_tenggat(awalan, tugas_item, teks_sisa, lebar_target=38):
    """Memformat satu baris ringkasan tugas dengan titik penghubung rapi."""
    bagian_kiri = awalan + " #" + str(tugas_item.get("id", "")) + " " + tampilan.potong_teks(
        tugas_item.get("judul", ""), 24
    )
    jumlah_titik = lebar_target - len(bagian_kiri)
    if jumlah_titik < 3:
        jumlah_titik = 3
    return bagian_kiri + " " + ("." * jumlah_titik) + " " + teks_sisa


def buat_kabar_hari_ini(data, sekarang=None):
    """Membuat tampilan kotak Kabar Hari Ini (tugas mendesak dan tugas terlambat)."""
    tanggal_teks = waktu.tanggal_hari_ini_teks(sekarang)
    mendesak, terlambat = tugas.ambil_ringkasan_tenggat(data["tugas"], sekarang)

    baris = ["Tugas mendesak (sisa <= 24 jam):"]
    if not mendesak:
        baris.append("  " + tampilan.warnai("Tidak ada tugas mendesak.", tampilan.HIJAU))
    else:
        for item in mendesak:
            sisa = waktu.format_sisa_waktu(
                item.get("deadline", ""), item.get("status", "Belum"), sekarang
            )
            teks = _format_baris_tenggat("  [!]", item, sisa)
            baris.append(tampilan.warnai(teks, tampilan.MERAH))

    baris.append("")
    baris.append("Sudah lewat deadline:")
    if not terlambat:
        baris.append("  " + tampilan.warnai("Tidak ada tugas yang terlambat.", tampilan.HIJAU))
    else:
        for item in terlambat:
            sisa = waktu.format_sisa_waktu(
                item.get("deadline", ""), item.get("status", "Belum"), sekarang
            )
            teks = _format_baris_tenggat("  [X]", item, sisa)
            baris.append(tampilan.warnai(teks, tampilan.MERAH_TEBAL))

    judul = "KABAR DARI PAWARTA | " + tanggal_teks
    return tampilan.buat_kotak(judul, baris, lebar_min=58)


def tampilkan_kabar_hari_ini(data, sekarang=None):
    """Menampilkan kotak Kabar Hari Ini ke terminal."""
    print(buat_kabar_hari_ini(data, sekarang))


def tampilkan_menu_utama():
    """Menampilkan kotak Menu Utama Pawarta."""
    baris_menu = [
        " [1] Tambah tugas baru",
        " [2] Lihat semua tugas",
        " [3] Ubah status tugas",
        " [4] Edit tugas",
        " [5] Hapus tugas",
        " [6] Kabar hari ini (pengingat)",
        " [7] Cari dan filter tugas",
        " [8] Statistik dan progres",
        " [0] Keluar",
    ]
    print(tampilan.buat_kotak("MENU UTAMA", baris_menu))


def _simpan_otomatis(data, nama_file):
    """Menyimpan data ke file JSON."""
    penyimpanan.simpan_data(data, nama_file)


def jalankan_aplikasi(nama_file=penyimpanan.NAMA_FILE_DEFAULT):
    """Titik masuk utama aplikasi Pawarta CLI."""
    tampilan.aktifkan_warna_windows()
    data = penyimpanan.muat_data(nama_file)

    tampilan.bersihkan_layar()
    tampilan.tampilkan_banner()
    tampilkan_kabar_hari_ini(data)
    print()

    while True:
        tampilkan_menu_utama()
        try:
            pilihan = input("\nPilih menu (0-8): ").strip()

            if pilihan == "1":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                berubah = tugas.menu_tambah_tugas(data)
                if berubah:
                    _simpan_otomatis(data, nama_file)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "2":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                tugas.menu_lihat_semua_tugas(data)
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "3":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                berubah = tugas.menu_ubah_status(data)
                if berubah:
                    _simpan_otomatis(data, nama_file)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "4":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                berubah = tugas.menu_edit_tugas(data)
                if berubah:
                    _simpan_otomatis(data, nama_file)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "5":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                berubah = tugas.menu_hapus_tugas(data)
                if berubah:
                    _simpan_otomatis(data, nama_file)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "6":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                tampilkan_kabar_hari_ini(data)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "7":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                tugas.menu_cari_dan_filter(data)
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "8":
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
                tugas.menu_statistik(data)
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
            elif pilihan == "0":
                _simpan_otomatis(data, nama_file)
                print()
                tampilan.cetak_sukses("Data tersimpan. Terima kasih telah menggunakan Pawarta!")
                break
            else:
                tampilan.cetak_error("Pilihan menu tidak tersedia. Masukkan angka 0 sampai 8.")
                tampilan.jeda_enter()
                tampilan.bersihkan_layar()
                tampilan.tampilkan_banner()
        except (KeyboardInterrupt, EOFError):
            print("\n")
            _simpan_otomatis(data, nama_file)
            tampilan.cetak_sukses("Data tersimpan. Sampai jumpa di Pawarta!")
            break


if __name__ == "__main__":
    jalankan_aplikasi()
