"""Modul waktu untuk menghitung sisa tenggat dan memformat tanggal."""

from datetime import datetime

# TUPLE: data tetap nama hari dan bulan dalam bahasa Indonesia
NAMA_HARI = (
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
)

NAMA_BULAN_SINGKAT = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
)

FORMAT_DATETIME = "%Y-%m-%d %H:%M"


def parse_deadline(deadline_str):
    """Mengubah string 'YYYY-MM-DD HH:MM' menjadi objek datetime, atau None jika tidak valid."""
    if not isinstance(deadline_str, str):
        return None
    teks = deadline_str.strip()
    try:
        dt = datetime.strptime(teks, FORMAT_DATETIME)
        if dt.strftime(FORMAT_DATETIME) != teks:
            return None
        return dt
    except ValueError:
        return None


def validasi_deadline(deadline_str):
    """Mengembalikan True jika format deadline valid 'YYYY-MM-DD HH:MM'."""
    return parse_deadline(deadline_str) is not None


def apakah_di_masa_lalu(deadline_str, sekarang=None):
    """Mengembalikan True jika deadline sudah lewat dari waktu sekarang."""
    deadline = parse_deadline(deadline_str)
    if deadline is None:
        return False
    if sekarang is None:
        sekarang = datetime.now()
    return deadline < sekarang


def hitung_sisa(deadline_str, sekarang=None):
    """Mengembalikan tuple (hari, jam, terlambat) dari deadline."""
    deadline = datetime.strptime(deadline_str.strip(), FORMAT_DATETIME)
    if sekarang is None:
        sekarang = datetime.now()
    selisih = int((deadline - sekarang).total_seconds())
    terlambat = selisih < 0
    total_jam = abs(selisih) // 3600
    hari = total_jam // 24
    jam = total_jam % 24
    return hari, jam, terlambat


def label_tenggat(deadline_str, status="Belum", sekarang=None):
    """Menentukan label tenggat otomatis berdasarkan sisa waktu dan status tugas."""
    if status == "Selesai":
        return "Selesai"
    if parse_deadline(deadline_str) is None:
        return "Tidak valid"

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


def format_sisa_waktu(deadline_str, status="Belum", sekarang=None):
    """Mengubah sisa waktu menjadi teks ringkas, misalnya '3 hr 9 jam' atau 'Lewat 0 hr 8 jam'."""
    if status == "Selesai":
        return "Selesai"
    if parse_deadline(deadline_str) is None:
        return "-"

    hari, jam, terlambat = hitung_sisa(deadline_str, sekarang)
    if terlambat:
        return "Lewat " + str(hari) + " hr " + str(jam) + " jam"
    return str(hari) + " hr " + str(jam) + " jam"


def format_deadline_singkat(deadline_str):
    """Memformat '2026-12-04 17:00' menjadi '04 Des 17:00'."""
    dt = parse_deadline(deadline_str)
    if dt is None:
        return "" if deadline_str is None else str(deadline_str)
    bulan = NAMA_BULAN_SINGKAT[dt.month - 1]
    return dt.strftime("%d ") + bulan + dt.strftime(" %H:%M")


def format_deadline_lengkap(deadline_str):
    """Memformat '2026-12-04 17:00' menjadi '04 Des 2026, 17:00'."""
    dt = parse_deadline(deadline_str)
    if dt is None:
        return "" if deadline_str is None else str(deadline_str)
    bulan = NAMA_BULAN_SINGKAT[dt.month - 1]
    return dt.strftime("%d ") + bulan + dt.strftime(" %Y, %H:%M")


def format_tanggal_saja(waktu_str):
    """Memformat '2026-11-26 09:00' menjadi '26 Nov 2026'."""
    dt = parse_deadline(waktu_str)
    if dt is None:
        return "" if waktu_str is None else str(waktu_str)
    bulan = NAMA_BULAN_SINGKAT[dt.month - 1]
    return dt.strftime("%d ") + bulan + dt.strftime(" %Y")


def tanggal_hari_ini_teks(sekarang=None):
    """Mengembalikan teks tanggal lengkap hari ini, misalnya 'Selasa, 01 Des 2026'."""
    if sekarang is None:
        sekarang = datetime.now()
    hari = NAMA_HARI[sekarang.weekday()]
    bulan = NAMA_BULAN_SINGKAT[sekarang.month - 1]
    return hari + ", " + sekarang.strftime("%d ") + bulan + sekarang.strftime(" %Y")


def waktu_sekarang_str(sekarang=None):
    """Mengembalikan waktu sekarang dalam format 'YYYY-MM-DD HH:MM'."""
    if sekarang is None:
        sekarang = datetime.now()
    return sekarang.strftime(FORMAT_DATETIME)
