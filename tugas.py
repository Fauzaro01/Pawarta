"""Modul tugas untuk mengelola data tugas (CRUD, filter, detail, dan statistik)."""

import tampilan
import waktu

# TUPLE: data tetap untuk kategori, prioritas, dan status tugas
KATEGORI = ("Pribadi", "Pekerjaan", "Proyek", "Lainnya")
PRIORITAS = ("Tinggi", "Sedang", "Rendah")
STATUS = ("Belum", "Dikerjakan", "Selesai")


def _teks_aman(nilai, default=""):
    """Mengubah nilai field menjadi string aman (jika None, kembalikan default)."""
    if nilai is None:
        return default
    return str(nilai)


def id_tugas_berikutnya(daftar_tugas):
    """Menghasilkan ID unik baru untuk tugas."""
    id_terbesar = 0
    for item in daftar_tugas:
        nilai_id = item.get("id", 0)
        if isinstance(nilai_id, int) and not isinstance(nilai_id, bool):
            if nilai_id > id_terbesar:
                id_terbesar = nilai_id
    return id_terbesar + 1


def cari_tugas_by_id(daftar_tugas, id_tugas):
    """Mencari dict tugas berdasarkan ID, mengembalikan None jika tidak ditemukan."""
    for item in daftar_tugas:
        if item.get("id") == id_tugas:
            return item
    return None


def tambah_tugas_data(
    daftar_tugas,
    judul,
    deskripsi,
    kategori,
    deadline,
    prioritas,
    sekarang=None,
):
    """Menambahkan tugas baru ke daftar_tugas dan mengembalikan dict tugas tersebut."""
    tugas_baru = {
        "id": id_tugas_berikutnya(daftar_tugas),
        "judul": judul.strip(),
        "deskripsi": deskripsi.strip(),
        "kategori": kategori,
        "deadline": deadline.strip(),
        "prioritas": prioritas,
        "status": "Belum",
        "dibuat_pada": waktu.waktu_sekarang_str(sekarang),
        "selesai_pada": None,
    }
    daftar_tugas.append(tugas_baru)
    return tugas_baru


def ubah_status_data(daftar_tugas, id_tugas, status_baru, sekarang=None):
    """Mengubah status tugas dan memperbarui selesai_pada secara otomatis."""
    tugas = cari_tugas_by_id(daftar_tugas, id_tugas)
    if tugas is None:
        return None
    if status_baru not in STATUS:
        return None

    status_lama = tugas.get("status")
    tugas["status"] = status_baru
    if status_baru == "Selesai":
        if status_lama != "Selesai" or not tugas.get("selesai_pada"):
            tugas["selesai_pada"] = waktu.waktu_sekarang_str(sekarang)
    else:
        tugas["selesai_pada"] = None
    return tugas


def edit_tugas_data(
    daftar_tugas,
    id_tugas,
    judul=None,
    deskripsi=None,
    kategori=None,
    deadline=None,
    prioritas=None,
):
    """Mengubah field tugas berdasarkan ID. Mengembalikan dict tugas atau None."""
    tugas = cari_tugas_by_id(daftar_tugas, id_tugas)
    if tugas is None:
        return None

    if judul is not None and judul.strip():
        tugas["judul"] = judul.strip()
    if deskripsi is not None:
        tugas["deskripsi"] = deskripsi.strip()
    if kategori is not None and kategori in KATEGORI:
        tugas["kategori"] = kategori
    if deadline is not None and deadline.strip():
        tugas["deadline"] = deadline.strip()
    if prioritas is not None and prioritas in PRIORITAS:
        tugas["prioritas"] = prioritas

    return tugas


def hapus_tugas_data(daftar_tugas, id_tugas):
    """Menghapus tugas berdasarkan ID. Mengembalikan True jika berhasil."""
    for indeks in range(len(daftar_tugas)):
        if daftar_tugas[indeks].get("id") == id_tugas:
            daftar_tugas.pop(indeks)
            return True
    return False


def filter_tugas(daftar_tugas, kata_kunci="", kategori="", prioritas="", status=""):
    """Menyaring daftar tugas berdasarkan kata kunci, kategori, prioritas, atau status."""
    hasil = []
    kunci_lower = kata_kunci.strip().lower()
    kategori_lower = kategori.strip().lower()
    prioritas_lower = prioritas.strip().lower()
    status_lower = status.strip().lower()

    for tugas in daftar_tugas:
        judul_item = _teks_aman(tugas.get("judul"))
        deskripsi_item = _teks_aman(tugas.get("deskripsi"))
        kategori_item = _teks_aman(tugas.get("kategori"))
        prioritas_item = _teks_aman(tugas.get("prioritas"))
        status_item = _teks_aman(tugas.get("status"))

        if kunci_lower:
            gabungan = (
                judul_item
                + " "
                + deskripsi_item
                + " "
                + kategori_item
            ).lower()
            if kunci_lower not in gabungan:
                continue

        if kategori_lower:
            if kategori_item.lower() != kategori_lower:
                continue

        if prioritas_lower:
            if prioritas_item.lower() != prioritas_lower:
                continue

        if status_lower:
            if status_item.lower() != status_lower:
                continue

        hasil.append(tugas)

    return hasil


def hitung_statistik(daftar_tugas, sekarang=None):
    """Menghitung jumlah tugas per status, jumlah terlambat, dan persentase progres."""
    total = len(daftar_tugas)
    selesai = 0
    dikerjakan = 0
    belum = 0
    terlambat = 0

    for tugas in daftar_tugas:
        status_item = tugas.get("status", "Belum")
        if status_item == "Selesai":
            selesai += 1
        elif status_item == "Dikerjakan":
            dikerjakan += 1
        else:
            belum += 1

        if status_item != "Selesai":
            label = waktu.label_tenggat(tugas.get("deadline", ""), status_item, sekarang)
            if label == "Terlambat":
                terlambat += 1

    if total > 0:
        persentase = (selesai / total) * 100.0
    else:
        persentase = 0.0

    return {
        "total": total,
        "selesai": selesai,
        "dikerjakan": dikerjakan,
        "belum": belum,
        "terlambat": terlambat,
        "persentase": persentase,
    }


def _kunci_deadline(item):
    """Kunci pengurutan tugas berdasarkan deadline."""
    return item.get("deadline", "")


def ambil_ringkasan_tenggat(daftar_tugas, sekarang=None):
    """Mengembalikan tuple (daftar_mendesak, daftar_terlambat) untuk Kabar Hari Ini."""
    mendesak = []
    terlambat = []

    for tugas in daftar_tugas:
        status_item = tugas.get("status", "Belum")
        if status_item == "Selesai":
            continue

        label = waktu.label_tenggat(tugas.get("deadline", ""), status_item, sekarang)
        if label == "Terlambat":
            terlambat.append(tugas)
        elif label == "Mendesak":
            mendesak.append(tugas)

    mendesak_urut = sorted(mendesak, key=_kunci_deadline)
    terlambat_urut = sorted(terlambat, key=_kunci_deadline)
    return mendesak_urut, terlambat_urut


def tampilkan_tabel_tugas(daftar_tugas, sekarang=None):
    """Menampilkan daftar tugas dalam bentuk tabel ASCII berwarna."""
    if not daftar_tugas:
        tampilan.cetak_peringatan("Belum ada tugas yang sesuai.")
        return

    header = ["ID", "Judul", "Deadline", "Sisa Waktu", "Prioritas", "Status"]
    baris_data = []

    for tugas in daftar_tugas:
        status_item = _teks_aman(tugas.get("status"), "Belum")
        deadline_str = _teks_aman(tugas.get("deadline"))
        judul_item = _teks_aman(tugas.get("judul"))
        prioritas_item = _teks_aman(tugas.get("prioritas"))
        label = waktu.label_tenggat(deadline_str, status_item, sekarang)
        teks_sisa = waktu.format_sisa_waktu(deadline_str, status_item, sekarang)

        warna_sisa = tampilan.kode_warna_tenggat(label)
        warna_prio = tampilan.kode_warna_prioritas(prioritas_item)

        if status_item == "Selesai":
            teks_status = tampilan.warnai(status_item, tampilan.HIJAU)
        elif status_item == "Dikerjakan":
            teks_status = tampilan.warnai(status_item, tampilan.CYAN)
        else:
            teks_status = status_item

        baris_data.append([
            _teks_aman(tugas.get("id")),
            tampilan.potong_teks(judul_item, 26),
            waktu.format_deadline_singkat(deadline_str),
            tampilan.warnai(teks_sisa, warna_sisa),
            tampilan.warnai(prioritas_item, warna_prio),
            teks_status,
        ])

    print(tampilan.buat_tabel(header, baris_data))


def tampilkan_detail_tugas(tugas, sekarang=None):
    """Menampilkan detail lengkap satu tugas dalam tampilan kartu ASCII."""
    status_item = _teks_aman(tugas.get("status"), "Belum")
    deadline_str = _teks_aman(tugas.get("deadline"))
    label = waktu.label_tenggat(deadline_str, status_item, sekarang)
    teks_sisa = waktu.format_sisa_waktu(deadline_str, status_item, sekarang)

    if status_item == "Selesai":
        sisa_tampil = tampilan.warnai("Selesai", tampilan.HIJAU)
    else:
        sisa_tampil = tampilan.warnai(
            teks_sisa + " (" + label + ")",
            tampilan.kode_warna_tenggat(label),
        )

    deskripsi = _teks_aman(tugas.get("deskripsi"))
    if not deskripsi:
        deskripsi = "-"

    kategori = _teks_aman(tugas.get("kategori"), "-")
    if not kategori:
        kategori = "-"

    prioritas = _teks_aman(tugas.get("prioritas"))
    prioritas_tampil = tampilan.warnai(prioritas, tampilan.kode_warna_prioritas(prioritas))

    baris = [
        "ID           : " + _teks_aman(tugas.get("id")),
        "Judul        : " + _teks_aman(tugas.get("judul")),
        "Kategori     : " + kategori,
        "Deskripsi    : " + deskripsi,
        "Deadline     : " + waktu.format_deadline_lengkap(deadline_str),
        "Sisa waktu   : " + sisa_tampil,
        "Prioritas    : " + prioritas_tampil,
        "Status       : " + status_item,
        "Dibuat pada  : " + waktu.format_tanggal_saja(tugas.get("dibuat_pada")),
    ]

    if tugas.get("selesai_pada"):
        baris.append("Selesai pada : " + waktu.format_deadline_lengkap(tugas["selesai_pada"]))

    judul_kartu = "DETAIL TUGAS #" + _teks_aman(tugas.get("id"))
    print(tampilan.buat_kotak(judul_kartu, baris, lebar_min=58))


def _input_teks_wajib(pesan, nilai_lama=None):
    """Meminta input teks yang tidak boleh kosong."""
    while True:
        if nilai_lama is not None:
            prompt = pesan + " (Enter = " + nilai_lama + "): "
        else:
            prompt = pesan + ": "

        masukan = input(prompt).strip()
        if masukan == "" and nilai_lama is not None:
            return nilai_lama
        if masukan:
            return masukan

        tampilan.cetak_error(pesan + " tidak boleh kosong.")


def _input_deadline(nilai_lama=None):
    """Meminta input deadline format YYYY-MM-DD HH:MM dengan konfirmasi jika sudah lewat."""
    while True:
        if nilai_lama is not None:
            prompt = "Deadline (YYYY-MM-DD HH:MM, Enter = " + nilai_lama + "): "
        else:
            prompt = "Deadline (YYYY-MM-DD HH:MM, contoh 2026-12-04 17:00): "

        masukan = input(prompt).strip()
        if masukan == "" and nilai_lama is not None:
            return nilai_lama

        if not waktu.validasi_deadline(masukan):
            tampilan.cetak_error(
                "Format deadline tidak valid. Gunakan format YYYY-MM-DD HH:MM."
            )
            continue

        if waktu.apakah_di_masa_lalu(masukan):
            tampilan.cetak_peringatan("Deadline yang dimasukkan sudah lewat dari waktu sekarang.")
            if not tampilan.minta_konfirmasi("Tetap gunakan deadline ini?"):
                continue

        return masukan


def _interaksi_detail_tugas(daftar_tugas_tampil):
    """Memungkinkan pengguna melihat Detail Tugas dengan mengetik ID tugas."""
    while True:
        masukan = input("\nKetik ID tugas untuk melihat detail (Enter untuk kembali): ").strip()
        if not masukan:
            break

        if not masukan.isdigit():
            tampilan.cetak_error("ID tugas harus berupa angka.")
            continue

        tugas = cari_tugas_by_id(daftar_tugas_tampil, int(masukan))
        if tugas is None:
            tampilan.cetak_error("Tugas dengan ID #" + masukan + " tidak ada di daftar ini.")
            continue

        print()
        tampilkan_detail_tugas(tugas)


def menu_tambah_tugas(data):
    """Alur interaktif untuk menambahkan tugas baru."""
    print("--- Tambah Tugas Baru ---\n")
    judul = _input_teks_wajib("Judul tugas")
    deskripsi = input("Deskripsi (opsional, Enter jika kosong): ").strip()
    kategori = tampilan.pilih_dari_daftar("\nPilih kategori:", KATEGORI)
    print()
    deadline = _input_deadline()
    print()
    prioritas = tampilan.pilih_dari_daftar("Pilih prioritas:", PRIORITAS)

    tugas_baru = tambah_tugas_data(
        data["tugas"],
        judul,
        deskripsi,
        kategori,
        deadline,
        prioritas,
    )
    print()
    tampilan.cetak_sukses(
        "Tugas #" + str(tugas_baru["id"]) + " '" + tugas_baru["judul"] + "' berhasil ditambahkan."
    )
    return True


def menu_lihat_semua_tugas(data):
    """Menampilkan semua tugas dan memungkinkan membuka Detail Tugas lewat ID."""
    print("--- Daftar Semua Tugas ---\n")
    daftar_tugas = data["tugas"]
    tampilkan_tabel_tugas(daftar_tugas)
    if daftar_tugas:
        _interaksi_detail_tugas(daftar_tugas)
    else:
        tampilan.jeda_enter()


def menu_ubah_status(data):
    """Alur interaktif untuk mengubah status tugas."""
    print("--- Ubah Status Tugas ---\n")
    daftar_tugas = data["tugas"]
    if not daftar_tugas:
        tampilan.cetak_peringatan("Belum ada tugas untuk diubah statusnya.")
        return False

    tampilkan_tabel_tugas(daftar_tugas)
    masukan_id = input("\nMasukkan ID tugas (Enter untuk batal): ").strip()
    if not masukan_id:
        return False

    if not masukan_id.isdigit():
        tampilan.cetak_error("ID tugas harus berupa angka.")
        return False

    tugas = cari_tugas_by_id(daftar_tugas, int(masukan_id))
    if tugas is None:
        tampilan.cetak_error("Tugas dengan ID #" + masukan_id + " tidak ditemukan.")
        return False

    status_lama = _teks_aman(tugas.get("status"), "Belum")
    judul_lama = _teks_aman(tugas.get("judul"))
    print("\nTugas dipilih: #" + _teks_aman(tugas.get("id")) + " - " + judul_lama)
    print("Status saat ini: " + status_lama + "\n")
    status_baru = tampilan.pilih_dari_daftar("Pilih status baru:", STATUS, status_lama)

    ubah_status_data(daftar_tugas, tugas["id"], status_baru)
    tampilan.cetak_sukses(
        "Status tugas #" + str(tugas["id"]) + " berhasil diubah menjadi '" + status_baru + "'."
    )
    return True


def menu_edit_tugas(data):
    """Alur interaktif untuk mengubah data tugas yang sudah ada."""
    print("--- Edit Tugas ---\n")
    daftar_tugas = data["tugas"]
    if not daftar_tugas:
        tampilan.cetak_peringatan("Belum ada tugas untuk diedit.")
        return False

    tampilkan_tabel_tugas(daftar_tugas)
    masukan_id = input("\nMasukkan ID tugas yang ingin diedit (Enter untuk batal): ").strip()
    if not masukan_id:
        return False

    if not masukan_id.isdigit():
        tampilan.cetak_error("ID tugas harus berupa angka.")
        return False

    tugas = cari_tugas_by_id(daftar_tugas, int(masukan_id))
    if tugas is None:
        tampilan.cetak_error("Tugas dengan ID #" + masukan_id + " tidak ditemukan.")
        return False

    print("\nKosongkan (tekan Enter) jika ingin mempertahankan data lama.\n")
    judul_baru = _input_teks_wajib("Judul tugas", _teks_aman(tugas.get("judul")))

    deskripsi_lama = _teks_aman(tugas.get("deskripsi"))
    label_deskripsi = deskripsi_lama if deskripsi_lama else "-"
    deskripsi_input = input(
        "Deskripsi (Enter = " + label_deskripsi + ", '-' untuk kosongkan): "
    ).strip()
    if deskripsi_input == "-":
        deskripsi_baru = ""
    elif deskripsi_input:
        deskripsi_baru = deskripsi_input
    else:
        deskripsi_baru = deskripsi_lama

    print()
    kategori_lama = _teks_aman(tugas.get("kategori"), KATEGORI[0])
    if kategori_lama not in KATEGORI:
        kategori_lama = "Lainnya"
    kategori_baru = tampilan.pilih_dari_daftar(
        "Pilih kategori:", KATEGORI, kategori_lama
    )
    print()
    deadline_baru = _input_deadline(_teks_aman(tugas.get("deadline")))
    print()
    prioritas_lama = _teks_aman(tugas.get("prioritas"), PRIORITAS[0])
    if prioritas_lama not in PRIORITAS:
        prioritas_lama = PRIORITAS[0]
    prioritas_baru = tampilan.pilih_dari_daftar(
        "Pilih prioritas:", PRIORITAS, prioritas_lama
    )

    edit_tugas_data(
        daftar_tugas,
        tugas["id"],
        judul=judul_baru,
        deskripsi=deskripsi_baru,
        kategori=kategori_baru,
        deadline=deadline_baru,
        prioritas=prioritas_baru,
    )
    print()
    tampilan.cetak_sukses("Tugas #" + str(tugas["id"]) + " berhasil diperbarui.")
    return True


def menu_hapus_tugas(data):
    """Alur interaktif untuk menghapus tugas dengan konfirmasi y/n."""
    print("--- Hapus Tugas ---\n")
    daftar_tugas = data["tugas"]
    if not daftar_tugas:
        tampilan.cetak_peringatan("Belum ada tugas untuk dihapus.")
        return False

    tampilkan_tabel_tugas(daftar_tugas)
    masukan_id = input("\nMasukkan ID tugas yang ingin dihapus (Enter untuk batal): ").strip()
    if not masukan_id:
        return False

    if not masukan_id.isdigit():
        tampilan.cetak_error("ID tugas harus berupa angka.")
        return False

    tugas = cari_tugas_by_id(daftar_tugas, int(masukan_id))
    if tugas is None:
        tampilan.cetak_error("Tugas dengan ID #" + masukan_id + " tidak ditemukan.")
        return False

    konfirmasi = tampilan.minta_konfirmasi(
        "Yakin ingin menghapus tugas #" + _teks_aman(tugas.get("id")) + " '" + _teks_aman(tugas.get("judul")) + "'?"
    )
    if konfirmasi:
        hapus_tugas_data(daftar_tugas, tugas["id"])
        tampilan.cetak_sukses("Tugas #" + str(tugas["id"]) + " berhasil dihapus.")
        return True

    tampilan.cetak_peringatan("Penghapusan dibatalkan.")
    return False


def menu_cari_dan_filter(data):
    """Alur interaktif untuk mencari/menyaring tugas dan melihat Detail Tugas."""
    print("--- Cari dan Filter Tugas ---\n")
    daftar_tugas = data["tugas"]
    if not daftar_tugas:
        tampilan.cetak_peringatan("Belum ada tugas yang tersimpan.")
        tampilan.jeda_enter()
        return

    opsi = (
        "Cari berdasarkan kata kunci",
        "Filter berdasarkan kategori",
        "Filter berdasarkan prioritas",
        "Filter berdasarkan status",
    )
    pilihan = tampilan.pilih_dari_daftar("Pilih metode pencarian/filter:", opsi)
    print()

    hasil = []
    if pilihan == opsi[0]:
        kata_kunci = input("Masukkan kata kunci: ").strip()
        hasil = filter_tugas(daftar_tugas, kata_kunci=kata_kunci)
    elif pilihan == opsi[1]:
        kat = tampilan.pilih_dari_daftar("Pilih kategori:", KATEGORI)
        hasil = filter_tugas(daftar_tugas, kategori=kat)
    elif pilihan == opsi[2]:
        prio = tampilan.pilih_dari_daftar("Pilih prioritas:", PRIORITAS)
        hasil = filter_tugas(daftar_tugas, prioritas=prio)
    elif pilihan == opsi[3]:
        stat = tampilan.pilih_dari_daftar("Pilih status:", STATUS)
        hasil = filter_tugas(daftar_tugas, status=stat)

    print("\nHasil Pencarian (" + str(len(hasil)) + " tugas):")
    tampilkan_tabel_tugas(hasil)
    if hasil:
        _interaksi_detail_tugas(hasil)
    else:
        tampilan.jeda_enter()


def menu_statistik(data, sekarang=None):
    """Menampilkan ringkasan statistik jumlah tugas dan progress bar."""
    stat = hitung_statistik(data["tugas"], sekarang)
    bar = tampilan.buat_progress_bar(stat["persentase"])

    terlambat_teks = str(stat["terlambat"])
    if stat["terlambat"] > 0:
        terlambat_teks = tampilan.warnai(terlambat_teks, tampilan.MERAH_TEBAL)

    baris = [
        "Total tugas        : " + str(stat["total"]),
        "Selesai            : " + tampilan.warnai(str(stat["selesai"]), tampilan.HIJAU),
        "Dikerjakan         : " + tampilan.warnai(str(stat["dikerjakan"]), tampilan.CYAN),
        "Belum dikerjakan   : " + str(stat["belum"]),
        "Terlambat          : " + terlambat_teks,
        "Progres keseluruhan: " + tampilan.warnai(bar, tampilan.HIJAU),
    ]
    print(tampilan.buat_kotak("STATISTIK TUGAS", baris))
