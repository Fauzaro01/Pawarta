"""Modul tampilan untuk banner ASCII, kotak, tabel, warna ANSI, dan helper input."""

import os

# Kode warna ANSI (tanpa library tambahan)
RESET = "\033[0m"
TEBAL = "\033[1m"
MERAH = "\033[31m"
MERAH_TEBAL = "\033[1;31m"
HIJAU = "\033[32m"
KUNING = "\033[33m"
BIRU = "\033[34m"
CYAN = "\033[36m"
ABU = "\033[90m"

WARNA_AKTIF = True

BANNER_FALLBACK = (
    " ____   ___        ___    ____ _____  _    \n"
    "|  _ \\ / \\ \\      / / \\  |  _ \\_   _|/ \\   \n"
    "| |_) / _ \\ \\ /\\ / / _ \\ | |_) || | / _ \\  \n"
    "|  __/ ___ \\ V  V / ___ \\|  _ < | |/ ___ \\ \n"
    "|_| /_/   \\_\\_/\\_/_/   \\_\\_| \\_\\|_/_/   \\_\\"
)

TAGLINE = "        pembawa kabar untuk setiap tenggatmu"


def aktifkan_warna_windows():
    """Mengaktifkan dukungan kode warna ANSI di terminal Windows."""
    if os.name == "nt":
        os.system("")


def bersihkan_layar():
    """Membersihkan layar terminal (Windows dan Unix)."""
    os.system("cls" if os.name == "nt" else "clear")


def jeda_enter():
    """Menunggu pengguna menekan Enter sebelum melanjutkan."""
    try:
        input("\nTekan Enter untuk melanjutkan...")
    except EOFError:
        pass


def hapus_ansi(teks):
    """Menghapus kode escape ANSI dari string agar panjang tampil akurat."""
    teks_str = str(teks)
    hasil = []
    indeks = 0
    panjang = len(teks_str)

    while indeks < panjang:
        if teks_str[indeks] == "\033" and indeks + 1 < panjang and teks_str[indeks + 1] == "[":
            indeks += 2
            while indeks < panjang and teks_str[indeks] != "m":
                indeks += 1
            indeks += 1
        else:
            hasil.append(teks_str[indeks])
            indeks += 1

    return "".join(hasil)


def panjang_tampil(teks):
    """Mengembalikan panjang teks yang terlihat di terminal (tanpa kode ANSI)."""
    return len(hapus_ansi(teks))


def potong_teks(teks, batas):
    """Memotong teks polos jika panjangnya melebihi batas karakter."""
    teks_str = str(teks)
    if len(teks_str) <= batas:
        return teks_str
    if batas <= 3:
        return teks_str[:batas]
    return teks_str[: batas - 3] + "..."


def rata_kiri(teks, lebar):
    """Meratakan teks ke kiri dengan spasi, aman untuk teks berwarna ANSI."""
    teks_str = str(teks)
    sisa = lebar - panjang_tampil(teks_str)
    if sisa < 0:
        sisa = 0
    return teks_str + (" " * sisa)


def warnai(teks, kode_warna):
    """Memberi warna ANSI pada teks jika fitur warna aktif."""
    if not WARNA_AKTIF or not kode_warna:
        return str(teks)
    return kode_warna + str(teks) + RESET


def kode_warna_tenggat(label):
    """Mengembalikan kode warna ANSI sesuai aturan status tenggat di README."""
    if label == "Terlambat":
        return MERAH_TEBAL
    elif label == "Mendesak":
        return MERAH
    elif label == "Mendekati":
        return KUNING
    elif label == "Aman" or label == "Selesai":
        return HIJAU
    return ""


def kode_warna_prioritas(prioritas):
    """Mengembalikan kode warna ANSI untuk tingkat prioritas."""
    if prioritas == "Tinggi":
        return MERAH
    elif prioritas == "Sedang":
        return KUNING
    elif prioritas == "Rendah":
        return HIJAU
    return ""


def buat_banner():
    """Membuat teks banner ASCII memakai pyfiglet jika tersedia, atau fallback bawaan."""
    try:
        import pyfiglet

        ascii_art = pyfiglet.figlet_format("PAWARTA").rstrip("\n")
    except Exception:
        ascii_art = BANNER_FALLBACK
    return ascii_art + "\n" + TAGLINE


def tampilkan_banner():
    """Menampilkan banner Pawarta di terminal."""
    print(warnai(buat_banner(), CYAN))
    print()


def buat_kotak(judul, baris_isi, lebar_min=54):
    """Membuat kotak ASCII dengan judul dan daftar baris isi."""
    lebar_konten = lebar_min - 2
    if panjang_tampil(judul) > lebar_konten:
        lebar_konten = panjang_tampil(judul)

    for baris in baris_isi:
        panjang_baris = panjang_tampil(baris)
        if panjang_baris > lebar_konten:
            lebar_konten = panjang_baris

    garis = "+" + ("-" * (lebar_konten + 2)) + "+"
    hasil = [
        garis,
        "| " + rata_kiri(judul, lebar_konten) + " |",
        garis,
    ]

    for baris in baris_isi:
        hasil.append("| " + rata_kiri(baris, lebar_konten) + " |")

    hasil.append(garis)
    return "\n".join(hasil)


def buat_tabel(header, baris_data):
    """Membuat tabel ASCII rapi dari list header dan list baris data."""
    jumlah_kolom = len(header)
    lebar_kolom = []

    for i in range(jumlah_kolom):
        lebar_kolom.append(panjang_tampil(header[i]))

    for baris in baris_data:
        for i in range(jumlah_kolom):
            if i < len(baris):
                panjang_sel = panjang_tampil(baris[i])
                if panjang_sel > lebar_kolom[i]:
                    lebar_kolom[i] = panjang_sel

    potongan_garis = ["+"]
    for lebar in lebar_kolom:
        potongan_garis.append("-" * (lebar + 2) + "+")
    garis = "".join(potongan_garis)

    sel_header = ["|"]
    for i in range(jumlah_kolom):
        sel_header.append(" " + rata_kiri(header[i], lebar_kolom[i]) + " |")

    hasil = [garis, "".join(sel_header), garis]

    for baris in baris_data:
        sel_baris = ["|"]
        for i in range(jumlah_kolom):
            isi = baris[i] if i < len(baris) else ""
            sel_baris.append(" " + rata_kiri(isi, lebar_kolom[i]) + " |")
        hasil.append("".join(sel_baris))

    hasil.append(garis)
    return "\n".join(hasil)


def buat_progress_bar(persentase, panjang=20):
    """Membuat progress bar ASCII, misalnya '[####----------------] 20%'."""
    if persentase < 0:
        persentase = 0
    elif persentase > 100:
        persentase = 100

    terisi = int(round((persentase / 100.0) * panjang))
    kosong = panjang - terisi
    return "[" + ("#" * terisi) + ("-" * kosong) + "] " + str(int(round(persentase))) + "%"


def cetak_sukses(pesan):
    """Menampilkan pesan keberhasilan berwarna hijau."""
    print(warnai("[OK] " + pesan, HIJAU))


def cetak_peringatan(pesan):
    """Menampilkan pesan peringatan berwarna kuning."""
    print(warnai("[!] " + pesan, KUNING))


def cetak_error(pesan):
    """Menampilkan pesan kesalahan berwarna merah."""
    print(warnai("[X] " + pesan, MERAH))


def minta_konfirmasi(pesan):
    """Meminta konfirmasi y/n hingga pengguna memberikan jawaban valid."""
    while True:
        jawaban = input(pesan + " (y/n): ").strip().lower()
        if jawaban == "y":
            return True
        elif jawaban == "n":
            return False
        else:
            cetak_error("Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def pilih_dari_daftar(judul, pilihan, nilai_lama=None):
    """Menampilkan daftar pilihan bernomor dan mengembalikan nilai yang dipilih."""
    print(judul)
    for indeks in range(len(pilihan)):
        print("  [" + str(indeks + 1) + "] " + pilihan[indeks])

    while True:
        if nilai_lama is not None:
            teks_prompt = "Pilih nomor (1-" + str(len(pilihan)) + ", Enter = " + nilai_lama + "): "
        else:
            teks_prompt = "Pilih nomor (1-" + str(len(pilihan)) + "): "

        masukan = input(teks_prompt).strip()
        if masukan == "" and nilai_lama is not None:
            return nilai_lama

        if masukan.isdigit():
            nomor = int(masukan)
            if 1 <= nomor <= len(pilihan):
                return pilihan[nomor - 1]

        cetak_error("Pilihan tidak valid. Masukkan angka 1 sampai " + str(len(pilihan)) + ".")
