import json
import os
import shutil
import textwrap
from datetime import datetime, timedelta

# ---------------------------------------------------------------- PENGATURAN
NAMA_APLIKASI = "PENDAFTARAN KURSUS ONLINE"
FOLDER = os.path.dirname(os.path.abspath(__file__))
FOLDER_DATA = os.path.join(FOLDER, "data_kursus")
FOLDER_BACKUP = os.path.join(FOLDER, "backup_kursus")
FOLDER_SERTIFIKAT = os.path.join(FOLDER, "sertifikat")
LEBAR = 110
PER_HALAMAN = 8

KATEGORI = ["Pemrograman", "Data Science", "Desain", "Bisnis", "Bahasa", "Pemasaran", "Lainnya"]
LEVEL = ["Pemula", "Menengah", "Mahir"]
BAHASA = ["Indonesia", "Inggris"]
PERAN = ["pelajar", "pengajar", "admin"]
STATUS_KURSUS = ["draf", "menunggu", "terbit", "ditolak", "arsip"]
JENIS_TRANSAKSI = ["topup", "pembelian", "refund", "penjualan", "penarikan", "penyesuaian"]

POTONGAN_PLATFORM = 0.30    # platform ambil 30%, pengajar dapat 70%
HARI_REFUND = 30
MAKS_PROGRES_REFUND = 30    # refund hanya jika progres belajar paling banyak 30%
MIN_TARIK = 50000
MIN_MATERI = 3              # jumlah materi minimal agar kursus bisa diajukan
MIN_PESERTA_LARIS = 3
MIN_ULASAN_TOP = 3
HARI_BARU = 30

# ---------------------------------------------------------------- DATA
data_pengguna = {}
data_kursus = {}
data_pendaftaran = {}
data_kupon = {}
data_transaksi = {}
data_pertanyaan = {}
data_pengumuman = {}
data_notifikasi = {}

SEMUA_TABEL = {
    "pengguna": data_pengguna,
    "kursus": data_kursus,
    "pendaftaran": data_pendaftaran,
    "kupon": data_kupon,
    "transaksi": data_transaksi,
    "pertanyaan": data_pertanyaan,
    "pengumuman": data_pengumuman,
    "notifikasi": data_notifikasi,
}

AWALAN_ID = {
    "pengguna": "USR", "kursus": "KRS", "pendaftaran": "DFT", "kupon": "KPN",
    "transaksi": "TRX", "pertanyaan": "TNY", "pengumuman": "PGM", "notifikasi": "NTF",
}


# ---------------------------------------------------------------- FUNGSI KECIL
def sekarang():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def hari_ini():
    return datetime.now().strftime("%Y-%m-%d")


def hari_lalu(jumlah):
    return (datetime.now() - timedelta(days=jumlah)).strftime("%Y-%m-%d %H:%M")


def tanggal_nanti(jumlah):
    return (datetime.now() + timedelta(days=jumlah)).strftime("%Y-%m-%d")


def selisih_hari(waktu):
    return (datetime.now() - datetime.strptime(waktu, "%Y-%m-%d %H:%M")).days


def rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def rupiah_bertanda(angka):
    if angka >= 0:
        return "+" + rupiah(angka)
    return "-" + rupiah(abs(angka))


def format_durasi(menit):
    jam = int(menit) // 60
    sisa = int(menit) % 60
    if jam > 0:
        return f"{jam}j {sisa:02d}m"
    return f"{sisa}m"


def bar_progres(persen):
    isi = int(20 * persen / 100)
    return "[" + "#" * isi + "." * (20 - isi) + f"] {persen}%"


def username_valid(teks):
    if len(teks) < 4 or len(teks) > 20:
        return False
    for huruf in teks:
        if not (huruf.isalnum() or huruf == "_"):
            return False
    return True


def email_valid(teks):
    if " " in teks or teks.count("@") != 1:
        return False
    depan, domain = teks.split("@")
    return depan != "" and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def kode_kupon_valid(teks):
    return teks.isalnum() and 4 <= len(teks) <= 15


def tanggal_valid(teks):
    try:
        datetime.strptime(teks, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def urutkan_berdasarkan(daftar, kolom, terbalik=False):
    # mengurutkan daftar dictionary berdasarkan satu kolom
    return sorted(daftar, key=lambda item: item[kolom], reverse=terbalik)


# ---------------------------------------------------------------- TAMPILAN & INPUT
def bersihkan_layar():
    os.system("cls" if os.name == "nt" else "clear")


def banner(judul_halaman, sub=""):
    bersihkan_layar()
    print("=" * LEBAR)
    print(NAMA_APLIKASI.center(LEBAR))
    print("-" * LEBAR)
    print(judul_halaman.upper().center(LEBAR))
    if sub:
        print(sub.center(LEBAR))
    print("=" * LEBAR)


def garis_bagian(teks):
    print(f"\n  --- {teks} " + "-" * max(3, LEBAR - len(teks) - 9))


def sukses(pesan):
    print(f"  [OK] {pesan}")


def peringatan(pesan):
    print(f"  [!]  {pesan}")


def info(pesan):
    print(f"  [i]  {pesan}")


def tunggu():
    input("\n  Tekan Enter untuk lanjut...")


def konfirmasi(pertanyaan):
    while True:
        jawab = input(f"  {pertanyaan} (y/t): ").strip().lower()
        if jawab in ("y", "ya"):
            return True
        if jawab in ("t", "tidak", "n"):
            return False
        peringatan("Jawab dengan 'y' (ya) atau 't' (tidak).")


def minta_teks(label, default="", wajib=True):
    tampil_default = f" [{default}]" if default else ""
    while True:
        isi = input(f"  {label}{tampil_default}: ").strip()
        if isi == "" and default:
            isi = str(default)
        if isi == "" and wajib:
            peringatan("Kolom ini wajib diisi.")
            continue
        return isi


def minta_teks_min(label, panjang_min, default=""):
    while True:
        isi = minta_teks(label, default)
        if len(isi) >= panjang_min:
            return isi
        peringatan(f"Minimal {panjang_min} karakter.")


def minta_angka(label, terkecil=None, terbesar=None, default=None, wajib=True):
    while True:
        tampil_default = f" [{default}]" if default is not None else ""
        isi = input(f"  {label}{tampil_default}: ").strip()
        if isi == "":
            if default is not None:
                return default
            if wajib:
                peringatan("Kolom ini wajib diisi.")
                continue
            return None
        try:
            if not isi.lstrip("-").isdigit():
                raise ValueError
            angka = int(isi)
        except ValueError:
            peringatan("Masukkan angka bulat yang valid.")
            continue
        if terkecil is not None and angka < terkecil:
            peringatan(f"Nilai minimal {terkecil}.")
            continue
        if terbesar is not None and angka > terbesar:
            peringatan(f"Nilai maksimal {terbesar}.")
            continue
        return angka


def minta_password(label="Password"):
    return input(f"  {label}: ")


def minta_daftar(label, lama=None, batas=8):
    if lama:
        print(f"  {label} saat ini:")
        for item in lama:
            print(f"    - {item}")
        if not konfirmasi(f"Ganti {label}?"):
            return lama
    print(f"  Isi {label} (satu per baris, baris kosong untuk selesai, maks {batas}):")
    hasil = []
    while len(hasil) < batas:
        baris = input(f"   {len(hasil) + 1}. ").strip()
        if baris == "":
            break
        hasil.append(baris)
    return hasil


def menu(pilihan):
    print()
    kunci_valid = []
    for kunci, teks in pilihan:
        print(f"   [{kunci}] {teks}")
        kunci_valid.append(kunci)
    while True:
        jawab = input("\n  Pilih menu > ").strip().lower()
        if jawab in kunci_valid:
            return jawab
        peringatan("Pilihan tidak valid, coba lagi.")


def pilih(label, daftar, default="", boleh_kosong=False):
    nomor = 1
    for item in daftar:
        print(f"   {nomor}. {item}")
        nomor += 1
    tampil_default = f" [{default}]" if default else ""
    while True:
        isi = input(f"  {label}{tampil_default}: ").strip()
        if isi == "":
            if default:
                return default
            if boleh_kosong:
                return ""
        if isi.isascii() and isi.isdigit() and 1 <= int(isi) <= len(daftar):
            return daftar[int(isi) - 1]
        for item in daftar:
            if item.lower() == isi.lower():
                return item
        peringatan("Pilih salah satu nomor yang tersedia.")


def potong(teks, lebar):
    teks = str(teks)
    if len(teks) <= lebar:
        return teks
    return teks[:lebar - 3] + "..."


def cetak_tabel(kepala, lebar, baris, kosong="Tidak ada data untuk ditampilkan."):
    if len(baris) == 0:
        print(f"\n  {kosong}\n")
        return
    garis_kepala = ""
    for i in range(len(kepala)):
        garis_kepala += potong(kepala[i], lebar[i]).ljust(lebar[i]) + "  "
    print("\n  " + garis_kepala)
    print("  " + "-" * len(garis_kepala))
    for isi in baris:
        teks = ""
        for i in range(len(isi)):
            teks += potong(isi[i], lebar[i]).ljust(lebar[i]) + "  "
        print("  " + teks)
    print()


# ---------------------------------------------------------------- SIMPAN & MUAT DATA
def muat_data():
    os.makedirs(FOLDER_DATA, exist_ok=True)
    for nama, tabel in SEMUA_TABEL.items():
        path = os.path.join(FOLDER_DATA, nama + ".json")
        if not os.path.exists(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                tabel.update(json.load(f))
        except (ValueError, TypeError):
            shutil.copy(path, path + ".rusak")
            peringatan(f"File {nama}.json rusak. Salinannya disimpan sebagai {nama}.json.rusak")


def simpan_data():
    for nama, tabel in SEMUA_TABEL.items():
        path = os.path.join(FOLDER_DATA, nama + ".json")
        sementara = path + ".tmp"
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(tabel, f, indent=4, ensure_ascii=False)
        os.replace(sementara, path)


def id_baru(nama_tabel):
    tabel = SEMUA_TABEL[nama_tabel]
    terbesar = 0
    kunci_dipakai = list(tabel)
    if nama_tabel == "pengguna":
        # riwayat transaksi tetap menyimpan ID pengguna yang sudah dihapus; jangan dipakai ulang
        for tx in data_transaksi.values():
            kunci_dipakai.append(tx["pengguna_id"])
    for kunci in kunci_dipakai:
        angka = kunci[3:]
        if angka.isdigit() and int(angka) > terbesar:
            terbesar = int(angka)
    return AWALAN_ID[nama_tabel] + str(terbesar + 1).zfill(3)


# ---------------------------------------------------------------- PENGGUNA, DOMPET, NOTIFIKASI
def buat_pengguna(username, password, nama, email, peran, headline="", bio=""):
    uid = id_baru("pengguna")
    data_pengguna[uid] = {
        "id": uid, "username": username, "password": password,
        "nama": nama, "email": email, "peran": peran, "saldo": 0, "aktif": True,
        "dibuat": sekarang(), "headline": headline, "bio": bio,
        "wishlist": [], "keranjang": [],
    }
    return data_pengguna[uid]


def cari_pengguna(username):
    for user in data_pengguna.values():
        if user["username"].lower() == username.lower():
            return user
    return None


def nama_pengguna(uid):
    user = data_pengguna.get(uid)
    if user:
        return user["nama"]
    return "(dihapus)"


def ubah_saldo(user, jumlah, jenis, catatan):
    # semua perubahan saldo lewat sini supaya riwayat transaksi selalu lengkap
    user["saldo"] += jumlah
    tid = id_baru("transaksi")
    data_transaksi[tid] = {"id": tid, "pengguna_id": user["id"], "jenis": jenis,
                           "jumlah": jumlah, "catatan": catatan, "waktu": sekarang()}


def kirim_notifikasi(uid, pesan):
    if uid in data_pengguna:
        nid = id_baru("notifikasi")
        data_notifikasi[nid] = {"id": nid, "pengguna_id": uid, "pesan": pesan,
                                "waktu": sekarang(), "dibaca": False}


def jumlah_belum_dibaca(user):
    total = 0
    for ntf in data_notifikasi.values():
        if ntf["pengguna_id"] == user["id"] and not ntf["dibaca"]:
            total += 1
    return total


# ---------------------------------------------------------------- KURSUS
def buat_bagian(daftar_bagian):
    # daftar_bagian: [(judul bagian, [(judul materi, menit, preview), ...]), ...]
    nomor = 1
    hasil = []
    for judul_bagian, daftar_materi in daftar_bagian:
        materi = []
        for judul_materi, menit, preview in daftar_materi:
            materi.append({"id": f"M{nomor:03d}", "judul": judul_materi, "menit": menit, "preview": preview})
            nomor += 1
        hasil.append({"judul": judul_bagian, "materi": materi})
    return hasil, nomor


def semua_materi(k):
    hasil = []
    for bagian in k["bagian"]:
        for materi in bagian["materi"]:
            hasil.append(materi)
    return hasil


def daftar_id_materi(k):
    hasil = []
    for materi in semua_materi(k):
        hasil.append(materi["id"])
    return hasil


def total_menit(k):
    total = 0
    for materi in semua_materi(k):
        total += materi["menit"]
    return total


def pendaftaran_kursus(kid):
    hasil = []
    for dft in data_pendaftaran.values():
        if dft["kursus_id"] == kid:
            hasil.append(dft)
    return hasil


def jumlah_peserta(kid):
    return len(pendaftaran_kursus(kid))


def statistik_rating(kid):
    nilai = []
    for dft in pendaftaran_kursus(kid):
        if dft.get("rating"):
            nilai.append(dft["rating"])
    sebaran = {}
    for bintang in range(1, 6):
        sebaran[bintang] = nilai.count(bintang)
    if len(nilai) == 0:
        return None, 0, sebaran
    return sum(nilai) / len(nilai), len(nilai), sebaran


def rata_rating(kid):
    return statistik_rating(kid)[0]


def teks_rating(kid):
    rata = rata_rating(kid)
    if rata:
        return f"{rata:.1f}/5"
    return "-"


def lencana(k):
    hasil = []
    rata, jumlah, sebaran = statistik_rating(k["id"])
    if jumlah_peserta(k["id"]) >= MIN_PESERTA_LARIS:
        hasil.append("Terlaris")
    if rata and rata >= 4.5 and jumlah >= MIN_ULASAN_TOP:
        hasil.append("Rating Tinggi")
    if selisih_hari(k["dibuat"]) <= HARI_BARU:
        hasil.append("Baru")
    if k["harga"] == 0:
        hasil.append("Gratis")
    return hasil


def statistik_pengajar(uid):
    jumlah_kursus = 0
    peserta = []
    nilai = []
    for k in data_kursus.values():
        if k["pengajar_id"] == uid and k["status"] == "terbit":
            jumlah_kursus += 1
            for dft in pendaftaran_kursus(k["id"]):
                if dft["pelajar_id"] not in peserta:
                    peserta.append(dft["pelajar_id"])
                if dft.get("rating"):
                    nilai.append(dft["rating"])
    rata = sum(nilai) / len(nilai) if nilai else None
    return jumlah_kursus, len(peserta), rata


def masalah_terbit(k):
    masalah = []
    if len(semua_materi(k)) < MIN_MATERI:
        masalah.append(f"Minimal {MIN_MATERI} materi diperlukan (sekarang {len(semua_materi(k))}).")
    if len(k["tujuan"]) == 0:
        masalah.append("Tambahkan minimal satu tujuan belajar.")
    return masalah


def cari_materi(k, mid):
    for bagian in k["bagian"]:
        for materi in bagian["materi"]:
            if materi["id"] == mid:
                return bagian, materi
    return None, None


def hapus_progres_materi(kid, id_materi_dihapus):
    for dft in pendaftaran_kursus(kid):
        sisa = []
        for mid in dft["selesai"]:
            if mid not in id_materi_dihapus:
                sisa.append(mid)
        dft["selesai"] = sisa


# ---------------------------------------------------------------- PENDAFTARAN, KUPON, PEMBELIAN, REFUND
def cari_pendaftaran(pelajar_id, kursus_id):
    for dft in data_pendaftaran.values():
        if dft["pelajar_id"] == pelajar_id and dft["kursus_id"] == kursus_id:
            return dft
    return None


def hitung_progres(dft):
    k = data_kursus.get(dft["kursus_id"])
    if not k:
        return 0
    ids = daftar_id_materi(k)
    if len(ids) == 0:
        return 0
    selesai = 0
    for mid in dft["selesai"]:
        if mid in ids:
            selesai += 1
    return round(100 * selesai / len(ids))


def cari_kupon(kode):
    for kp in data_kupon.values():
        if kp["kode"] == kode.upper():
            return kp
    return None


def error_kupon(kp, k):
    if not kp or not kp["aktif"]:
        return "Kode kupon tidak valid atau tidak aktif."
    if kp["berlaku_sampai"] < hari_ini():
        return "Kupon ini sudah kedaluwarsa."
    if kp["maks_pakai"] > 0 and kp["terpakai"] >= kp["maks_pakai"]:
        return "Kupon ini sudah mencapai batas pemakaian."
    if kp["kursus_id"] and kp["kursus_id"] != k["id"]:
        return "Kupon ini tidak berlaku untuk kursus ini."
    pemilik = data_pengguna.get(kp["pemilik_id"])
    if pemilik and pemilik["peran"] == "pengajar" and k["pengajar_id"] != pemilik["id"]:
        return "Kupon ini tidak berlaku untuk kursus ini."
    return None


def harga_diskon(k, kp):
    if kp:
        return round(k["harga"] * (100 - kp["persen"]) / 100)
    return k["harga"]


def beli_kursus(pelajar, k, kp=None, bayar=True, paksa=False):
    if not paksa and k["status"] != "terbit":
        return False, "Kursus ini tidak tersedia untuk dibeli."
    if cari_pendaftaran(pelajar["id"], k["id"]):
        return False, "Kamu sudah terdaftar di kursus ini."
    if kp:
        pesan = error_kupon(kp, k)
        if pesan:
            return False, pesan
    harga = harga_diskon(k, kp) if bayar else 0
    if pelajar["saldo"] < harga:
        return False, f"Saldo tidak cukup: harga {rupiah(harga)}, saldo {rupiah(pelajar['saldo'])}. Silakan isi saldo."
    potongan = round(harga * POTONGAN_PLATFORM)
    bagian_pengajar = harga - potongan
    if harga > 0:
        catatan = f"Beli '{k['judul']}'"
        if kp:
            catatan += f" (kupon {kp['kode']})"
        ubah_saldo(pelajar, -harga, "pembelian", catatan)
    pengajar = data_pengguna.get(k["pengajar_id"])
    if pengajar and bagian_pengajar > 0:
        ubah_saldo(pengajar, bagian_pengajar, "penjualan", f"Penjualan '{k['judul']}' ke {pelajar['nama']}")
    did = id_baru("pendaftaran")
    data_pendaftaran[did] = {
        "id": did, "pelajar_id": pelajar["id"], "kursus_id": k["id"],
        "harga_normal": k["harga"], "harga_bayar": harga, "bagian_pengajar": bagian_pengajar,
        "kupon": kp["kode"] if kp else None, "selesai": [], "selesai_pada": None,
        "rating": None, "ulasan": "", "balasan": "", "daftar_pada": sekarang(),
    }
    if kp:
        kp["terpakai"] += 1
    if k["id"] in pelajar["keranjang"]:
        pelajar["keranjang"].remove(k["id"])
    if k["id"] in pelajar["wishlist"]:
        pelajar["wishlist"].remove(k["id"])
    kirim_notifikasi(k["pengajar_id"], f"{pelajar['nama']} mendaftar di '{k['judul']}'.")
    simpan_data()
    return True, f"Berhasil mendaftar di '{k['judul']}' - dibayar {rupiah(harga)}."


def status_refund(dft):
    if dft["harga_bayar"] <= 0:
        return False, "Pendaftaran ini gratis, tidak ada yang bisa direfund."
    if selisih_hari(dft["daftar_pada"]) > HARI_REFUND:
        return False, f"Batas waktu refund {HARI_REFUND} hari sudah lewat."
    if hitung_progres(dft) > MAKS_PROGRES_REFUND:
        return False, f"Lebih dari {MAKS_PROGRES_REFUND}% kursus sudah diselesaikan."
    return True, f"Memenuhi syarat refund penuh ({HARI_REFUND} hari / maks {MAKS_PROGRES_REFUND}% progres)."


def hapus_pendaftaran(dft, refund):
    k = data_kursus.get(dft["kursus_id"])
    pelajar = data_pengguna.get(dft["pelajar_id"])
    if refund and dft["harga_bayar"] > 0:
        judul_kursus = k["judul"] if k else "kursus"
        if pelajar:
            ubah_saldo(pelajar, dft["harga_bayar"], "refund", f"Refund untuk '{judul_kursus}'")
        pengajar = data_pengguna.get(k["pengajar_id"]) if k else None
        if pengajar and dft["bagian_pengajar"] > 0:
            ubah_saldo(pengajar, -dft["bagian_pengajar"], "refund", f"Pembatalan penghasilan '{judul_kursus}'")
    del data_pendaftaran[dft["id"]]


def hapus_kursus(k):
    kid = k["id"]
    for dft in pendaftaran_kursus(kid):
        hapus_pendaftaran(dft, True)
    for tabel in [data_pertanyaan, data_pengumuman, data_kupon]:
        for kunci in list(tabel.keys()):
            if tabel[kunci]["kursus_id"] == kid:
                del tabel[kunci]
    for user in data_pengguna.values():
        if kid in user["keranjang"]:
            user["keranjang"].remove(kid)
        if kid in user["wishlist"]:
            user["wishlist"].remove(kid)
    del data_kursus[kid]


def hapus_pengguna(user):
    uid = user["id"]
    if user["peran"] == "pengajar":
        for k in list(data_kursus.values()):
            if k["pengajar_id"] == uid:
                hapus_kursus(k)
    for dft in list(data_pendaftaran.values()):
        if dft["pelajar_id"] == uid:
            del data_pendaftaran[dft["id"]]
    for tny in list(data_pertanyaan.values()):
        if tny["pelajar_id"] == uid:
            del data_pertanyaan[tny["id"]]
    for ntf in list(data_notifikasi.values()):
        if ntf["pengguna_id"] == uid:
            del data_notifikasi[ntf["id"]]
    for kp in list(data_kupon.values()):
        if kp["pemilik_id"] == uid:
            del data_kupon[kp["id"]]
    del data_pengguna[uid]
    simpan_data()


# ---------------------------------------------------------------- TABEL
def tabel_kursus(daftar, tampil_status=False, tampil_pengajar=False):
    kepala = ["ID", "Judul"]
    lebar = [6, 26]
    if tampil_pengajar:
        kepala.append("Pengajar")
        lebar.append(14)
    kepala += ["Kategori", "Level", "Harga", "Rating", "Peserta", "Label"]
    lebar += [12, 10, 13, 6, 7, 13]
    if tampil_status:
        kepala.append("Status")
        lebar.append(9)

    baris = []
    for k in daftar:
        harga = rupiah(k["harga"]) if k["harga"] > 0 else "Gratis"
        label = lencana(k)
        isi = [k["id"], k["judul"]]
        if tampil_pengajar:
            isi.append(nama_pengguna(k["pengajar_id"]))
        isi += [k["kategori"], k["level"], harga, teks_rating(k["id"]), jumlah_peserta(k["id"]),
                label[0] if label else ""]
        if tampil_status:
            isi.append(k["status"])
        baris.append(isi)
    cetak_tabel(kepala, lebar, baris, "Tidak ada kursus yang cocok.")


def tabel_pendaftaran(daftar, tampil_pelajar=True):
    kepala = ["ID"]
    lebar = [6]
    if tampil_pelajar:
        kepala.append("Pelajar")
        lebar.append(16)
    kepala += ["Kursus", "Dibayar", "Progres", "Rating", "Tanggal daftar"]
    lebar += [26, 13, 7, 6, 16]

    baris = []
    for dft in daftar:
        k = data_kursus.get(dft["kursus_id"])
        judul_kursus = k["judul"] if k else "(dihapus)"
        rating = f"{dft['rating']}/5" if dft.get("rating") else "-"
        isi = [dft["id"]]
        if tampil_pelajar:
            isi.append(nama_pengguna(dft["pelajar_id"]))
        isi += [judul_kursus, rupiah(dft["harga_bayar"]), f"{hitung_progres(dft)}%", rating, dft["daftar_pada"]]
        baris.append(isi)
    cetak_tabel(kepala, lebar, baris, "Tidak ada pendaftaran.")


def tabel_pengguna(daftar):
    baris = []
    for user in daftar:
        baris.append([user["id"], user["username"], user["nama"], user["email"], user["peran"],
                      rupiah(user["saldo"]), "ya" if user["aktif"] else "TIDAK"])
    cetak_tabel(["ID", "Username", "Nama lengkap", "Email", "Peran", "Saldo", "Aktif"],
                [6, 14, 22, 24, 9, 14, 6], baris, "Tidak ada pengguna.")


def tabel_transaksi(daftar, tampil_pengguna=True):
    kepala = ["ID", "Waktu"]
    lebar = [6, 16]
    if tampil_pengguna:
        kepala.append("Pengguna")
        lebar.append(16)
    kepala += ["Jenis", "Jumlah", "Catatan"]
    lebar += [11, 15, 42]

    baris = []
    for tx in daftar:
        isi = [tx["id"], tx["waktu"]]
        if tampil_pengguna:
            isi.append(nama_pengguna(tx["pengguna_id"]))
        isi += [tx["jenis"], rupiah_bertanda(tx["jumlah"]), tx["catatan"]]
        baris.append(isi)
    cetak_tabel(kepala, lebar, baris, "Tidak ada transaksi.")


def tabel_kupon(daftar):
    baris = []
    for kp in daftar:
        batas = kp["maks_pakai"] if kp["maks_pakai"] > 0 else "tak terbatas"
        baris.append([kp["id"], kp["kode"], f"{kp['persen']}%", nama_pengguna(kp["pemilik_id"]),
                      kp["kursus_id"] or "SEMUA", f"{kp['terpakai']}/{batas}", kp["berlaku_sampai"],
                      "ya" if kp["aktif"] else "TIDAK"])
    cetak_tabel(["ID", "Kode", "Diskon", "Pemilik", "Kursus", "Dipakai", "Berlaku s/d", "Aktif"],
                [6, 15, 6, 16, 8, 14, 11, 6], baris, "Tidak ada kupon.")


def tabel_pertanyaan(daftar):
    baris = []
    for tny in daftar:
        k = data_kursus.get(tny["kursus_id"])
        baris.append([tny["id"], k["judul"] if k else "?", nama_pengguna(tny["pelajar_id"]), tny["teks"],
                      "ya" if tny["jawaban"] else "BELUM"])
    cetak_tabel(["ID", "Kursus", "Pelajar", "Pertanyaan", "Dijawab"], [6, 22, 16, 40, 8], baris,
                "Tidak ada pertanyaan.")


# ---------------------------------------------------------------- DETAIL KURSUS
def tampil_kurikulum(k, selesai=None):
    if len(k["bagian"]) == 0:
        print("   (belum ada materi)")
    nomor = 1
    for bagian in k["bagian"]:
        menit = 0
        for materi in bagian["materi"]:
            menit += materi["menit"]
        print(f"   Bagian {nomor}: {bagian['judul']}  ({len(bagian['materi'])} materi, {format_durasi(menit)})")
        for materi in bagian["materi"]:
            tanda = ""
            if selesai is not None:
                tanda = "[x] " if materi["id"] in selesai else "[ ] "
            teks = f"      {tanda}{materi['id']}  {materi['judul']} - {materi['menit']}m"
            if materi["preview"]:
                teks += "   (preview gratis)"
            print(teks)
        nomor += 1


def tampil_ulasan(k, batas=5):
    rata, jumlah, sebaran = statistik_rating(k["id"])
    if jumlah == 0:
        return
    garis_bagian(f"Rating peserta: {rata:.1f}/5 dari {jumlah} ulasan")
    for bintang in range(5, 0, -1):
        persen = round(100 * sebaran[bintang] / jumlah)
        print(f"   {bintang} bintang  {'#' * (persen // 5):<20} {persen:>3}% ({sebaran[bintang]})")
    daftar_ulasan = []
    for dft in pendaftaran_kursus(k["id"]):
        if dft.get("rating"):
            daftar_ulasan.append(dft)
    daftar_ulasan = urutkan_berdasarkan(daftar_ulasan, "daftar_pada", True)
    print()
    for dft in daftar_ulasan[:batas]:
        print(f"   {dft['rating']}/5  {nama_pengguna(dft['pelajar_id'])}: {dft['ulasan'] or '(tanpa komentar)'}")
        if dft.get("balasan"):
            print(f"         Balasan pengajar: {dft['balasan']}")


def tampil_detail_kursus(k, dft=None):
    banner("Detail Kursus")
    label = lencana(k)
    teks_label = f"   <{', '.join(label)}>" if label else ""
    print(f"\n  {k['judul']}  ({k['id']}){teks_label}")
    print("  " + "-" * 70)
    harga = rupiah(k["harga"]) if k["harga"] > 0 else "Gratis"
    print(f"  Kategori  : {k['kategori']}")
    print(f"  Level     : {k['level']}")
    print(f"  Bahasa    : {k['bahasa']}")
    print(f"  Harga     : {harga}")
    print(f"  Durasi    : {len(semua_materi(k))} materi, {format_durasi(total_menit(k))}")
    print(f"  Rating    : {teks_rating(k['id'])}")
    print(f"  Peserta   : {jumlah_peserta(k['id'])}")
    print(f"  Status    : {k['status']}")
    print(f"  Dibuat    : {k['dibuat']}")
    if k["status"] == "ditolak" and k.get("catatan_review"):
        print(f"  Catatan review: {k['catatan_review']}")

    print("\n  Deskripsi:")
    for baris in textwrap.wrap(k["deskripsi"], LEBAR - 8):
        print(f"    {baris}")
    if k["tujuan"]:
        garis_bagian("Yang akan kamu pelajari")
        for item in k["tujuan"]:
            print(f"   + {item}")
    if k["syarat"]:
        garis_bagian("Persyaratan")
        for item in k["syarat"]:
            print(f"   - {item}")

    garis_bagian("Isi kursus")
    tampil_kurikulum(k, dft["selesai"] if dft else None)

    garis_bagian("Pengajar")
    pengajar = data_pengguna.get(k["pengajar_id"])
    teks = f"   {nama_pengguna(k['pengajar_id'])}"
    if pengajar and pengajar["headline"]:
        teks += f" - {pengajar['headline']}"
    print(teks)
    if pengajar and pengajar["bio"]:
        for baris in textwrap.wrap(pengajar["bio"], LEBAR - 10):
            print(f"   {baris}")
    jml_kursus, jml_siswa, rata = statistik_pengajar(k["pengajar_id"])
    rating_pengajar = f"{rata:.1f}/5" if rata else "-"
    print(f"   {jml_kursus} kursus  |  {jml_siswa} siswa  |  rating pengajar {rating_pengajar}")
    tampil_ulasan(k)


def tampil_tanya_jawab(k):
    daftar = []
    for tny in data_pertanyaan.values():
        if tny["kursus_id"] == k["id"]:
            daftar.append(tny)
    daftar = urutkan_berdasarkan(daftar, "dibuat", True)
    garis_bagian(f"Tanya jawab ({len(daftar)})")
    if len(daftar) == 0:
        print("   Belum ada pertanyaan.")
    for tny in daftar:
        print(f"   {tny['id']} {nama_pengguna(tny['pelajar_id'])}: {tny['teks']}")
        if tny["jawaban"]:
            print(f"        -> Pengajar: {tny['jawaban']}")
        else:
            print("        -> (menunggu jawaban)")


def tampil_pengumuman(k):
    daftar = []
    for pgm in data_pengumuman.values():
        if pgm["kursus_id"] == k["id"]:
            daftar.append(pgm)
    daftar = urutkan_berdasarkan(daftar, "dibuat", True)
    garis_bagian(f"Pengumuman ({len(daftar)})")
    if len(daftar) == 0:
        print("   Belum ada pengumuman.")
    for pgm in daftar:
        print(f"   [{pgm['dibuat']}] {pgm['judul']}")
        for baris in textwrap.wrap(pgm["pesan"], LEBAR - 10):
            print(f"      {baris}")


# ---------------------------------------------------------------- KATALOG (cari, filter, urutkan, halaman)
URUTAN = {
    "1": "Terbaru",
    "2": "Judul (A-Z)",
    "3": "Harga: termurah",
    "4": "Harga: termahal",
    "5": "Rating tertinggi",
    "6": "Durasi terpendek",
    "7": "Paling populer",
}


def kursus_terbit():
    hasil = []
    for k in data_kursus.values():
        if k["status"] == "terbit":
            hasil.append(k)
    return hasil


def kursus_kelolaan(user):
    hasil = []
    for k in data_kursus.values():
        if user["peran"] == "admin" or k["pengajar_id"] == user["id"]:
            hasil.append(k)
    return hasil


def kunci_judul(k):
    return k["judul"].lower()


def kunci_nama(u):
    return u["nama"].lower()


def nilai_rating(k):
    return rata_rating(k["id"]) or 0


def nilai_peserta(k):
    return jumlah_peserta(k["id"])


def nilai_durasi(k):
    return total_menit(k)


def cocok_filter(k, saring):
    teks = k["judul"] + " " + k["deskripsi"] + " " + k["kategori"] + " " + nama_pengguna(k["pengajar_id"])
    for item in k["tujuan"]:
        teks += " " + item
    for materi in semua_materi(k):
        teks += " " + materi["judul"]
    if saring["kata"] and saring["kata"].lower() not in teks.lower():
        return False
    if saring["kategori"] and k["kategori"] != saring["kategori"]:
        return False
    if saring["level"] and k["level"] != saring["level"]:
        return False
    if saring["bahasa"] and k["bahasa"] != saring["bahasa"]:
        return False
    if saring["harga_min"] is not None and k["harga"] < saring["harga_min"]:
        return False
    if saring["harga_maks"] is not None and k["harga"] > saring["harga_maks"]:
        return False
    if saring["rating"] and nilai_rating(k) < saring["rating"]:
        return False
    if saring["gratis"] and k["harga"] != 0:
        return False
    return True


def urutkan_kursus(daftar, kode):
    if kode == "1":
        return urutkan_berdasarkan(daftar, "dibuat", True)
    if kode == "2":
        return sorted(daftar, key=kunci_judul)
    if kode == "3":
        return urutkan_berdasarkan(daftar, "harga")
    if kode == "4":
        return urutkan_berdasarkan(daftar, "harga", True)
    if kode == "5":
        return sorted(daftar, key=nilai_rating, reverse=True)
    if kode == "6":
        return sorted(daftar, key=nilai_durasi)
    return sorted(daftar, key=nilai_peserta, reverse=True)


def reset_filter():
    return {"kata": "", "kategori": "", "level": "", "bahasa": "", "harga_min": None,
            "harga_maks": None, "rating": None, "gratis": False, "urut": "1", "halaman": 0}


def katalog(judul_halaman, mode, user=None):
    # mode: "tamu" (belum login), "pelajar" (bisa beli), "kelola" (pengajar/admin)
    saring = reset_filter()
    tampil_status = (mode == "kelola")
    tampil_pengajar = (mode != "kelola") or (user["peran"] == "admin")

    while True:
        semua = kursus_kelolaan(user) if mode == "kelola" else kursus_terbit()
        hasil = []
        for k in semua:
            if cocok_filter(k, saring):
                hasil.append(k)
        hasil = urutkan_kursus(hasil, saring["urut"])
        jumlah_hal = max(1, (len(hasil) + PER_HALAMAN - 1) // PER_HALAMAN)
        if saring["halaman"] > jumlah_hal - 1:
            saring["halaman"] = jumlah_hal - 1
        awal = saring["halaman"] * PER_HALAMAN
        tampil = hasil[awal:awal + PER_HALAMAN]

        filter_aktif = []
        if saring["kata"]:
            filter_aktif.append(f"cari='{saring['kata']}'")
        if saring["kategori"]:
            filter_aktif.append(f"kategori={saring['kategori']}")
        if saring["level"]:
            filter_aktif.append(f"level={saring['level']}")
        if saring["bahasa"]:
            filter_aktif.append(f"bahasa={saring['bahasa']}")
        if saring["harga_min"] is not None:
            filter_aktif.append(f"harga>={rupiah(saring['harga_min'])}")
        if saring["harga_maks"] is not None:
            filter_aktif.append(f"harga<={rupiah(saring['harga_maks'])}")
        if saring["rating"]:
            filter_aktif.append(f"rating>={saring['rating']}")
        if saring["gratis"]:
            filter_aktif.append("hanya gratis")

        banner(judul_halaman)
        teks_filter = ", ".join(filter_aktif) if filter_aktif else "tidak ada"
        print(f"  Filter: {teks_filter}   |   Urutan: {URUTAN[saring['urut']]}")
        tabel_kursus(tampil, tampil_status, tampil_pengajar)
        print(f"  Halaman {saring['halaman'] + 1}/{jumlah_hal}  -  {len(hasil)} kursus ditemukan")

        pilihan = menu([("1", "Buka kursus"), ("2", "Cari kata kunci"), ("3", "Filter: kategori"),
                        ("4", "Filter: level"), ("5", "Filter: rentang harga"), ("6", "Filter: rating minimum"),
                        ("7", "Filter: bahasa"), ("8", "Ganti: hanya kursus gratis"), ("9", "Urutkan"),
                        ("r", "Reset filter"), ("n", "Halaman berikutnya"), ("p", "Halaman sebelumnya"),
                        ("0", "Kembali")])
        if pilihan == "0":
            return
        elif pilihan == "1":
            kid = minta_teks("ID kursus (contoh KRS001), kosongkan untuk batal", wajib=False).upper()
            if kid == "":
                continue
            ditemukan = None
            for k in semua:
                if k["id"] == kid:
                    ditemukan = k
            if ditemukan is None:
                peringatan("Kursus tidak ada di daftar ini.")
                tunggu()
            elif mode == "pelajar":
                aksi_kursus(user, ditemukan)
            elif mode == "tamu":
                tampil_detail_kursus(ditemukan)
                print()
                info("Login sebagai Pelajar untuk membeli kursus ini.")
                tunggu()
            else:
                tampil_detail_kursus(ditemukan)
                tunggu()
        elif pilihan == "2":
            saring["kata"] = minta_teks("Kata kunci (kosongkan untuk hapus)", wajib=False)
            saring["halaman"] = 0
        elif pilihan == "3":
            saring["kategori"] = pilih("Kategori (kosong = semua)", KATEGORI, boleh_kosong=True)
            saring["halaman"] = 0
        elif pilihan == "4":
            saring["level"] = pilih("Level (kosong = semua)", LEVEL, boleh_kosong=True)
            saring["halaman"] = 0
        elif pilihan == "5":
            saring["harga_min"] = minta_angka("Harga minimum (kosong = tanpa batas)", 0, wajib=False)
            saring["harga_maks"] = minta_angka("Harga maksimum (kosong = tanpa batas)", 0, wajib=False)
            saring["halaman"] = 0
        elif pilihan == "6":
            saring["rating"] = minta_angka("Rating rata-rata minimum 1-5 (kosong = tanpa batas)", 1, 5, wajib=False)
            saring["halaman"] = 0
        elif pilihan == "7":
            saring["bahasa"] = pilih("Bahasa (kosong = semua)", BAHASA, boleh_kosong=True)
            saring["halaman"] = 0
        elif pilihan == "8":
            saring["gratis"] = not saring["gratis"]
            saring["halaman"] = 0
        elif pilihan == "9":
            print()
            for kode, nama in URUTAN.items():
                print(f"   {kode}. {nama}")
            while True:
                kode = minta_teks("Urutkan berdasarkan", saring["urut"])
                if kode in URUTAN:
                    saring["urut"] = kode
                    break
                peringatan("Pilih angka 1-7.")
        elif pilihan == "r":
            saring = reset_filter()
        elif pilihan == "n":
            saring["halaman"] = min(saring["halaman"] + 1, jumlah_hal - 1)
        elif pilihan == "p":
            saring["halaman"] = max(saring["halaman"] - 1, 0)


# ---------------------------------------------------------------- AKUN & PROFIL
def daftar_akun_baru(peran):
    while True:
        username = minta_teks("Username")
        if not username_valid(username):
            peringatan("Username: 4-20 karakter, hanya huruf, angka, dan garis bawah.")
        elif cari_pengguna(username):
            peringatan("Username sudah dipakai.")
        else:
            break
    nama = minta_teks_min("Nama lengkap", 3)
    while True:
        email = minta_teks("Email")
        if email_valid(email):
            break
        peringatan("Format email tidak valid.")
    while True:
        password = minta_password("Password (min 6 karakter)")
        if len(password) < 6:
            peringatan("Password minimal 6 karakter.")
        elif password != minta_password("Ulangi password"):
            peringatan("Password tidak sama.")
        else:
            break
    user = buat_pengguna(username, password, nama, email, peran)
    simpan_data()
    return user


def registrasi():
    banner("Daftar Akun")
    print("\n  Daftar sebagai:")
    peran = pilih("Peran", ["Pelajar", "Pengajar"]).lower()
    print()
    user = daftar_akun_baru(peran)
    sukses(f"Akun berhasil dibuat! Sekarang kamu bisa login sebagai '{user['username']}' ({peran}).")
    tunggu()


def login():
    banner("Login")
    print()
    for percobaan in range(3):
        username = minta_teks("Username")
        password = minta_password("Password")
        user = cari_pengguna(username)
        if user and password == user.get("password"):
            if not user["aktif"]:
                peringatan("Akun ini dinonaktifkan. Hubungi admin.")
                tunggu()
                return None
            return user
        peringatan(f"Username atau password salah. Sisa percobaan: {2 - percobaan}")
    tunggu()
    return None


def menu_profil(user):
    while True:
        banner("Profil Saya")
        print()
        print(f"  ID pengguna  : {user['id']}")
        print(f"  Username     : {user['username']}")
        print(f"  Nama lengkap : {user['nama']}")
        print(f"  Email        : {user['email']}")
        print(f"  Peran        : {user['peran'].title()}")
        print(f"  Bergabung    : {user['dibuat']}")
        if user["peran"] == "pengajar":
            print(f"  Headline     : {user['headline'] or '-'}")
            print(f"  Bio          : {user['bio'] or '-'}")
        print(f"  Saldo        : {rupiah(user['saldo'])}")
        pilihan = menu([("1", "Ubah profil"), ("2", "Ganti password"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            user["nama"] = minta_teks("Nama lengkap", user["nama"])
            while True:
                email = minta_teks("Email", user["email"])
                if email_valid(email):
                    user["email"] = email
                    break
                peringatan("Format email tidak valid.")
            if user["peran"] == "pengajar":
                user["headline"] = minta_teks("Headline (contoh: Data Engineer Senior)", user["headline"], wajib=False)
                user["bio"] = minta_teks("Bio singkat", user["bio"], wajib=False)
            simpan_data()
            sukses("Profil diperbarui.")
        else:
            if minta_password("Password lama") != user.get("password"):
                peringatan("Password lama salah.")
            else:
                baru = minta_password("Password baru (min 6 karakter)")
                if len(baru) < 6:
                    peringatan("Password terlalu pendek.")
                elif baru != minta_password("Ulangi password baru"):
                    peringatan("Password tidak sama.")
                else:
                    user["password"] = baru
                    simpan_data()
                    sukses("Password berhasil diganti.")
        tunggu()


def menu_notifikasi(user):
    banner("Notifikasi")
    daftar = []
    for ntf in data_notifikasi.values():
        if ntf["pengguna_id"] == user["id"]:
            daftar.append(ntf)
    daftar = urutkan_berdasarkan(daftar, "waktu", True)
    tampil = daftar[:20]
    baris = []
    for ntf in tampil:
        baris.append([ntf["id"], ntf["waktu"], "BARU" if not ntf["dibaca"] else "", ntf["pesan"]])
    cetak_tabel(["ID", "Waktu", "", "Pesan"], [6, 16, 4, 78], baris, "Belum ada notifikasi.")
    if len(daftar) > len(tampil):
        info(f"{len(daftar) - len(tampil)} notifikasi lama belum ditampilkan.")
    for ntf in tampil:
        ntf["dibaca"] = True
    simpan_data()
    if tampil and konfirmasi("Hapus notifikasi yang ditampilkan?"):
        for ntf in tampil:
            del data_notifikasi[ntf["id"]]
        simpan_data()
        sukses("Notifikasi dihapus.")
    tunggu()


# ---------------------------------------------------------------- KUPON (pengajar: milik sendiri, admin: semua)
def kupon_milik(user):
    hasil = []
    for kp in data_kupon.values():
        if user["peran"] == "admin" or kp["pemilik_id"] == user["id"]:
            hasil.append(kp)
    return urutkan_berdasarkan(hasil, "id")


def pilih_kupon(user):
    banner("Pilih Kupon")
    daftar = kupon_milik(user)
    tabel_kupon(daftar)
    kid = minta_teks("ID kupon (kosongkan untuk batal)", wajib=False).upper()
    if kid == "":
        return None
    for kp in daftar:
        if kp["id"] == kid:
            return kp
    peringatan("Kupon tidak ditemukan.")
    return None


def buat_kupon_baru(user):
    while True:
        kode = minta_teks("Kode kupon (4-15 huruf/angka)").upper()
        if not kode_kupon_valid(kode):
            peringatan("Gunakan 4-15 huruf/angka saja.")
        elif cari_kupon(kode):
            peringatan("Kode sudah ada.")
        else:
            break
    persen = minta_angka("Persen diskon (1-100, 100 = gratis)", 1, 100)

    pilihan_kursus = kursus_kelolaan(user)
    kursus_id = None
    if len(pilihan_kursus) > 0 and konfirmasi("Batasi kupon untuk satu kursus saja?"):
        tabel_kursus(pilihan_kursus, tampil_status=True)
        while kursus_id is None:
            isi = minta_teks("ID kursus").upper()
            for k in pilihan_kursus:
                if k["id"] == isi:
                    kursus_id = isi
            if kursus_id is None:
                peringatan("Bukan salah satu kursus di daftar.")

    maks_pakai = minta_angka("Maksimal pemakaian (0 = tak terbatas)", 0, default=0)
    hari = minta_angka("Berlaku berapa hari?", 1, 365, default=30)
    kpid = id_baru("kupon")
    data_kupon[kpid] = {"id": kpid, "kode": kode, "persen": persen, "pemilik_id": user["id"],
                        "kursus_id": kursus_id, "maks_pakai": maks_pakai, "terpakai": 0,
                        "berlaku_sampai": tanggal_nanti(hari), "aktif": True}
    simpan_data()
    sukses(f"Kupon {kode} dibuat (diskon {persen}%).")


def menu_kupon(user):
    while True:
        banner("Kelola Kupon")
        tabel_kupon(kupon_milik(user))
        pilihan = menu([("1", "Buat kupon"), ("2", "Ubah kupon"), ("3", "Aktifkan / nonaktifkan"),
                        ("4", "Hapus kupon"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            buat_kupon_baru(user)
        else:
            kp = pilih_kupon(user)
            if kp:
                if pilihan == "2":
                    kp["persen"] = minta_angka("Persen diskon", 1, 100, default=kp["persen"])
                    kp["maks_pakai"] = minta_angka("Maksimal pemakaian (0 = tak terbatas)", 0, default=kp["maks_pakai"])
                    while True:
                        tanggal = minta_teks("Tanggal berakhir (TTTT-BB-HH)", kp["berlaku_sampai"])
                        if tanggal_valid(tanggal):
                            kp["berlaku_sampai"] = tanggal
                            break
                        peringatan("Gunakan format TTTT-BB-HH, contoh 2026-12-31.")
                    sukses("Kupon diperbarui.")
                elif pilihan == "3":
                    kp["aktif"] = not kp["aktif"]
                    status = "aktif" if kp["aktif"] else "nonaktif"
                    sukses(f"{kp['kode']} sekarang {status}.")
                elif pilihan == "4":
                    if konfirmasi(f"Hapus kupon {kp['kode']}?"):
                        del data_kupon[kp["id"]]
                        sukses("Kupon dihapus.")
                simpan_data()
        tunggu()


# ---------------------------------------------------------------- FITUR PELAJAR
def pendaftaran_pelajar(user):
    hasil = []
    for dft in data_pendaftaran.values():
        if dft["pelajar_id"] == user["id"]:
            hasil.append(dft)
    return urutkan_berdasarkan(hasil, "daftar_pada", True)


def tanya_kupon():
    kode = minta_teks("Kode kupon (kosongkan jika tidak ada)", wajib=False)
    if kode == "":
        return None
    kp = cari_kupon(kode)
    if not kp:
        peringatan("Kupon tidak ditemukan - lanjut tanpa kupon.")
    return kp


def checkout(user, daftar_kursus):
    kp = tanya_kupon()
    total = 0
    rencana = []
    print()
    for k in daftar_kursus:
        pakai = kp
        if kp:
            pesan = error_kupon(kp, k)
            if pesan:
                info(f"{k['id']}: {pesan}")
                pakai = None
        harga = harga_diskon(k, pakai)
        total += harga
        rencana.append([k, pakai, harga])
        teks = f"   {k['id']}  {k['judul']:<32} {rupiah(k['harga']):>14}"
        if pakai:
            teks += f" -> {rupiah(harga)} (diskon {pakai['persen']}%)"
        print(teks)
    print(f"\n  Total: {rupiah(total)}   |   Saldo dompet: {rupiah(user['saldo'])}")
    if user["saldo"] < total:
        peringatan("Saldo tidak cukup. Isi saldo dompet dulu.")
        return
    if not konfirmasi("Konfirmasi pembelian?"):
        return
    for item in rencana:
        berhasil, pesan = beli_kursus(user, item[0], item[1])
        if berhasil:
            sukses(pesan)
        else:
            peringatan(pesan)


def ajukan_pertanyaan(user, k):
    qid = id_baru("pertanyaan")
    data_pertanyaan[qid] = {"id": qid, "kursus_id": k["id"], "pelajar_id": user["id"],
                            "teks": minta_teks("Pertanyaanmu"), "jawaban": "", "dijawab_oleh": None,
                            "dibuat": sekarang(), "dijawab_pada": None}
    kirim_notifikasi(k["pengajar_id"], f"Pertanyaan baru di '{k['judul']}' dari {user['nama']}.")
    simpan_data()
    sukses("Pertanyaan terkirim.")


def aksi_kursus(user, k):
    while True:
        dft = cari_pendaftaran(user["id"], k["id"])
        tampil_detail_kursus(k, dft)
        pilihan_menu = []
        if dft:
            pilihan_menu.append(("1", "Masuk ke ruang belajar"))
        else:
            pilihan_menu.append(("1", "Beli sekarang"))
            pilihan_menu.append(("2", "Tambah ke keranjang" if k["id"] not in user["keranjang"] else "Hapus dari keranjang"))
            pilihan_menu.append(("3", "Tambah ke wishlist" if k["id"] not in user["wishlist"] else "Hapus dari wishlist"))
        pilihan_menu += [("4", "Lihat tanya jawab"), ("5", "Lihat pengumuman"), ("0", "Kembali")]
        pilihan = menu(pilihan_menu)

        if pilihan == "0":
            return
        elif pilihan == "1" and dft:
            ruang_belajar(user, dft)
        elif pilihan == "1":
            if k["status"] != "terbit":
                peringatan("Kursus ini tidak tersedia untuk dibeli.")
            else:
                checkout(user, [k])
            tunggu()
        elif pilihan in ("2", "3") and not dft:
            nama_daftar = "keranjang" if pilihan == "2" else "wishlist"
            if k["id"] in user[nama_daftar]:
                user[nama_daftar].remove(k["id"])
                info(f"Dihapus dari {nama_daftar}.")
            else:
                user[nama_daftar].append(k["id"])
                sukses(f"Ditambahkan ke {nama_daftar}.")
            simpan_data()
            tunggu()
        elif pilihan == "4":
            tampil_tanya_jawab(k)
            if dft and konfirmasi("Ajukan pertanyaan baru?"):
                ajukan_pertanyaan(user, k)
            tunggu()
        elif pilihan == "5":
            tampil_pengumuman(k)
            tunggu()


def menu_keranjang(user):
    while True:
        # buang kursus yang sudah tidak tersedia atau sudah dibeli
        bersih = []
        for kid in user["keranjang"]:
            k = data_kursus.get(kid)
            if k and k["status"] == "terbit" and not cari_pendaftaran(user["id"], kid):
                bersih.append(kid)
        user["keranjang"] = bersih
        isi = []
        total = 0
        for kid in bersih:
            isi.append(data_kursus[kid])
            total += data_kursus[kid]["harga"]

        banner("Keranjang Belanja", f"{len(isi)} kursus")
        tabel_kursus(isi)
        print(f"  Total: {rupiah(total)}   |   Saldo dompet: {rupiah(user['saldo'])}")
        pilihan = menu([("1", "Checkout (kupon opsional)"), ("2", "Hapus satu item"),
                        ("3", "Kosongkan keranjang"), ("0", "Kembali")])
        if pilihan == "0":
            simpan_data()
            return
        if len(isi) == 0:
            peringatan("Keranjang masih kosong.")
        elif pilihan == "1":
            checkout(user, isi)
        elif pilihan == "2":
            kid = minta_teks("ID kursus yang dihapus", wajib=False).upper()
            if kid in user["keranjang"]:
                user["keranjang"].remove(kid)
                sukses("Dihapus.")
            elif kid != "":
                peringatan("Kursus itu tidak ada di keranjang.")
        elif pilihan == "3":
            if konfirmasi("Kosongkan seluruh keranjang?"):
                user["keranjang"] = []
        simpan_data()
        tunggu()


def menu_wishlist(user):
    while True:
        bersih = []
        for kid in user["wishlist"]:
            if kid in data_kursus:
                bersih.append(kid)
        user["wishlist"] = bersih
        isi = []
        for kid in bersih:
            isi.append(data_kursus[kid])

        banner("Wishlist Saya", f"{len(isi)} kursus")
        tabel_kursus(isi)
        pilihan = menu([("1", "Pindahkan kursus ke keranjang"), ("2", "Hapus kursus"), ("0", "Kembali")])
        if pilihan == "0":
            simpan_data()
            return
        kid = minta_teks("ID kursus", wajib=False).upper()
        if kid in user["wishlist"]:
            user["wishlist"].remove(kid)
            if pilihan == "1":
                if kid not in user["keranjang"]:
                    user["keranjang"].append(kid)
                sukses("Dipindahkan ke keranjang.")
            else:
                sukses("Dihapus dari wishlist.")
        elif kid != "":
            peringatan("Kursus itu tidak ada di wishlist.")
        simpan_data()
        tunggu()


def kursus_rekomendasi(user, batas=5):
    dimiliki = []
    for dft in data_pendaftaran.values():
        if dft["pelajar_id"] == user["id"]:
            dimiliki.append(dft["kursus_id"])
    minat = []
    for kid in dimiliki + user["wishlist"]:
        k = data_kursus.get(kid)
        if k and k["kategori"] not in minat:
            minat.append(k["kategori"])

    nilai_dan_id = []
    for k in kursus_terbit():
        if k["id"] not in dimiliki:
            sama_minat = 1 if k["kategori"] in minat else 0
            nilai_dan_id.append(((sama_minat, nilai_rating(k), nilai_peserta(k)), k["id"]))
    nilai_dan_id.sort(reverse=True)

    hasil = []
    for nilai, kid in nilai_dan_id[:batas]:
        hasil.append(data_kursus[kid])
    return hasil, minat


def buat_sertifikat(dft):
    k = data_kursus[dft["kursus_id"]]
    user = data_pengguna.get(dft["pelajar_id"])
    kode = "CERT-" + dft["id"] + "-" + dft["daftar_pada"][:10].replace("-", "")
    nama = user["nama"].upper() if user else "(DIHAPUS)"
    baris = ["=" * 70, "SERTIFIKAT PENYELESAIAN".center(70), "=" * 70, "",
             "Dengan ini menyatakan bahwa".center(70), nama.center(70), "",
             "telah berhasil menyelesaikan kursus online".center(70), f"'{k['judul']}'".center(70), "",
             f"Pengajar    : {nama_pengguna(k['pengajar_id'])}",
             f"Durasi      : {len(semua_materi(k))} materi, {format_durasi(total_menit(k))}",
             f"Selesai     : {dft['selesai_pada'] or sekarang()}",
             f"Sertifikat  : {kode}", "", "=" * 70]
    teks = "\n".join(baris)
    os.makedirs(FOLDER_SERTIFIKAT, exist_ok=True)
    path = os.path.join(FOLDER_SERTIFIKAT, kode + ".txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(teks)
    return teks, path


def tandai_materi(user, k, dft):
    mid = minta_teks("ID materi (contoh M001), kosongkan untuk batal", wajib=False).upper()
    if mid == "":
        return
    if mid not in daftar_id_materi(k):
        peringatan("Materi tidak ditemukan.")
        return
    if mid in dft["selesai"]:
        dft["selesai"].remove(mid)
        info(f"{mid} ditandai belum selesai.")
    else:
        dft["selesai"].append(mid)
        sukses(f"{mid} selesai.")
    progres = hitung_progres(dft)
    if progres == 100 and not dft["selesai_pada"]:
        dft["selesai_pada"] = sekarang()
        kirim_notifikasi(user["id"], f"Selamat! Kamu menyelesaikan '{k['judul']}'. Sertifikatmu sudah siap.")
        sukses("Kursus selesai! Sertifikat sudah tersedia (menu 5).")
    elif progres < 100:
        dft["selesai_pada"] = None
    simpan_data()


def beri_ulasan(user, k, dft):
    dft["rating"] = minta_angka("Rating (1-5)", 1, 5, default=dft.get("rating"))
    dft["ulasan"] = minta_teks("Ulasan tertulis (opsional)", dft.get("ulasan"), wajib=False)
    kirim_notifikasi(k["pengajar_id"], f"{user['nama']} memberi rating {dft['rating']}/5 untuk '{k['judul']}'.")
    simpan_data()
    sukses("Terima kasih atas masukanmu!")


def batalkan_kursus(user, k, dft):
    bisa, alasan = status_refund(dft)
    info(alasan)
    if bisa:
        pertanyaan = f"Keluar dari '{k['judul']}' dan refund {rupiah(dft['harga_bayar'])}?"
    else:
        pertanyaan = f"Keluar dari '{k['judul']}' TANPA refund?"
    if konfirmasi(pertanyaan):
        harga = dft["harga_bayar"]
        hapus_pendaftaran(dft, bisa)
        simpan_data()
        if bisa:
            sukses(f"Kursus dibatalkan - {rupiah(harga)} dikembalikan.")
        else:
            sukses("Kursus dibatalkan.")
        return True
    return False


def ruang_belajar(user, dft):
    while True:
        k = data_kursus.get(dft["kursus_id"])
        if not k:
            peringatan("Kursus ini sudah tidak ada.")
            tunggu()
            return
        progres = hitung_progres(dft)
        banner("Ruang Belajar", k["judul"])
        print(f"\n  Pengajar: {nama_pengguna(k['pengajar_id'])}   |   Progres: {bar_progres(progres)}")
        tampil_kurikulum(k, dft["selesai"])
        pilihan = menu([("1", "Tandai materi selesai / belum"), ("2", "Pengumuman"), ("3", "Tanya jawab"),
                        ("4", "Beri rating & ulasan"), ("5", "Ambil sertifikat"),
                        ("6", "Keluar dari kursus / minta refund"), ("0", "Kembali")])
        if pilihan == "0":
            return
        elif pilihan == "1":
            tandai_materi(user, k, dft)
        elif pilihan == "2":
            tampil_pengumuman(k)
        elif pilihan == "3":
            tampil_tanya_jawab(k)
            if konfirmasi("Ajukan pertanyaan baru?"):
                ajukan_pertanyaan(user, k)
        elif pilihan == "4":
            beri_ulasan(user, k, dft)
        elif pilihan == "5":
            if progres < 100:
                peringatan(f"Selesaikan semua materi dulu (progres {progres}%).")
            else:
                teks, path = buat_sertifikat(dft)
                print("\n" + teks)
                sukses(f"Sertifikat disimpan di {path}")
        elif pilihan == "6":
            if batalkan_kursus(user, k, dft):
                tunggu()
                return
        if pilihan != "1":
            tunggu()


def menu_belajarku(user):
    while True:
        banner("Belajarku")
        milik = pendaftaran_pelajar(user)
        tabel_pendaftaran(milik, tampil_pelajar=False)
        selesai = 0
        menit = 0
        pengeluaran = 0
        for dft in milik:
            if hitung_progres(dft) == 100:
                selesai += 1
            if dft["kursus_id"] in data_kursus:
                menit += total_menit(data_kursus[dft["kursus_id"]])
            pengeluaran += dft["harga_bayar"]
        print(f"  Kursus: {len(milik)}   |   Selesai: {selesai}   |   Total materi: {format_durasi(menit)}"
              f"   |   Total pengeluaran: {rupiah(pengeluaran)}")
        if len(milik) == 0:
            tunggu()
            return
        did = minta_teks("ID pendaftaran yang dibuka (kosongkan untuk kembali)", wajib=False).upper()
        if did == "":
            return
        ditemukan = None
        for dft in milik:
            if dft["id"] == did:
                ditemukan = dft
        if ditemukan:
            ruang_belajar(user, ditemukan)
        else:
            peringatan("Pendaftaran tidak ditemukan.")
            tunggu()


def transaksi_milik(user):
    hasil = []
    for tx in data_transaksi.values():
        if tx["pengguna_id"] == user["id"]:
            hasil.append(tx)
    return urutkan_berdasarkan(hasil, "id", True)


def menu_dompet(user):
    while True:
        banner("Dompet & Riwayat Pembelian", f"Saldo: {rupiah(user['saldo'])}")
        milik = transaksi_milik(user)
        tabel_transaksi(milik[:15], tampil_pengguna=False)
        pilihan = menu([("1", "Isi saldo"), ("2", "Filter riwayat berdasarkan jenis"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            jumlah = minta_angka("Jumlah (Rp 10.000 - Rp 50.000.000)", 10000, 50000000)
            ubah_saldo(user, jumlah, "topup", "Isi saldo dompet")
            simpan_data()
            sukses(f"Isi saldo berhasil. Saldo baru: {rupiah(user['saldo'])}")
        else:
            jenis = pilih("Jenis", JENIS_TRANSAKSI)
            terfilter = []
            for tx in milik:
                if tx["jenis"] == jenis:
                    terfilter.append(tx)
            tabel_transaksi(terfilter, tampil_pengguna=False)
        tunggu()


def menu_pelajar(user):
    while True:
        banner("Dashboard Pelajar",
               f"Halo, {user['nama']}  |  Saldo: {rupiah(user['saldo'])}  |  Keranjang: {len(user['keranjang'])}"
               f"  |  Wishlist: {len(user['wishlist'])}  |  Belum dibaca: {jumlah_belum_dibaca(user)}")
        pilihan = menu([("1", "Jelajahi kursus"), ("2", "Belajarku"), ("3", "Keranjang & checkout"),
                        ("4", "Wishlist"), ("5", "Rekomendasi untukmu"), ("6", "Dompet & riwayat pembelian"),
                        ("7", "Notifikasi"), ("8", "Profil saya"), ("0", "Logout")])
        if pilihan == "0":
            return
        elif pilihan == "1":
            katalog("Jelajahi Kursus", "pelajar", user)
        elif pilihan == "2":
            menu_belajarku(user)
        elif pilihan == "3":
            menu_keranjang(user)
        elif pilihan == "4":
            menu_wishlist(user)
        elif pilihan == "5":
            banner("Rekomendasi Untukmu")
            hasil, minat = kursus_rekomendasi(user)
            info("Berdasarkan: " + (", ".join(minat) if minat else "kursus yang sedang populer"))
            tabel_kursus(hasil, tampil_pengajar=True)
            kid = minta_teks("Buka ID kursus (kosongkan untuk kembali)", wajib=False).upper()
            if kid in data_kursus and data_kursus[kid]["status"] == "terbit":
                aksi_kursus(user, data_kursus[kid])
        elif pilihan == "6":
            menu_dompet(user)
        elif pilihan == "7":
            menu_notifikasi(user)
        elif pilihan == "8":
            menu_profil(user)


# ---------------------------------------------------------------- KELOLA KURSUS (pengajar: milik sendiri, admin: semua)
def pilih_kursus_kelolaan(user, label="ID kursus", hanya_status=None):
    daftar = []
    for k in kursus_kelolaan(user):
        if hanya_status is None or k["status"] in hanya_status:
            daftar.append(k)
    banner("Pilih Kursus")
    tabel_kursus(urutkan_berdasarkan(daftar, "id"), tampil_status=True, tampil_pengajar=(user["peran"] == "admin"))
    if len(daftar) == 0:
        return None
    kid = minta_teks(f"{label} (kosongkan untuk batal)", wajib=False).upper()
    if kid == "":
        return None
    for k in daftar:
        if k["id"] == kid:
            return k
    peringatan("Kursus tidak ada di daftar ini.")
    return None


def form_kursus(pengajar_id, lama=None):
    d = lama or {}
    banner("Ubah Kursus" if lama else "Tambah Kursus Baru")
    print()
    hasil = {}
    hasil["judul"] = minta_teks_min("Judul", 3, d.get("judul", ""))
    hasil["kategori"] = pilih("Kategori", KATEGORI, d.get("kategori", ""))
    hasil["level"] = pilih("Level", LEVEL, d.get("level", ""))
    hasil["bahasa"] = pilih("Bahasa", BAHASA, d.get("bahasa", ""))
    hasil["harga"] = minta_angka("Harga dalam Rupiah (0 = gratis)", 0, 100000000, default=d.get("harga"))
    hasil["deskripsi"] = minta_teks_min("Deskripsi", 10, d.get("deskripsi", ""))
    hasil["tujuan"] = minta_daftar("tujuan belajar ('Yang akan kamu pelajari')", d.get("tujuan"))
    hasil["syarat"] = minta_daftar("persyaratan", d.get("syarat"))
    hasil["pengajar_id"] = pengajar_id
    return hasil


def menu_kurikulum(k):
    while True:
        banner("Penyusun Kurikulum", k["judul"])
        print()
        tampil_kurikulum(k)
        print(f"\n  Total: {len(semua_materi(k))} materi, {format_durasi(total_menit(k))}")
        pilihan = menu([("1", "Tambah bagian"), ("2", "Ganti nama bagian"), ("3", "Hapus bagian"),
                        ("4", "Tambah materi"), ("5", "Ubah materi"), ("6", "Hapus materi"), ("0", "Kembali")])
        if pilihan == "0":
            return
        daftar_bagian = k["bagian"]
        if pilihan == "1":
            daftar_bagian.append({"judul": minta_teks("Judul bagian"), "materi": []})
            sukses("Bagian ditambahkan.")
        elif pilihan in ("2", "3", "4") and len(daftar_bagian) == 0:
            peringatan("Tambahkan bagian terlebih dahulu.")
        elif pilihan in ("2", "3", "4"):
            nomor = minta_angka("Nomor bagian", 1, len(daftar_bagian))
            bagian = daftar_bagian[nomor - 1]
            if pilihan == "2":
                bagian["judul"] = minta_teks("Judul baru", bagian["judul"])
                sukses("Nama bagian diganti.")
            elif pilihan == "3":
                if konfirmasi(f"Hapus bagian '{bagian['judul']}' beserta {len(bagian['materi'])} materinya?"):
                    id_dihapus = []
                    for materi in bagian["materi"]:
                        id_dihapus.append(materi["id"])
                    hapus_progres_materi(k["id"], id_dihapus)
                    daftar_bagian.remove(bagian)
                    sukses("Bagian dihapus.")
            else:
                mid = f"M{k['materi_berikutnya']:03d}"
                k["materi_berikutnya"] += 1
                bagian["materi"].append({"id": mid, "judul": minta_teks("Judul materi"),
                                         "menit": minta_angka("Durasi dalam menit", 1, 600),
                                         "preview": konfirmasi("Jadikan preview gratis?")})
                sukses(f"Materi {mid} ditambahkan.")
        elif pilihan in ("5", "6"):
            bagian, materi = cari_materi(k, minta_teks("ID materi (contoh M001)").upper())
            if not materi:
                peringatan("Materi tidak ditemukan.")
            elif pilihan == "5":
                materi["judul"] = minta_teks("Judul", materi["judul"])
                materi["menit"] = minta_angka("Durasi dalam menit", 1, 600, default=materi["menit"])
                materi["preview"] = konfirmasi("Jadikan preview gratis?")
                sukses("Materi diperbarui.")
            elif konfirmasi(f"Hapus materi '{materi['judul']}'?"):
                bagian["materi"].remove(materi)
                hapus_progres_materi(k["id"], [materi["id"]])
                sukses("Materi dihapus.")
        simpan_data()
        tunggu()


def ubah_status(user, k):
    admin = (user["peran"] == "admin")
    alur = {"draf": ["menunggu"], "ditolak": ["menunggu"], "menunggu": ["draf"],
            "terbit": ["arsip"], "arsip": ["terbit"]}
    if admin:
        opsi = []
        for s in STATUS_KURSUS:
            if s != k["status"]:
                opsi.append(s)
    else:
        opsi = alur[k["status"]]
    info(f"Status saat ini: {k['status']}")
    baru = pilih("Ubah status menjadi", opsi)

    if baru in ("menunggu", "terbit"):
        masalah = masalah_terbit(k)
        for m in masalah:
            peringatan(m)
        if masalah and (not admin or not konfirmasi("Abaikan masalah dan lanjutkan?")):
            return
    catatan = ""
    if baru == "ditolak" and admin:
        catatan = minta_teks("Masukan untuk pengajar", wajib=False)
    terapkan_status(k, baru, user, catatan)
    teks = f"Status sekarang '{baru}'."
    if baru == "menunggu" and not admin:
        teks += " Admin akan meninjau kursusmu."
    sukses(teks)


def terapkan_status(k, baru, user, catatan=""):
    k["status"] = baru
    k["catatan_review"] = catatan if baru == "ditolak" else ""
    if baru == "menunggu":
        for u in data_pengguna.values():
            if u["peran"] == "admin":
                kirim_notifikasi(u["id"], f"Kursus '{k['judul']}' menunggu ditinjau.")
    elif user["peran"] == "admin" and baru in ("terbit", "ditolak"):
        pesan = f"Kursusmu '{k['judul']}' berstatus {baru}."
        if catatan:
            pesan += f" Masukan: {catatan}"
        kirim_notifikasi(k["pengajar_id"], pesan)
    simpan_data()


def menu_kelola_kursus(user):
    admin = (user["peran"] == "admin")
    judul_menu = "Kelola Semua Kursus" if admin else "Kelola Kursus Saya"

    while True:
        banner(judul_menu)
        pilihan = menu([("1", "Lihat / cari / filter / urutkan kursus"), ("2", "Tambah kursus baru"),
                        ("3", "Ubah info kursus"), ("4", "Ubah kurikulum (bagian & materi)"),
                        ("5", "Ubah status (ajukan / arsipkan / ...)"), ("6", "Hapus kursus"),
                        ("7", "Peserta & progres"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            katalog(judul_menu, "kelola", user)
            continue
        if pilihan == "2":
            pengajar_id = user["id"]
            if admin:
                daftar_pengajar = []
                for u in data_pengguna.values():
                    if u["peran"] == "pengajar":
                        daftar_pengajar.append(u)
                if len(daftar_pengajar) == 0:
                    peringatan("Buat akun pengajar terlebih dahulu.")
                    tunggu()
                    continue
                banner("Tambah Kursus Baru")
                tabel_pengguna(daftar_pengajar)
                while True:
                    isi = minta_teks("ID pengajar").upper()
                    if isi in data_pengguna and data_pengguna[isi]["peran"] == "pengajar":
                        pengajar_id = isi
                        break
                    peringatan("Bukan ID pengajar yang valid.")
            data = form_kursus(pengajar_id)
            kid = id_baru("kursus")
            data_kursus[kid] = {"id": kid, "bagian": [], "materi_berikutnya": 1, "status": "draf",
                                "catatan_review": "", "dibuat": sekarang()}
            data_kursus[kid].update(data)
            simpan_data()
            sukses(f"Kursus {kid} dibuat sebagai draf. Tambahkan materi, lalu ajukan untuk ditinjau.")
            if konfirmasi("Buka penyusun kurikulum sekarang?"):
                menu_kurikulum(data_kursus[kid])
            continue

        k = pilih_kursus_kelolaan(user)
        if not k:
            tunggu()
            continue
        if pilihan == "3":
            k.update(form_kursus(k["pengajar_id"], k))
            simpan_data()
            sukses("Kursus diperbarui.")
        elif pilihan == "4":
            menu_kurikulum(k)
            continue
        elif pilihan == "5":
            ubah_status(user, k)
        elif pilihan == "6":
            jumlah = jumlah_peserta(k["id"])
            if jumlah > 0 and not admin:
                peringatan(f"Ada {jumlah} peserta terdaftar. Kursus tidak bisa dihapus - arsipkan saja.")
            else:
                pertanyaan = f"Hapus '{k['judul']}'"
                if jumlah > 0:
                    pertanyaan += f" beserta {jumlah} pendaftaran (peserta di-refund)"
                if konfirmasi(pertanyaan + "?"):
                    hapus_kursus(k)
                    simpan_data()
                    sukses("Kursus dihapus.")
        elif pilihan == "7":
            banner("Peserta & Progres", k["judul"])
            tabel_pendaftaran(pendaftaran_kursus(k["id"]))
        tunggu()


# ---------------------------------------------------------------- FITUR PENGAJAR
def id_kursus_kelolaan(user):
    hasil = []
    for k in kursus_kelolaan(user):
        hasil.append(k["id"])
    return hasil


def inbox_tanya_jawab(user):
    while True:
        banner("Kotak Tanya Jawab")
        ids = id_kursus_kelolaan(user)
        belum = []
        sudah = []
        for tny in data_pertanyaan.values():
            if tny["kursus_id"] in ids:
                if tny["jawaban"]:
                    sudah.append(tny)
                else:
                    belum.append(tny)
        semua = urutkan_berdasarkan(belum, "dibuat") + urutkan_berdasarkan(sudah, "dibuat")
        tabel_pertanyaan(semua)
        if len(semua) == 0:
            tunggu()
            return
        qid = minta_teks("ID pertanyaan yang dijawab / diubah (kosongkan untuk kembali)", wajib=False).upper()
        if qid == "":
            return
        tny = None
        for item in semua:
            if item["id"] == qid:
                tny = item
        if not tny:
            peringatan("Pertanyaan tidak ditemukan.")
        else:
            print(f"\n  Tanya: {tny['teks']}")
            tny["jawaban"] = minta_teks("Jawabanmu", tny["jawaban"])
            tny["dijawab_oleh"] = user["id"]
            tny["dijawab_pada"] = sekarang()
            kirim_notifikasi(tny["pelajar_id"], f"Pertanyaanmu di '{data_kursus[tny['kursus_id']]['judul']}' sudah dijawab.")
            simpan_data()
            sukses("Jawaban terkirim.")
        tunggu()


def menu_ulasan(user):
    while True:
        banner("Ulasan Peserta")
        ids = id_kursus_kelolaan(user)
        daftar = []
        for dft in data_pendaftaran.values():
            if dft["kursus_id"] in ids and dft.get("rating"):
                daftar.append(dft)
        daftar = urutkan_berdasarkan(daftar, "daftar_pada", True)
        baris = []
        for dft in daftar:
            baris.append([dft["id"], data_kursus[dft["kursus_id"]]["judul"], nama_pengguna(dft["pelajar_id"]),
                          f"{dft['rating']}/5", dft["ulasan"] or "-", "ya" if dft["balasan"] else "BELUM"])
        cetak_tabel(["ID", "Kursus", "Pelajar", "Bintang", "Ulasan", "Dibalas"], [6, 22, 16, 7, 34, 7],
                    baris, "Belum ada ulasan.")
        if len(daftar) == 0:
            tunggu()
            return
        did = minta_teks("ID pendaftaran yang dibalas (kosongkan untuk kembali)", wajib=False).upper()
        if did == "":
            return
        dft = None
        for item in daftar:
            if item["id"] == did:
                dft = item
        if not dft:
            peringatan("Ulasan tidak ditemukan.")
        else:
            dft["balasan"] = minta_teks("Balasan publikmu", dft["balasan"])
            kirim_notifikasi(dft["pelajar_id"], f"Pengajar membalas ulasanmu di '{data_kursus[dft['kursus_id']]['judul']}'.")
            simpan_data()
            sukses("Balasan disimpan.")
        tunggu()


def menu_pengumuman(user):
    while True:
        banner("Pengumuman")
        ids = id_kursus_kelolaan(user)
        daftar = []
        for pgm in data_pengumuman.values():
            if pgm["kursus_id"] in ids:
                daftar.append(pgm)
        daftar = urutkan_berdasarkan(daftar, "dibuat", True)
        baris = []
        for pgm in daftar:
            baris.append([pgm["id"], pgm["dibuat"], data_kursus[pgm["kursus_id"]]["judul"], pgm["judul"], pgm["pesan"]])
        cetak_tabel(["ID", "Waktu", "Kursus", "Judul", "Pesan"], [6, 16, 24, 24, 34], baris, "Belum ada pengumuman.")
        pilihan = menu([("1", "Buat pengumuman"), ("2", "Hapus pengumuman"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            k = pilih_kursus_kelolaan(user, hanya_status=("terbit", "arsip"))
            if k:
                pid = id_baru("pengumuman")
                data_pengumuman[pid] = {"id": pid, "kursus_id": k["id"], "pengajar_id": k["pengajar_id"],
                                        "judul": minta_teks("Judul"), "pesan": minta_teks("Pesan"),
                                        "dibuat": sekarang()}
                for dft in pendaftaran_kursus(k["id"]):
                    kirim_notifikasi(dft["pelajar_id"], f"Pengumuman baru di '{k['judul']}': {data_pengumuman[pid]['judul']}")
                simpan_data()
                sukses("Pengumuman dikirim ke semua peserta.")
        else:
            pgm = data_pengumuman.get(minta_teks("ID pengumuman", wajib=False).upper())
            if pgm and pgm["kursus_id"] in ids:
                if konfirmasi("Hapus pengumuman ini?"):
                    del data_pengumuman[pgm["id"]]
                    simpan_data()
                    sukses("Dihapus.")
            else:
                peringatan("Pengumuman tidak ditemukan.")
        tunggu()


def menu_penghasilan(user):
    while True:
        banner("Penghasilan & Penarikan", f"Saldo tersedia: {rupiah(user['saldo'])}")
        milik = kursus_kelolaan(user)
        kotor_total = 0
        bagian_total = 0
        siswa = []
        baris = []
        for k in milik:
            kotor = 0
            bagian = 0
            for dft in pendaftaran_kursus(k["id"]):
                kotor += dft["harga_bayar"]
                bagian += dft["bagian_pengajar"]
                if dft["pelajar_id"] not in siswa:
                    siswa.append(dft["pelajar_id"])
            kotor_total += kotor
            bagian_total += bagian
            baris.append([k["id"], k["judul"], k["status"], jumlah_peserta(k["id"]), teks_rating(k["id"]),
                          rupiah(kotor), rupiah(bagian)])
        print(f"\n  Penjualan kotor: {rupiah(kotor_total)}   |   "
              f"Potongan platform ({int(POTONGAN_PLATFORM * 100)}%): {rupiah(kotor_total - bagian_total)}   |   "
              f"Bagianmu: {rupiah(bagian_total)}   |   Siswa: {len(siswa)}")
        cetak_tabel(["ID", "Kursus", "Status", "Peserta", "Rating", "Kotor", "Bagianmu"],
                    [6, 28, 9, 7, 6, 14, 14], baris, "Kamu belum punya kursus.")
        pilihan = menu([("1", "Riwayat transaksi"), ("2", "Tarik penghasilan"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            tabel_transaksi(transaksi_milik(user)[:20], tampil_pengguna=False)
        elif user["saldo"] < MIN_TARIK:
            peringatan(f"Penarikan minimal {rupiah(MIN_TARIK)}.")
        else:
            jumlah = minta_angka(f"Jumlah ({rupiah(MIN_TARIK)} - {rupiah(user['saldo'])})", MIN_TARIK, user["saldo"])
            ubah_saldo(user, -jumlah, "penarikan", "Penarikan ke rekening bank")
            simpan_data()
            sukses(f"Penarikan {rupiah(jumlah)} diajukan. Sisa saldo: {rupiah(user['saldo'])}")
        tunggu()


def menu_pengajar(user):
    while True:
        ids = id_kursus_kelolaan(user)
        belum_dijawab = 0
        for tny in data_pertanyaan.values():
            if tny["kursus_id"] in ids and not tny["jawaban"]:
                belum_dijawab += 1
        banner("Dashboard Pengajar",
               f"Halo, {user['nama']}  |  Kursus: {len(ids)}  |  Saldo: {rupiah(user['saldo'])}"
               f"  |  Pertanyaan belum dijawab: {belum_dijawab}  |  Belum dibaca: {jumlah_belum_dibaca(user)}")
        pilihan = menu([("1", "Kelola kursus saya"), ("2", "Kotak tanya jawab"), ("3", "Ulasan peserta & balasan"),
                        ("4", "Pengumuman"), ("5", "Kupon"), ("6", "Penghasilan & penarikan"),
                        ("7", "Notifikasi"), ("8", "Profil saya"), ("0", "Logout")])
        if pilihan == "0":
            return
        elif pilihan == "1":
            menu_kelola_kursus(user)
        elif pilihan == "2":
            inbox_tanya_jawab(user)
        elif pilihan == "3":
            menu_ulasan(user)
        elif pilihan == "4":
            menu_pengumuman(user)
        elif pilihan == "5":
            menu_kupon(user)
        elif pilihan == "6":
            menu_penghasilan(user)
        elif pilihan == "7":
            menu_notifikasi(user)
        elif pilihan == "8":
            menu_profil(user)


# ---------------------------------------------------------------- FITUR ADMIN
def dashboard_admin():
    banner("Dashboard Admin - Ringkasan")
    garis_bagian("Pengguna")
    for peran in PERAN:
        jumlah = 0
        for u in data_pengguna.values():
            if u["peran"] == peran:
                jumlah += 1
        print(f"  {peran.title():<10}: {jumlah}")
    nonaktif = 0
    for u in data_pengguna.values():
        if not u["aktif"]:
            nonaktif += 1
    print(f"  {'Nonaktif':<10}: {nonaktif}")

    garis_bagian("Platform")
    ringkas = []
    for status in STATUS_KURSUS:
        jumlah = 0
        for k in data_kursus.values():
            if k["status"] == status:
                jumlah += 1
        ringkas.append(f"{jumlah} {status}")
    print("  Kursus      : " + ", ".join(ringkas))

    kotor = 0
    bagian = 0
    for dft in data_pendaftaran.values():
        kotor += dft["harga_bayar"]
        bagian += dft["bagian_pengajar"]
    kupon_aktif = 0
    for kp in data_kupon.values():
        if kp["aktif"]:
            kupon_aktif += 1
    belum_dijawab = 0
    for tny in data_pertanyaan.values():
        if not tny["jawaban"]:
            belum_dijawab += 1
    print(f"  Pendaftaran : {len(data_pendaftaran)}   |   Kupon aktif: {kupon_aktif}")
    print(f"  Penjualan kotor: {rupiah(kotor)}   |   Pendapatan platform: {rupiah(kotor - bagian)}"
          f"   |   Pertanyaan terbuka: {belum_dijawab}")

    garis_bagian("3 kursus dengan peserta terbanyak")
    teratas = sorted(data_kursus.values(), key=nilai_peserta, reverse=True)
    tabel_kursus(teratas[:3], tampil_status=True, tampil_pengajar=True)

    garis_bagian("5 pendaftaran terbaru")
    terbaru = urutkan_berdasarkan(list(data_pendaftaran.values()), "daftar_pada", True)
    tabel_pendaftaran(terbaru[:5])
    tunggu()


def antrean_review(admin):
    while True:
        banner("Antrean Review Kursus")
        antrean = []
        for k in data_kursus.values():
            if k["status"] == "menunggu":
                antrean.append(k)
        tabel_kursus(antrean, tampil_status=True, tampil_pengajar=True)
        if len(antrean) == 0:
            tunggu()
            return
        kid = minta_teks("ID kursus yang ditinjau (kosongkan untuk kembali)", wajib=False).upper()
        if kid == "":
            return
        k = None
        for item in antrean:
            if item["id"] == kid:
                k = item
        if not k:
            peringatan("Kursus tidak ada di antrean.")
            tunggu()
            continue
        tampil_detail_kursus(k)
        for m in masalah_terbit(k):
            peringatan(m)
        pilihan = menu([("1", "Setujui & terbitkan"), ("2", "Tolak dengan masukan"), ("0", "Kembali")])
        if pilihan == "1":
            terapkan_status(k, "terbit", admin)
            sukses("Kursus disetujui dan terbit. Pengajar sudah diberi tahu.")
        elif pilihan == "2":
            terapkan_status(k, "ditolak", admin, minta_teks("Masukan untuk pengajar"))
            sukses("Kursus ditolak. Pengajar sudah diberi tahu.")
        tunggu()


def pilih_pengguna():
    banner("Pilih Pengguna")
    tabel_pengguna(urutkan_berdasarkan(list(data_pengguna.values()), "id"))
    uid = minta_teks("ID pengguna (kosongkan untuk batal)", wajib=False).upper()
    user = data_pengguna.get(uid)
    if uid != "" and not user:
        peringatan("Pengguna tidak ditemukan.")
    return user


def daftar_pengguna_filter():
    print()
    peran = pilih("Filter peran (kosong = semua)", [p.title() for p in PERAN], boleh_kosong=True)
    kata = minta_teks("Cari nama/username/email (kosong = semua)", wajib=False).lower()
    print("   1. Nama  2. Terbaru  3. Saldo (terbesar)  4. ID")
    while True:
        urut = minta_teks("Urutkan berdasarkan", "4")
        if urut in ("1", "2", "3", "4"):
            break
        peringatan("Pilih angka 1-4.")
    hasil = []
    for u in data_pengguna.values():
        teks = (u["nama"] + " " + u["username"] + " " + u["email"]).lower()
        if peran and u["peran"] != peran.lower():
            continue
        if kata and kata not in teks:
            continue
        hasil.append(u)
    if urut == "1":
        hasil = sorted(hasil, key=kunci_nama)
    elif urut == "2":
        hasil = urutkan_berdasarkan(hasil, "dibuat", True)
    elif urut == "3":
        hasil = urutkan_berdasarkan(hasil, "saldo", True)
    else:
        hasil = urutkan_berdasarkan(hasil, "id")
    banner("Pengguna")
    tabel_pengguna(hasil)
    print(f"  {len(hasil)} pengguna")


def ubah_pengguna(user, admin):
    user["nama"] = minta_teks("Nama lengkap", user["nama"])
    while True:
        email = minta_teks("Email", user["email"])
        if email_valid(email):
            user["email"] = email
            break
        peringatan("Format email tidak valid.")
    if user["peran"] == "pengajar":
        user["headline"] = minta_teks("Headline", user["headline"], wajib=False)
        user["bio"] = minta_teks("Bio", user["bio"], wajib=False)
    saldo_baru = minta_angka("Saldo (perubahan dicatat sebagai penyesuaian)", default=user["saldo"])
    if saldo_baru != user["saldo"]:
        ubah_saldo(user, saldo_baru - user["saldo"], "penyesuaian", f"Disesuaikan oleh admin {admin['username']}")
    simpan_data()
    sukses("Pengguna diperbarui.")


def menu_admin_pengguna(admin):
    while True:
        banner("Kelola Pengguna")
        pilihan = menu([("1", "Lihat / cari / filter / urutkan pengguna"), ("2", "Buat pengguna"),
                        ("3", "Ubah pengguna"), ("4", "Hapus pengguna"), ("5", "Aktifkan / nonaktifkan pengguna"),
                        ("6", "Reset password"), ("7", "Lihat pendaftaran pengguna"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            daftar_pengguna_filter()
        elif pilihan == "2":
            banner("Buat Pengguna")
            print()
            user = daftar_akun_baru(pilih("Peran", [p.title() for p in PERAN]).lower())
            sukses(f"Pengguna {user['id']} dibuat.")
        else:
            user = pilih_pengguna()
            if not user:
                tunggu()
                continue
            if pilihan == "3":
                ubah_pengguna(user, admin)
            elif pilihan == "4":
                jumlah_admin = 0
                for u in data_pengguna.values():
                    if u["peran"] == "admin":
                        jumlah_admin += 1
                if user["id"] == admin["id"]:
                    peringatan("Kamu tidak bisa menghapus akunmu sendiri.")
                elif user["peran"] == "admin" and jumlah_admin <= 1:
                    peringatan("Minimal harus ada satu admin.")
                elif konfirmasi(f"Hapus {user['username']} ({user['peran']}) beserta SEMUA data terkait?"):
                    hapus_pengguna(user)
                    sukses("Pengguna dan data terkait dihapus.")
            elif pilihan == "5":
                if user["id"] == admin["id"]:
                    peringatan("Kamu tidak bisa menonaktifkan akunmu sendiri.")
                else:
                    user["aktif"] = not user["aktif"]
                    simpan_data()
                    status = "aktif" if user["aktif"] else "DINONAKTIFKAN"
                    sukses(f"{user['username']} sekarang {status}.")
            elif pilihan == "6":
                baru = minta_password("Password baru (min 6 karakter)")
                if len(baru) < 6:
                    peringatan("Password terlalu pendek.")
                else:
                    user["password"] = baru
                    simpan_data()
                    sukses("Password berhasil direset.")
            elif pilihan == "7":
                tabel_pendaftaran(pendaftaran_pelajar(user))
        tunggu()


def menu_admin_pendaftaran():
    while True:
        banner("Kelola Pendaftaran")
        pilihan = menu([("1", "Lihat / cari pendaftaran"), ("2", "Tambah pendaftaran"),
                        ("3", "Ubah pendaftaran"), ("4", "Hapus pendaftaran"), ("0", "Kembali")])
        if pilihan == "0":
            return
        if pilihan == "1":
            kata = minta_teks("Cari pelajar atau kursus (kosong = semua)", wajib=False).lower()
            hasil = []
            for dft in data_pendaftaran.values():
                k = data_kursus.get(dft["kursus_id"])
                teks = nama_pengguna(dft["pelajar_id"]) + " " + (k["judul"] if k else "")
                if kata == "" or kata in teks.lower():
                    hasil.append(dft)
            hasil = urutkan_berdasarkan(hasil, "daftar_pada", True)
            banner("Pendaftaran")
            tabel_pendaftaran(hasil)
            print(f"  {len(hasil)} pendaftaran")
        elif pilihan == "2":
            banner("Tambah Pendaftaran")
            daftar_pelajar = []
            for u in data_pengguna.values():
                if u["peran"] == "pelajar":
                    daftar_pelajar.append(u)
            tabel_pengguna(daftar_pelajar)
            while True:
                pid = minta_teks("ID pelajar").upper()
                if pid in data_pengguna and data_pengguna[pid]["peran"] == "pelajar":
                    break
                peringatan("Bukan ID pelajar yang valid.")
            tabel_kursus(list(data_kursus.values()), tampil_status=True, tampil_pengajar=True)
            while True:
                kid = minta_teks("ID kursus").upper()
                if kid in data_kursus:
                    break
                peringatan("Kursus tidak ditemukan.")
            bayar = konfirmasi("Tagih saldo dompet pelajar?")
            berhasil, pesan = beli_kursus(data_pengguna[pid], data_kursus[kid], bayar=bayar, paksa=True)
            if berhasil:
                sukses(pesan)
            else:
                peringatan(pesan)
        else:
            banner("Pilih Pendaftaran")
            tabel_pendaftaran(urutkan_berdasarkan(list(data_pendaftaran.values()), "id"))
            did = minta_teks("ID pendaftaran (kosongkan untuk batal)", wajib=False).upper()
            dft = data_pendaftaran.get(did)
            if did != "" and not dft:
                peringatan("Pendaftaran tidak ditemukan.")
            elif dft and pilihan == "3":
                aksi = menu([("1", "Tandai semua materi selesai"), ("2", "Reset progres"),
                             ("3", "Ubah rating / ulasan"), ("0", "Batal")])
                k = data_kursus.get(dft["kursus_id"])
                berubah = True
                if aksi == "1" and k:
                    dft["selesai"] = daftar_id_materi(k)
                    dft["selesai_pada"] = sekarang()
                elif aksi == "2":
                    dft["selesai"] = []
                    dft["selesai_pada"] = None
                elif aksi == "3":
                    dft["rating"] = minta_angka("Rating 1-5 (kosong = tanpa rating)", 1, 5, default=dft.get("rating"), wajib=False)
                    dft["ulasan"] = minta_teks("Ulasan", dft.get("ulasan"), wajib=False)
                else:
                    berubah = False
                if berubah:
                    simpan_data()
                    sukses("Pendaftaran diperbarui.")
            elif dft:
                refund = konfirmasi(f"Refund {rupiah(dft['harga_bayar'])} ke pelajar (dan batalkan bagian pengajar)?")
                if konfirmasi("Yakin hapus pendaftaran ini?"):
                    hapus_pendaftaran(dft, refund)
                    simpan_data()
                    sukses("Pendaftaran dihapus.")
        tunggu()


def buku_transaksi():
    banner("Buku Transaksi")
    uid = minta_teks("Filter ID pengguna (kosong = semua)", wajib=False).upper()
    jenis = pilih("Filter jenis (kosong = semua)", JENIS_TRANSAKSI, boleh_kosong=True)
    hasil = []
    total = 0
    for tx in data_transaksi.values():
        if (uid == "" or tx["pengguna_id"] == uid) and (jenis == "" or tx["jenis"] == jenis):
            hasil.append(tx)
            total += tx["jumlah"]
    hasil = urutkan_berdasarkan(hasil, "id", True)
    banner("Buku Transaksi")
    tabel_transaksi(hasil[:30])
    print(f"  Menampilkan {min(30, len(hasil))} dari {len(hasil)} transaksi   |   Jumlah bersih: {rupiah_bertanda(total)}")
    tunggu()


def moderasi():
    while True:
        banner("Moderasi Konten")
        pilihan = menu([("1", "Ulasan"), ("2", "Tanya jawab"), ("3", "Pengumuman"), ("0", "Kembali")])
        if pilihan == "0":
            return
        banner("Moderasi Konten")
        if pilihan == "1":
            daftar = []
            for dft in data_pendaftaran.values():
                if dft.get("rating"):
                    daftar.append(dft)
            baris = []
            for dft in daftar:
                k = data_kursus.get(dft["kursus_id"])
                baris.append([dft["id"], k["judul"] if k else "?", nama_pengguna(dft["pelajar_id"]),
                              f"{dft['rating']}/5", dft["ulasan"] or "-"])
            cetak_tabel(["ID", "Kursus", "Pelajar", "Bintang", "Ulasan"], [6, 22, 16, 7, 40], baris, "Belum ada ulasan.")
            dft = data_pendaftaran.get(minta_teks("ID pendaftaran yang ulasannya dihapus (kosong = batal)", wajib=False).upper())
            if dft and dft.get("rating") and konfirmasi("Hapus ulasan dan balasannya?"):
                dft["rating"] = None
                dft["ulasan"] = ""
                dft["balasan"] = ""
                simpan_data()
                sukses("Ulasan dihapus.")
        elif pilihan == "2":
            tabel_pertanyaan(list(data_pertanyaan.values()))
            tny = data_pertanyaan.get(minta_teks("ID pertanyaan yang dihapus (kosong = batal)", wajib=False).upper())
            if tny and konfirmasi("Hapus pertanyaan ini?"):
                del data_pertanyaan[tny["id"]]
                simpan_data()
                sukses("Pertanyaan dihapus.")
        else:
            baris = []
            for pgm in data_pengumuman.values():
                k = data_kursus.get(pgm["kursus_id"])
                baris.append([pgm["id"], k["judul"] if k else "?", pgm["judul"], pgm["pesan"]])
            cetak_tabel(["ID", "Kursus", "Judul", "Pesan"], [6, 22, 24, 40], baris, "Belum ada pengumuman.")
            pgm = data_pengumuman.get(minta_teks("ID pengumuman yang dihapus (kosong = batal)", wajib=False).upper())
            if pgm and konfirmasi("Hapus pengumuman ini?"):
                del data_pengumuman[pgm["id"]]
                simpan_data()
                sukses("Pengumuman dihapus.")
        tunggu()


def laporan():
    banner("Laporan")
    garis_bagian("Pendapatan per pengajar")
    data_baris = []
    for u in data_pengguna.values():
        if u["peran"] != "pengajar":
            continue
        kotor = 0
        bagian = 0
        siswa = []
        jumlah_kursus = 0
        for k in data_kursus.values():
            if k["pengajar_id"] == u["id"]:
                jumlah_kursus += 1
                for dft in pendaftaran_kursus(k["id"]):
                    kotor += dft["harga_bayar"]
                    bagian += dft["bagian_pengajar"]
                    if dft["pelajar_id"] not in siswa:
                        siswa.append(dft["pelajar_id"])
        data_baris.append([kotor, u["id"], u["nama"], jumlah_kursus, len(siswa), kotor - bagian, bagian])
    data_baris.sort(reverse=True)
    baris = []
    for b in data_baris:
        baris.append([b[1], b[2], b[3], b[4], rupiah(b[0]), rupiah(b[5]), rupiah(b[6])])
    cetak_tabel(["ID", "Pengajar", "Kursus", "Siswa", "Kotor", "Potongan", "Bagian pengajar"],
                [6, 22, 7, 6, 15, 15, 15], baris, "Belum ada pengajar.")

    garis_bagian("Pendapatan per kategori")
    baris = []
    for kategori in KATEGORI:
        jumlah_kursus = 0
        jumlah_daftar = 0
        pendapatan = 0
        for k in data_kursus.values():
            if k["kategori"] == kategori:
                jumlah_kursus += 1
                for dft in pendaftaran_kursus(k["id"]):
                    jumlah_daftar += 1
                    pendapatan += dft["harga_bayar"]
        baris.append([kategori, jumlah_kursus, jumlah_daftar, rupiah(pendapatan)])
    cetak_tabel(["Kategori", "Kursus", "Pendaftaran", "Pendapatan"], [14, 7, 11, 15], baris)

    garis_bagian("Kursus dengan rating terbaik")
    punya_rating = []
    for k in data_kursus.values():
        if rata_rating(k["id"]):
            punya_rating.append(k)
    punya_rating = sorted(punya_rating, key=nilai_rating, reverse=True)
    tabel_kursus(punya_rating[:5], tampil_status=True, tampil_pengajar=True)

    garis_bagian("Pemakaian kupon")
    tabel_kupon(urutkan_berdasarkan(list(data_kupon.values()), "terpakai", True)[:5])
    tunggu()


def backup_data():
    folder = os.path.join(FOLDER_BACKUP, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(folder, exist_ok=True)
    simpan_data()
    for nama in SEMUA_TABEL:
        shutil.copy(os.path.join(FOLDER_DATA, nama + ".json"), os.path.join(folder, nama + ".json"))
    sukses(f"Backup disimpan di {folder}")


def menu_admin(user):
    while True:
        menunggu = 0
        for k in data_kursus.values():
            if k["status"] == "menunggu":
                menunggu += 1
        banner("Panel Kontrol Admin",
               f"Masuk sebagai {user['nama']}  |  Kursus menunggu review: {menunggu}  |  Belum dibaca: {jumlah_belum_dibaca(user)}")
        pilihan = menu([("1", "Dashboard"), ("2", "Kelola pengguna"), ("3", "Kelola kursus"),
                        ("4", f"Antrean review kursus ({menunggu})"), ("5", "Kelola pendaftaran"),
                        ("6", "Kelola kupon"), ("7", "Buku transaksi"), ("8", "Moderasi konten"),
                        ("9", "Laporan"), ("b", "Backup data"), ("n", "Notifikasi"),
                        ("p", "Profil saya"), ("0", "Logout")])
        if pilihan == "0":
            return
        elif pilihan == "1":
            dashboard_admin()
        elif pilihan == "2":
            menu_admin_pengguna(user)
        elif pilihan == "3":
            menu_kelola_kursus(user)
        elif pilihan == "4":
            antrean_review(user)
        elif pilihan == "5":
            menu_admin_pendaftaran()
        elif pilihan == "6":
            menu_kupon(user)
        elif pilihan == "7":
            buku_transaksi()
        elif pilihan == "8":
            moderasi()
        elif pilihan == "9":
            laporan()
        elif pilihan == "b":
            backup_data()
            tunggu()
        elif pilihan == "n":
            menu_notifikasi(user)
        elif pilihan == "p":
            menu_profil(user)


# ---------------------------------------------------------------- DATA CONTOH & PROGRAM UTAMA
def buat_kursus_demo(pengajar, judul, kategori, level, bahasa, harga, deskripsi, tujuan, syarat, bagian, umur_hari):
    kid = id_baru("kursus")
    daftar_bagian, berikutnya = buat_bagian(bagian)
    data_kursus[kid] = {
        "id": kid, "judul": judul, "kategori": kategori, "level": level, "bahasa": bahasa,
        "harga": harga, "deskripsi": deskripsi, "tujuan": tujuan, "syarat": syarat,
        "bagian": daftar_bagian, "materi_berikutnya": berikutnya, "pengajar_id": pengajar["id"],
        "status": "terbit", "catatan_review": "",
        "dibuat": hari_lalu(umur_hari) if umur_hari > 0 else sekarang(),
    }
    return data_kursus[kid]


def isi_data_demo():
    budi = buat_pengguna("pengajar1", "pengajar123", "Dr. Budi Santoso", "budi@kursus.local", "pengajar",
                         "Data Engineer Senior & Dosen",
                         "Budi berpengalaman lebih dari 10 tahun mengajar pemrograman dan data science.")
    siti = buat_pengguna("pengajar2", "pengajar123", "Siti Rahma, M.Des", "siti@kursus.local", "pengajar",
                         "Product Designer & Digital Marketer",
                         "Siti memimpin tim desain dan mengajar UI/UX serta pemasaran digital secara praktis.")
    andi = buat_pengguna("pelajar1", "pelajar123", "Andi Pratama", "andi@mail.com", "pelajar")
    ubah_saldo(andi, 5000000, "topup", "Bonus selamat datang")

    python = buat_kursus_demo(
        budi, "Python untuk Pemula", "Pemrograman", "Pemula", "Indonesia", 350000,
        "Belajar Python dari nol: variabel, percabangan, fungsi, dan pengolahan file.",
        ["Menulis program Python dengan percaya diri", "Memakai fungsi, list, dan dictionary", "Membaca dan menulis file"],
        ["Tidak perlu pengalaman coding", "Komputer dengan Python terpasang"],
        [("Memulai", [("Selamat datang & gambaran kursus", 5, True), ("Memasang Python", 10, True)]),
         ("Konsep dasar", [("Variabel dan tipe data", 18, False), ("Percabangan dan perulangan", 22, False),
                           ("Fungsi", 25, False)])], 60)
    buat_kursus_demo(
        budi, "Analisis Data dengan Pandas", "Data Science", "Menengah", "Indonesia", 550000,
        "Bersihkan, olah, dan visualisasikan data nyata dengan Pandas dan Matplotlib.",
        ["Membersihkan data berantakan", "Menggabungkan dataset", "Membuat grafik"], ["Dasar-dasar Python"],
        [("Dasar Pandas", [("Series dan DataFrame", 20, True), ("Memilih data", 18, False)]),
         ("Proyek nyata", [("Membersihkan dataset", 30, False), ("Visualisasi hasil", 25, False)])], 60)
    buat_kursus_demo(
        budi, "Dasar-Dasar Machine Learning", "Data Science", "Mahir", "Inggris", 950000,
        "Supervised dan unsupervised learning, evaluasi model, dan dasar deployment.",
        ["Melatih dan mengevaluasi model", "Menghindari overfitting"], ["Python dan statistika dasar"],
        [("Fondasi", [("Apa itu ML?", 12, True), ("Regresi linear", 30, False)]),
         ("Model", [("Decision tree", 28, False), ("Clustering", 26, False)])], 60)
    buat_kursus_demo(
        siti, "Dasar UI/UX Design", "Desain", "Pemula", "Indonesia", 450000,
        "Design thinking, wireframe, prototipe, dan uji kegunaan dengan Figma.",
        ["Membuat wireframe", "Membuat prototipe interaktif", "Menjalankan uji kegunaan"], ["Tidak perlu latar belakang desain"],
        [("Design thinking", [("Riset pengguna", 15, True), ("Persona & user journey", 20, False)]),
         ("Prototipe", [("Wireframing", 25, False), ("Prototipe Figma", 35, False)])], 60)
    buat_kursus_demo(
        siti, "Strategi Digital Marketing", "Pemasaran", "Menengah", "Indonesia", 400000,
        "SEO, media sosial, email funnel, dan analitik kampanye.",
        ["Merencanakan kampanye", "Mengukur ROI"], ["Istilah pemasaran dasar"],
        [("Strategi", [("Funnel", 14, True), ("Dasar SEO", 22, False)]),
         ("Eksekusi", [("Iklan media sosial", 24, False), ("Analitik", 20, False)])], 0)
    buat_kursus_demo(
        siti, "Bahasa Inggris untuk Bisnis", "Bahasa", "Pemula", "Inggris", 0,
        "Kursus gratis: email, rapat, dan presentasi dalam bahasa Inggris profesional.",
        ["Menulis email profesional", "Memimpin rapat"], ["Bahasa Inggris dasar"],
        [("Menulis", [("Etika email", 10, True), ("Laporan", 12, False)]),
         ("Berbicara", [("Rapat", 15, False)])], 0)

    ulasan_demo = [("sari", "Sari Wulandari", 5, "Jelas dan praktis. Sangat direkomendasikan!"),
                   ("dewi", "Dewi Lestari", 4, "Ritme belajarnya cocok untuk pemula."),
                   ("rudi", "Rudi Hartono", 5, "Kursus pengantar terbaik yang pernah saya ikuti.")]
    sari = None
    for username, nama, rating, teks in ulasan_demo:
        u = buat_pengguna(username, "pelajar123", nama, f"{username}@mail.com", "pelajar")
        ubah_saldo(u, 1000000, "topup", "Saldo awal")
        beli_kursus(u, python)
        dft = cari_pendaftaran(u["id"], python["id"])
        dft["rating"] = rating
        dft["ulasan"] = teks
        dft["selesai"] = daftar_id_materi(python)
        dft["selesai_pada"] = sekarang()
        if username == "sari":
            sari = u

    data_kupon["KPN001"] = {"id": "KPN001", "kode": "SELAMAT20", "persen": 20, "pemilik_id": budi["id"],
                            "kursus_id": None, "maks_pakai": 0, "terpakai": 0,
                            "berlaku_sampai": tanggal_nanti(90), "aktif": True}
    data_kupon["KPN002"] = {"id": "KPN002", "kode": "PYTHON50", "persen": 50, "pemilik_id": budi["id"],
                            "kursus_id": python["id"], "maks_pakai": 10, "terpakai": 0,
                            "berlaku_sampai": tanggal_nanti(30), "aktif": True}
    data_pertanyaan["TNY001"] = {"id": "TNY001", "kursus_id": python["id"], "pelajar_id": sari["id"],
                                 "teks": "Apakah perlu memasang aplikasi lain selain Python?", "jawaban": "",
                                 "dijawab_oleh": None, "dibuat": sekarang(), "dijawab_pada": None}
    data_pengumuman["PGM001"] = {"id": "PGM001", "kursus_id": python["id"], "pengajar_id": budi["id"],
                                 "judul": "Materi bonus segera hadir",
                                 "pesan": "Saya akan menambahkan materi tentang virtual environment.",
                                 "dibuat": sekarang()}


def main():
    pertama_kali = not os.path.exists(os.path.join(FOLDER_DATA, "pengguna.json"))
    muat_data()
    akun_lama = 0
    for u in data_pengguna.values():
        if "password" not in u:
            akun_lama += 1
    if akun_lama:
        peringatan(f"{akun_lama} akun tersimpan dengan format password lama (hash) dan tidak bisa login.")
        info("Hapus folder data_kursus agar data dibuat ulang, atau reset password akun itu lewat admin.")
        tunggu()
    ada_admin = False
    for u in data_pengguna.values():
        if u["peran"] == "admin":
            ada_admin = True
    if not ada_admin:
        buat_pengguna("admin", "root", "Administrator Sistem", "admin@kursus.local", "admin")
    if pertama_kali:
        isi_data_demo()
    simpan_data()

    try:
        while True:
            banner("Selamat Datang", "Belajar apa saja, ajarkan apa saja.")
            pilihan = menu([("1", "Lihat kursus"), ("2", "Login"), ("3", "Daftar"), ("0", "Keluar")])
            if pilihan == "0":
                print("\n  Terima kasih telah menggunakan aplikasi ini. Sampai jumpa!\n")
                break
            elif pilihan == "1":
                katalog("Katalog Kursus", "tamu")
            elif pilihan == "2":
                user = login()
                if user:
                    if user["peran"] == "pelajar":
                        menu_pelajar(user)
                    elif user["peran"] == "pengajar":
                        menu_pengajar(user)
                    else:
                        menu_admin(user)
            elif pilihan == "3":
                registrasi()
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Program dihentikan. Data sudah tersimpan. Sampai jumpa!\n")
    finally:
        simpan_data()


if __name__ == "__main__":
    main()
