"""Modul Gemini Live untuk mengendalikan Pawarta CLI lewat suara (Mode AI)."""

import asyncio
from datetime import datetime
import importlib.util
import os

import pawarta

# Konfigurasi audio PyAudio
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE = 512

MODEL = "gemini-2.5-flash-native-audio-preview-09-2025"
FILE_ENV = ".env"


# ==============================================================================
# 1. PENYIAPAN DEPENDENSI & API KEY
# ==============================================================================

def cek_dependensi():
    """Mengecek apakah library google-genai, pyaudio, dan python-dotenv terpasang."""
    kurang = []
    if importlib.util.find_spec("google.genai") is None:
        kurang.append("google-genai")
    if importlib.util.find_spec("pyaudio") is None:
        kurang.append("pyaudio")
    if importlib.util.find_spec("dotenv") is None:
        kurang.append("python-dotenv")
    return kurang


def ambil_api_key(path_env=FILE_ENV):
    """Memuat .env lalu mengambil GEMINI_API_KEY (atau meminta input jika belum ada)."""
    from dotenv import load_dotenv
    load_dotenv(path_env)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        return api_key

    print("[!] GEMINI_API_KEY belum ada di environment maupun file .env.")
    api_key = input("Masukkan GEMINI_API_KEY (Enter untuk batal): ").strip()
    if api_key:
        with open(path_env, "w", encoding="utf-8") as berkas:
            berkas.write(f"GEMINI_API_KEY={api_key}\n")
        print(f"[OK] API key disimpan ke {path_env}.")
    return api_key


# ==============================================================================
# 2. DEFINISI TOOLS & EKSEKUSI PERINTAH KE DATA PAWARTA
# ==============================================================================

def buat_deklarasi_tools():
    """Mengembalikan daftar deklarasi fungsi (tools) untuk Gemini Live."""
    return [
        {
            "function_declarations": [
                {
                    "name": "lihat_semua_tugas",
                    "description": "Membaca semua daftar tugas yang ada di Pawarta beserta sisa waktu dan statusnya.",
                    "parameters": {"type": "OBJECT", "properties": {}},
                },
                {
                    "name": "lihat_detail_tugas",
                    "description": "Membaca detail lengkap satu tugas berdasarkan ID tugas.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "id_tugas": {"type": "INTEGER", "description": "Nomor ID tugas."},
                        },
                        "required": ["id_tugas"],
                    },
                },
                {
                    "name": "tambah_tugas",
                    "description": "Menambahkan tugas baru ke Pawarta.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "judul": {"type": "STRING", "description": "Judul tugas."},
                            "deadline": {
                                "type": "STRING",
                                "description": "Batas waktu format YYYY-MM-DD HH:MM.",
                            },
                            "prioritas": {
                                "type": "STRING",
                                "description": "Prioritas: Tinggi, Sedang, atau Rendah.",
                            },
                            "deskripsi": {
                                "type": "STRING",
                                "description": "Deskripsi tambahan tugas (opsional).",
                            },
                        },
                        "required": ["judul", "deadline"],
                    },
                },
                {
                    "name": "ubah_status_tugas",
                    "description": "Mengubah status tugas menjadi Belum, Dikerjakan, atau Selesai.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "id_tugas": {"type": "INTEGER", "description": "Nomor ID tugas."},
                            "status_baru": {
                                "type": "STRING",
                                "description": "Status baru: Belum, Dikerjakan, atau Selesai.",
                            },
                        },
                        "required": ["id_tugas", "status_baru"],
                    },
                },
                {
                    "name": "edit_tugas",
                    "description": "Mengubah data tugas yang sudah ada berdasarkan ID.",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "id_tugas": {"type": "INTEGER", "description": "Nomor ID tugas."},
                            "judul": {"type": "STRING", "description": "Judul baru (opsional)."},
                            "deskripsi": {"type": "STRING", "description": "Deskripsi baru (opsional)."},
                            "deadline": {
                                "type": "STRING",
                                "description": "Deadline baru format YYYY-MM-DD HH:MM (opsional).",
                            },
                            "prioritas": {
                                "type": "STRING",
                                "description": "Prioritas baru: Tinggi, Sedang, atau Rendah (opsional).",
                            },
                        },
                        "required": ["id_tugas"],
                    },
                },
                {
                    "name": "hapus_tugas",
                    "description": (
                        "Menghapus tugas berdasarkan ID. PENTING: Selalu minta konfirmasi lisan "
                        "dari pengguna terlebih dahulu sebelum memanggil fungsi ini."
                    ),
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "id_tugas": {"type": "INTEGER", "description": "Nomor ID tugas."},
                        },
                        "required": ["id_tugas"],
                    },
                },
                {
                    "name": "keluar_mode_ai",
                    "description": "Mengakhiri sesi Mode AI dan kembali ke Menu Utama Pawarta.",
                    "parameters": {"type": "OBJECT", "properties": {}},
                },
            ]
        }
    ]


def buat_instruksi_sistem():
    """Membuat instruksi sistem dengan konteks waktu saat ini."""
    sekarang = datetime.now().strftime(pawarta.FORMAT_WAKTU)
    return (
        "Kamu adalah Pawarta AI, asisten suara yang ramah untuk mengelola daftar tugas pengguna. "
        f"Waktu sekarang adalah {sekarang}. "
        "Gunakan bahasa Indonesia yang singkat, jelas, dan natural saat berbicara. "
        "Selalu gunakan tool yang tersedia untuk membaca, menambah, mengubah status, mengedit, "
        "atau menghapus tugas—jangan mengarang data tugas. "
        "Untuk deadline, ubah ucapan pengguna menjadi format YYYY-MM-DD HH:MM. "
        "PENTING: Sebelum memanggil hapus_tugas, wajib tanyakan konfirmasi lisan kepada pengguna "
        "terlebih dahulu dan sebutkan judul tugas yang akan dihapus."
    )


def _ubah_ke_int(nilai):
    """Mengubah nilai ID menjadi int secara aman, atau None jika tidak valid."""
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return None


def jalankan_tool_pawarta(nama_tool, argumen, data, nama_file=pawarta.NAMA_FILE):
    """Menjalankan perintah tool dari Gemini Live terhadap data Pawarta."""
    args = argumen if isinstance(argumen, dict) else {}
    daftar_tugas = data["tugas"]

    if nama_tool == "lihat_semua_tugas":
        ringkasan = []
        for t in daftar_tugas:
            ringkasan.append({
                "id": t["id"],
                "judul": t["judul"],
                "deadline": t["deadline"],
                "sisa_waktu": pawarta.format_sisa(t["deadline"], t["status"]),
                "label_tenggat": pawarta.label_tenggat(t["deadline"], t["status"]),
                "prioritas": t["prioritas"],
                "status": t["status"],
            })
        return {"jumlah": len(ringkasan), "tugas": ringkasan}

    if nama_tool == "lihat_detail_tugas":
        id_tugas = _ubah_ke_int(args.get("id_tugas"))
        t = pawarta.cari_tugas(daftar_tugas, id_tugas) if id_tugas is not None else None
        if t is None:
            return {"error": f"Tugas dengan ID {args.get('id_tugas')} tidak ditemukan."}
        return {
            "tugas": t,
            "sisa_waktu": pawarta.format_sisa(t["deadline"], t["status"]),
            "label_tenggat": pawarta.label_tenggat(t["deadline"], t["status"]),
        }

    if nama_tool == "tambah_tugas":
        judul = str(args.get("judul", "")).strip()
        deadline = str(args.get("deadline", "")).strip()
        prioritas = str(args.get("prioritas", "Sedang")).strip()
        deskripsi = str(args.get("deskripsi", "")).strip()

        if not judul:
            return {"error": "Judul tugas tidak boleh kosong."}
        if not pawarta.validasi_deadline(deadline):
            return {"error": "Format deadline harus YYYY-MM-DD HH:MM."}
        if prioritas not in pawarta.PRIORITAS:
            prioritas = "Sedang"

        tugas_baru = {
            "id": pawarta.id_baru(daftar_tugas),
            "judul": judul,
            "deskripsi": deskripsi,
            "deadline": deadline,
            "prioritas": prioritas,
            "status": "Belum",
            "dibuat_pada": datetime.now().strftime(pawarta.FORMAT_WAKTU),
            "selesai_pada": None,
        }
        daftar_tugas.append(tugas_baru)
        pawarta.simpan_data(data, nama_file)
        return {"berhasil": True, "tugas": tugas_baru}

    if nama_tool == "ubah_status_tugas":
        id_tugas = _ubah_ke_int(args.get("id_tugas"))
        status_baru = str(args.get("status_baru", "")).strip()
        t = pawarta.cari_tugas(daftar_tugas, id_tugas) if id_tugas is not None else None
        if t is None:
            return {"error": f"Tugas dengan ID {args.get('id_tugas')} tidak ditemukan."}
        if status_baru not in pawarta.STATUS:
            return {"error": "Status harus Belum, Dikerjakan, atau Selesai."}

        if status_baru == "Selesai":
            if t["status"] != "Selesai" or not t.get("selesai_pada"):
                t["selesai_pada"] = datetime.now().strftime(pawarta.FORMAT_WAKTU)
        else:
            t["selesai_pada"] = None
        t["status"] = status_baru
        pawarta.simpan_data(data, nama_file)
        return {"berhasil": True, "tugas": t}

    if nama_tool == "edit_tugas":
        id_tugas = _ubah_ke_int(args.get("id_tugas"))
        t = pawarta.cari_tugas(daftar_tugas, id_tugas) if id_tugas is not None else None
        if t is None:
            return {"error": f"Tugas dengan ID {args.get('id_tugas')} tidak ditemukan."}

        if "judul" in args and str(args["judul"]).strip():
            t["judul"] = str(args["judul"]).strip()
        if "deskripsi" in args and args["deskripsi"] is not None:
            t["deskripsi"] = str(args["deskripsi"]).strip()
        if "deadline" in args and str(args["deadline"]).strip():
            deadline_baru = str(args["deadline"]).strip()
            if not pawarta.validasi_deadline(deadline_baru):
                return {"error": "Format deadline harus YYYY-MM-DD HH:MM."}
            t["deadline"] = deadline_baru
        if "prioritas" in args and str(args["prioritas"]).strip():
            prio_baru = str(args["prioritas"]).strip()
            if prio_baru not in pawarta.PRIORITAS:
                return {"error": "Prioritas harus Tinggi, Sedang, atau Rendah."}
            t["prioritas"] = prio_baru

        pawarta.simpan_data(data, nama_file)
        return {"berhasil": True, "tugas": t}

    if nama_tool == "hapus_tugas":
        id_tugas = _ubah_ke_int(args.get("id_tugas"))
        t = pawarta.cari_tugas(daftar_tugas, id_tugas) if id_tugas is not None else None
        if t is None:
            return {"error": f"Tugas dengan ID {args.get('id_tugas')} tidak ditemukan."}

        daftar_tugas.remove(t)
        pawarta.simpan_data(data, nama_file)
        return {"berhasil": True, "dihapus": t["judul"]}

    if nama_tool == "keluar_mode_ai":
        return {"berhasil": True, "pesan": "Menutup Mode AI dan kembali ke menu utama."}

    return {"error": f"Tool '{nama_tool}' tidak dikenal."}


# ==============================================================================
# 3. SESI AUDIO GEMINI LIVE (ASYNC)
# ==============================================================================

async def _dengar_mikrofon(pya, format_audio, antrean_mic, sumber_stream, stop_event):
    """Merekam suara dari mikrofon dan memasukkannya ke antrean."""
    mic_info = pya.get_default_input_device_info()
    stream = await asyncio.to_thread(
        pya.open,
        format=format_audio,
        channels=CHANNELS,
        rate=SEND_SAMPLE_RATE,
        input=True,
        input_device_index=mic_info["index"],
        frames_per_buffer=CHUNK_SIZE,
    )
    sumber_stream["mic"] = stream
    kwargs = {"exception_on_overflow": False} if __debug__ else {}

    while not stop_event.is_set():
        data_audio = await asyncio.to_thread(stream.read, CHUNK_SIZE, **kwargs)
        await antrean_mic.put({"data": data_audio, "mime_type": "audio/pcm"})


async def _kirim_audio(session, antrean_mic, stop_event):
    """Mengirim potongan audio dari mikrofon ke sesi Gemini Live."""
    while not stop_event.is_set():
        pesan = await antrean_mic.get()
        await session.send_realtime_input(audio=pesan)


async def _terima_respon(session, types, data, nama_file, antrean_speaker, stop_event):
    """Menerima audio, transkrip, dan perintah tool call dari Gemini Live."""
    mode_teks = None
    while not stop_event.is_set():
        turn = session.receive()
        async for response in turn:
            if response.tool_call:
                daftar_balasan = []
                ingin_keluar = False
                for call in response.tool_call.function_calls:
                    print(f"\n[AI menjalankan: {call.name}]")
                    mode_teks = None
                    hasil = jalankan_tool_pawarta(call.name, call.args, data, nama_file)
                    daftar_balasan.append(
                        types.FunctionResponse(
                            id=call.id,
                            name=call.name,
                            response=hasil,
                        )
                    )
                    if call.name == "keluar_mode_ai":
                        ingin_keluar = True

                await session.send_tool_response(function_responses=daftar_balasan)
                if ingin_keluar:
                    stop_event.set()
                    break

            sc = response.server_content
            if not sc:
                continue
            if sc.model_turn:
                for part in sc.model_turn.parts:
                    if part.inline_data and isinstance(part.inline_data.data, bytes):
                        antrean_speaker.put_nowait(part.inline_data.data)
            if sc.input_transcription and sc.input_transcription.text:
                if mode_teks != "input":
                    print("\nKamu : ", end="", flush=True)
                    mode_teks = "input"
                print(sc.input_transcription.text, end="", flush=True)
            if sc.output_transcription and sc.output_transcription.text:
                if mode_teks != "output":
                    print("\nAI   : ", end="", flush=True)
                    mode_teks = "output"
                print(sc.output_transcription.text, end="", flush=True)

        # Kosongkan antrean speaker jika terjadi interupsi
        while not antrean_speaker.empty():
            antrean_speaker.get_nowait()


async def _putar_audio(pya, format_audio, antrean_speaker, sumber_stream, stop_event):
    """Memutar audio balasan AI melalui speaker."""
    stream = await asyncio.to_thread(
        pya.open,
        format=format_audio,
        channels=CHANNELS,
        rate=RECEIVE_SAMPLE_RATE,
        output=True,
    )
    sumber_stream["speaker"] = stream

    while not stop_event.is_set():
        bytestream = await antrean_speaker.get()
        await asyncio.to_thread(stream.write, bytestream)


async def _jalankan_sesi_async(api_key, data, nama_file):
    """Menjalankan koneksi WebSocket Gemini Live dan seluruh task audio."""
    from google import genai
    from google.genai import types
    import pyaudio

    client = genai.Client(api_key=api_key, http_options={"api_version": "v1alpha"})
    pya = pyaudio.PyAudio()
    format_audio = pyaudio.paInt16

    config = {
        "response_modalities": ["AUDIO"],
        "system_instruction": buat_instruksi_sistem(),
        "tools": buat_deklarasi_tools(),
        "realtime_input_config": {
            "automatic_activity_detection": {
                "end_of_speech_sensitivity": "END_SENSITIVITY_HIGH",
                "silence_duration_ms": 500,
            }
        },
        "output_audio_transcription": {},
        "input_audio_transcription": {},
    }

    antrean_speaker = asyncio.Queue()
    antrean_mic = asyncio.Queue(maxsize=20)
    sumber_stream = {"mic": None, "speaker": None}
    stop_event = asyncio.Event()

    async def pantau_henti(task_group):
        await stop_event.wait()
        raise asyncio.CancelledError()

    try:
        async with client.aio.live.connect(model=MODEL, config=config) as live_session:
            print("Terhubung ke Gemini Live! Silakan mulai berbicara.")
            print("(Tekan Ctrl+C atau bilang 'keluar' untuk kembali ke Menu Utama)\n")
            async with asyncio.TaskGroup() as tg:
                tg.create_task(_kirim_audio(live_session, antrean_mic, stop_event))
                tg.create_task(_dengar_mikrofon(pya, format_audio, antrean_mic, sumber_stream, stop_event))
                tg.create_task(
                    _terima_respon(live_session, types, data, nama_file, antrean_speaker, stop_event)
                )
                tg.create_task(_putar_audio(pya, format_audio, antrean_speaker, sumber_stream, stop_event))
                tg.create_task(pantau_henti(tg))
    except (asyncio.CancelledError, KeyboardInterrupt):
        pass
    finally:
        for kunci in ("mic", "speaker"):
            if sumber_stream[kunci] is not None:
                sumber_stream[kunci].close()
        pya.terminate()
        print("\n[OK] Koneksi Gemini Live ditutup. Kembali ke Menu Utama.")


# ==============================================================================
# 4. TITIK MASUK MODE AI DARI PAWARTA
# ==============================================================================

def jalankan_mode_ai(data, nama_file=pawarta.NAMA_FILE):
    """Memeriksa syarat lalu menjalankan Mode AI Gemini Live."""
    print("--- Mode AI (Gemini Live) ---\n")
    kurang = cek_dependensi()
    if kurang:
        print(f"[X] Library belum terpasang: {', '.join(kurang)}")
        print("    Pasang dengan: pip install google-genai pyaudio python-dotenv")
        return

    api_key = ambil_api_key()
    if not api_key:
        print("[!] Mode AI dibatalkan.")
        return

    try:
        asyncio.run(_jalankan_sesi_async(api_key, data, nama_file))
    except KeyboardInterrupt:
        print("\n[OK] Mode AI dihentikan. Kembali ke Menu Utama.")
    except Exception as error:
        print(f"\n[X] Gagal menjalankan Gemini Live: {error}")
