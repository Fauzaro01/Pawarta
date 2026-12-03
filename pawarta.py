"""Pawarta CLI - Aplikasi pencatat tugas (to-do) berbasis terminal."""

from datetime import datetime
import json
import os

# ==============================================================================
# 1. DATA TETAP (TUPLE & VARIABEL KONSTANTA)
# ==============================================================================

NAMA_FILE = "data.json"
FORMAT_WAKTU = "%Y-%m-%d %H:%M"

KATEGORI = ("Pribadi", "Pekerjaan", "Proyek", "Lainnya")
PRIORITAS = ("Tinggi", "Sedang", "Rendah")
STATUS = ("Belum", "Dikerjakan", "Selesai")

# Kode warna ANSI sederhana untuk terminal
RESET = "\033[0m"
MERAH = "\033[31m"
HIJAU = "\033[32m"
KUNING = "\033[33m"
CYAN = "\033[36m"

BANNER = (
    " ____   ___        ___    ____ _____  _    \n"
    "|  _ \\ / \\ \\      / / \\  |  _ \\_   _|/ \\   \n"
    "| |_) / _ \\ \\ /\\ / / _ \\ | |_) || | / _ \\  \n"
    "|  __/ ___ \\ V  V / ___ \\|  _ < | |/ ___ \\ \n"
    "|_| /_/   \\_\\_/\\_/_/   \\_\\_| \\_\\|_/_/   \\_\\\n"
    "        pembawa kabar untuk setiap tenggatmu"
)


# ==============================================================================
# 2. PENYIMPANAN DATA (JSON)
# ==============================================================================

def muat_data(nama_file=NAMA_FILE):
    """Membaca data dari file JSON. Jika belum ada atau rusak, buat baru."""
    if not os.path.exists(nama_file):
        data_baru = {"tugas": []}
        simpan_data(data_baru, nama_file)
        return data_baru

    try:
        with open(nama_file, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
        if isinstance(data, dict) and isinstance(data.get("tugas"), list):
            return {"tugas": data["tugas"]}
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        pass

    data_baru = {"tugas": []}
    simpan_data(data_baru, nama_file)
    return data_baru


def simpan_data(data, nama_file=NAMA_FILE):
    """Menyimpan data tugas ke file JSON."""
    with open(nama_file, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, indent=2, ensure_ascii=False)


# ==============================================================================
# 3. PERHITUNGAN WAKTU & STATUS TENGGAT
# ==============================================================================

def validasi_deadline(teks):
    """Mengecek apakah format tanggal sesuai 'YYYY-MM-DD HH:MM'."""
    try:
        datetime.strptime(teks.strip(), FORMAT_WAKTU)
        return True
    except ValueError:
        return False


def hitung_sisa(deadline_str, sekarang=None):
    """Menghitung sisa waktu dan mengembalikan (hari, jam, terlambat)."""
    deadline = datetime.strptime(deadline_str, FORMAT_WAKTU)
    if sekarang is None:
        sekarang = datetime.now()

    selisih_detik = int((deadline - sekarang).total_seconds())
    terlambat = selisih_detik < 0
    total_jam = abs(selisih_detik) // 3600
    hari = total_jam // 24
    jam = total_jam % 24
    return hari, jam, terlambat


def label_tenggat(deadline_str, status="Belum", sekarang=None):
    """Menentukan label tenggat otomatis berdasarkan sisa waktu."""
    if status == "Selesai":
        return "Selesai"

    hari, jam, terlambat = hitung_sisa(deadline_str, sekarang)
    total_jam = hari * 24 + jam

    if terlambat:
        return "Terlambat"
    elif total_jam <= 24:
        return "Mendesak"
    elif total_jam <= 72:
        return "Mendekati"
    else:
        return "Aman"


def format_sisa(deadline_str, status="Belum", sekarang=None):
    """Mengubah sisa waktu menjadi teks, misalnya '3 hr 9 jam'."""
    if status == "Selesai":
        return "Selesai"

    hari, jam, terlambat = hitung_sisa(deadline_str, sekarang)
    if terlambat:
        return f"Lewat {hari} hr {jam} jam"
    return f"{hari} hr {jam} jam"


# ==============================================================================
# 4. TAMPILAN TERMINAL & BANTUAN INPUT
# ==============================================================================

def bersihkan_layar():
    """Membersihkan layar terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def tampilkan_banner():
    """Menampilkan banner ASCII Pawarta."""
    try:
        import pyfiglet
        teks = pyfiglet.figlet_format("PAWARTA").rstrip("\n")
        teks += "\n        pembawa kabar untuk setiap tenggatmu"
    except Exception:
        teks = BANNER

    print(CYAN + teks + RESET)
    print()


def buat_kotak(judul, baris_isi, lebar_min=54):
    """Membuat kotak ASCII sederhana dengan perulangan dan ljust()."""
    lebar = lebar_min - 2
    if len(judul) > lebar:
        lebar = len(judul)
    for baris in baris_isi:
        if len(baris) > lebar:
            lebar = len(baris)

    garis = "+" + ("-" * (lebar + 2)) + "+"
    print(garis)
    print("| " + judul.ljust(lebar) + " |")
    print(garis)
    for baris in baris_isi:
        print("| " + baris.ljust(lebar) + " |")
    print(garis)


def tampilkan_tabel(header, baris_data):
    """Menampilkan tabel ASCII rapi memakai perulangan dan ljust()."""
    lebar = [len(kolom) for kolom in header]
    for baris in baris_data:
        for i in range(len(header)):
            if len(baris[i]) > lebar[i]:
                lebar[i] = len(baris[i])

    garis = "+" + "+".join("-" * (w + 2) for w in lebar) + "+"
    print(garis)
    print("|" + "|".join(" " + header[i].ljust(lebar[i]) + " " for i in range(len(header))) + "|")
    print(garis)
    for baris in baris_data:
        print("|" + "|".join(" " + baris[i].ljust(lebar[i]) + " " for i in range(len(header))) + "|")
    print(garis)


def potong_teks(teks, batas):
    """Memotong teks jika terlalu panjang agar tabel tetap rapi."""
    if len(teks) <= batas:
        return teks
    return teks[: batas - 3] + "..."


def pilih_daftar(judul, pilihan, nilai_lama=None):
    """Meminta pengguna memilih angka dari tuple pilihan."""
    print(judul)
    for i in range(len(pilihan)):
        print(f"  [{i + 1}] {pilihan[i]}")

    while True:
        if nilai_lama is not None:
            masukan = input(f"Pilih nomor (1-{len(pilihan)}, Enter = {nilai_lama}): ").strip()
            if masukan == "":
                return nilai_lama
        else:
            masukan = input(f"Pilih nomor (1-{len(pilihan)}): ").strip()

        if masukan.isdigit() and 1 <= int(masukan) <= len(pilihan):
            return pilihan[int(masukan) - 1]
        print(MERAH + "[X] Pilihan tidak valid." + RESET)


def minta_konfirmasi(pesan):
    """Meminta konfirmasi y/n dan mengembalikan True atau False."""
    while True:
        jawab = input(pesan + " (y/n): ").strip().lower()
        if jawab == "y":
            return True
        if jawab == "n":
            return False
        print(MERAH + "[X] Masukkan 'y' atau 'n'." + RESET)


def input_wajib(pesan, nilai_lama=None):
    """Meminta input teks yang tidak boleh kosong."""
    while True:
        if nilai_lama is not None:
            teks = input(f"{pesan} (Enter = {nilai_lama}): ").strip()
            if teks == "":
                return nilai_lama
        else:
            teks = input(f"{pesan}: ").strip()

        if teks:
            return teks
        print(MERAH + f"[X] {pesan} tidak boleh kosong." + RESET)


def input_deadline(nilai_lama=None):
    """Meminta input deadline berformat YYYY-MM-DD HH:MM."""
    while True:
        if nilai_lama is not None:
            teks = input(f"Deadline (YYYY-MM-DD HH:MM, Enter = {nilai_lama}): ").strip()
            if teks == "":
                return nilai_lama
        else:
            teks = input("Deadline (YYYY-MM-DD HH:MM, contoh 2026-12-04 17:00): ").strip()

        if not validasi_deadline(teks):
            print(MERAH + "[X] Format salah. Gunakan YYYY-MM-DD HH:MM." + RESET)
            continue

        dt = datetime.strptime(teks, FORMAT_WAKTU)
        if dt < datetime.now():
            print(KUNING + "[!] Deadline ini sudah lewat dari waktu sekarang." + RESET)
            if not minta_konfirmasi("Tetap gunakan deadline ini?"):
                continue
        return teks


# ==============================================================================
# 5. FITUR TUGAS (KABAR HARI INI, CRUD, DETAIL, STATISTIK)
# ==============================================================================

def cari_tugas(daftar_tugas, id_tugas):
    """Mencari satu tugas berdasarkan ID."""
    for tugas in daftar_tugas:
        if tugas["id"] == id_tugas:
            return tugas
    return None


def id_baru(daftar_tugas):
    """Menghasilkan ID baru (ID terbesar + 1)."""
    if not daftar_tugas:
        return 1
    return max(tugas["id"] for tugas in daftar_tugas) + 1


def tampilkan_kabar_hari_ini(daftar_tugas, sekarang=None):
    """Menampilkan ringkasan tugas mendesak dan terlambat saat aplikasi dibuka."""
    mendesak = []
    terlambat = []

    for tugas in daftar_tugas:
        if tugas["status"] == "Selesai":
            continue
        label = label_tenggat(tugas["deadline"], tugas["status"], sekarang)
        sisa = format_sisa(tugas["deadline"], tugas["status"], sekarang)
        if label == "Mendesak":
            mendesak.append(f"  [!] #{tugas['id']} {potong_teks(tugas['judul'], 24)} ({sisa})")
        elif label == "Terlambat":
            terlambat.append(f"  [X] #{tugas['id']} {potong_teks(tugas['judul'], 24)} ({sisa})")

    baris = ["Tugas mendesak (sisa <= 24 jam):"]
    baris.extend(mendesak if mendesak else ["  Tidak ada tugas mendesak."])
    baris.append("")
    baris.append("Sudah lewat deadline:")
    baris.extend(terlambat if terlambat else ["  Tidak ada tugas yang terlambat."])

    if sekarang is None:
        sekarang = datetime.now()
    buat_kotak("KABAR DARI PAWARTA | " + sekarang.strftime("%d-%m-%Y"), baris, lebar_min=58)


def tampilkan_semua_tabel(daftar_tugas, sekarang=None):
    """Menampilkan semua tugas dalam bentuk tabel ASCII."""
    if not daftar_tugas:
        print(KUNING + "[!] Belum ada tugas tersimpan." + RESET)
        return False

    header = ["ID", "Judul", "Kategori", "Deadline", "Sisa Waktu", "Prioritas", "Status"]
    baris_data = []
    for t in daftar_tugas:
        sisa = format_sisa(t["deadline"], t["status"], sekarang)
        baris_data.append([
            str(t["id"]),
            potong_teks(t["judul"], 24),
            t["kategori"],
            t["deadline"],
            sisa,
            t["prioritas"],
            t["status"],
        ])
    tampilkan_tabel(header, baris_data)
    return True


def pilih_tugas_dari_tabel(daftar_tugas, pesan_prompt):
    """Menampilkan tabel lalu meminta pengguna memilih tugas lewat ID."""
    if not tampilkan_semua_tabel(daftar_tugas):
        return None

    masukan = input(f"\n{pesan_prompt} (Enter untuk batal): ").strip()
    if not masukan:
        return None
    if not masukan.isdigit():
        print(MERAH + "[X] ID harus berupa angka." + RESET)
        return None

    tugas = cari_tugas(daftar_tugas, int(masukan))
    if tugas is None:
        print(MERAH + f"[X] Tugas #{masukan} tidak ditemukan." + RESET)
    return tugas


def menu_tambah_tugas(daftar_tugas):
    """Menu [1] Menambah tugas baru."""
    print("--- Tambah Tugas Baru ---\n")
    judul = input_wajib("Judul tugas")
    deskripsi = input("Deskripsi (opsional, Enter jika kosong): ").strip()
    kategori = pilih_daftar("\nPilih kategori:", KATEGORI)
    print()
    deadline = input_deadline()
    print()
    prioritas = pilih_daftar("Pilih prioritas:", PRIORITAS)

    tugas_baru = {
        "id": id_baru(daftar_tugas),
        "judul": judul,
        "deskripsi": deskripsi,
        "kategori": kategori,
        "deadline": deadline,
        "prioritas": prioritas,
        "status": "Belum",
        "dibuat_pada": datetime.now().strftime(FORMAT_WAKTU),
        "selesai_pada": None,
    }
    daftar_tugas.append(tugas_baru)
    print(HIJAU + f"\n[OK] Tugas #{tugas_baru['id']} '{judul}' berhasil ditambahkan." + RESET)
    return True


def menu_lihat_tugas(daftar_tugas):
    """Menu [2] Menampilkan semua tugas dan melihat detail tugas via ID."""
    print("--- Daftar Semua Tugas ---\n")
    if not tampilkan_semua_tabel(daftar_tugas):
        input("\nTekan Enter untuk kembali...")
        return

    while True:
        masukan = input("\nKetik ID tugas untuk lihat detail (Enter untuk kembali): ").strip()
        if not masukan:
            break
        if not masukan.isdigit():
            print(MERAH + "[X] ID harus berupa angka." + RESET)
            continue

        t = cari_tugas(daftar_tugas, int(masukan))
        if t is None:
            print(MERAH + f"[X] Tugas #{masukan} tidak ditemukan." + RESET)
            continue

        sisa = format_sisa(t["deadline"], t["status"])
        label = label_tenggat(t["deadline"], t["status"])
        baris = [
            f"ID           : {t['id']}",
            f"Judul        : {t['judul']}",
            f"Kategori     : {t['kategori']}",
            f"Deskripsi    : {t['deskripsi'] if t['deskripsi'] else '-'}",
            f"Deadline     : {t['deadline']}",
            f"Sisa waktu   : {sisa} ({label})",
            f"Prioritas    : {t['prioritas']}",
            f"Status       : {t['status']}",
            f"Dibuat pada  : {t['dibuat_pada']}",
        ]
        if t.get("selesai_pada"):
            baris.append(f"Selesai pada : {t['selesai_pada']}")
        print()
        buat_kotak(f"DETAIL TUGAS #{t['id']}", baris, lebar_min=58)


def menu_ubah_status(daftar_tugas):
    """Menu [3] Mengubah status tugas."""
    print("--- Ubah Status Tugas ---\n")
    t = pilih_tugas_dari_tabel(daftar_tugas, "Masukkan ID tugas")
    if t is None:
        return False

    print(f"\nTugas dipilih: #{t['id']} - {t['judul']}")
    status_baru = pilih_daftar("Pilih status baru:", STATUS, t["status"])
    if status_baru == "Selesai":
        if t["status"] != "Selesai" or not t.get("selesai_pada"):
            t["selesai_pada"] = datetime.now().strftime(FORMAT_WAKTU)
    else:
        t["selesai_pada"] = None
    t["status"] = status_baru

    print(HIJAU + f"\n[OK] Status tugas #{t['id']} diubah menjadi '{status_baru}'." + RESET)
    return True


def menu_edit_tugas(daftar_tugas):
    """Menu [4] Mengubah data tugas yang sudah ada."""
    print("--- Edit Tugas ---\n")
    t = pilih_tugas_dari_tabel(daftar_tugas, "Masukkan ID tugas yang ingin diedit")
    if t is None:
        return False

    print("\nTekan Enter jika ingin mempertahankan data lama.\n")
    t["judul"] = input_wajib("Judul tugas", t["judul"])

    desk_lama = t["deskripsi"] if t["deskripsi"] else "-"
    desk_baru = input(f"Deskripsi (Enter = {desk_lama}, '-' untuk kosongkan): ").strip()
    if desk_baru == "-":
        t["deskripsi"] = ""
    elif desk_baru:
        t["deskripsi"] = desk_baru

    print()
    t["kategori"] = pilih_daftar("Pilih kategori:", KATEGORI, t["kategori"])
    print()
    t["deadline"] = input_deadline(t["deadline"])
    print()
    t["prioritas"] = pilih_daftar("Pilih prioritas:", PRIORITAS, t["prioritas"])

    print(HIJAU + f"\n[OK] Tugas #{t['id']} berhasil diperbarui." + RESET)
    return True


def menu_hapus_tugas(daftar_tugas):
    """Menu [5] Menghapus tugas dengan konfirmasi y/n."""
    print("--- Hapus Tugas ---\n")
    t = pilih_tugas_dari_tabel(daftar_tugas, "Masukkan ID tugas yang ingin dihapus")
    if t is None:
        return False

    if minta_konfirmasi(f"Yakin ingin menghapus tugas #{t['id']} '{t['judul']}'?"):
        daftar_tugas.remove(t)
        print(HIJAU + f"\n[OK] Tugas #{t['id']} berhasil dihapus." + RESET)
        return True

    print(KUNING + "[!] Penghapusan dibatalkan." + RESET)
    return False


# ==============================================================================
# 6. MENU UTAMA & ALUR APLIKASI
# ==============================================================================

def tampilkan_menu_utama():
    """Menampilkan daftar menu utama."""
    menu = [
        " [1] Tambah tugas baru",
        " [2] Lihat semua tugas",
        " [3] Ubah status tugas",
        " [4] Edit tugas",
        " [5] Hapus tugas",
        " [0] Keluar",
    ]
    buat_kotak("MENU UTAMA", menu)


def jalankan_aplikasi(nama_file=NAMA_FILE):
    """Menjalankan loop utama aplikasi Pawarta CLI."""
    if os.name == "nt":
        os.system("")  # Mengaktifkan warna ANSI di terminal Windows

    data = muat_data(nama_file)
    daftar_tugas = data["tugas"]

    bersihkan_layar()
    tampilkan_banner()
    tampilkan_kabar_hari_ini(daftar_tugas)
    print()

    while True:
        tampilkan_menu_utama()
        try:
            pilihan = input("\nPilih menu (0-5): ").strip()

            if pilihan == "0":
                simpan_data(data, nama_file)
                print(HIJAU + "\n[OK] Data tersimpan. Terima kasih telah menggunakan Pawarta!" + RESET)
                break

            bersihkan_layar()
            tampilkan_banner()
            perlu_jeda = True

            if pilihan == "1":
                if menu_tambah_tugas(daftar_tugas):
                    simpan_data(data, nama_file)
            elif pilihan == "2":
                menu_lihat_tugas(daftar_tugas)
                perlu_jeda = False
            elif pilihan == "3":
                if menu_ubah_status(daftar_tugas):
                    simpan_data(data, nama_file)
            elif pilihan == "4":
                if menu_edit_tugas(daftar_tugas):
                    simpan_data(data, nama_file)
            elif pilihan == "5":
                if menu_hapus_tugas(daftar_tugas):
                    simpan_data(data, nama_file)
            else:
                print(MERAH + "[X] Pilihan tidak tersedia. Masukkan angka 0 sampai 5." + RESET)

            if perlu_jeda:
                input("\nTekan Enter untuk melanjutkan...")
            bersihkan_layar()
            tampilkan_banner()
        except (KeyboardInterrupt, EOFError):
            simpan_data(data, nama_file)
            print(HIJAU + "\n\n[OK] Data tersimpan. Sampai jumpa di Pawarta!" + RESET)
            break


if __name__ == "__main__":
    jalankan_aplikasi()
