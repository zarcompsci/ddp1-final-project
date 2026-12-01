import sqlite3

DB_NAME = "jadwal.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def ambil_semua_jadwal():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nama, hari, jam_mulai, jam_selesai
        FROM jadwal
        ORDER BY hari, jam_mulai
    """)

    rows = cursor.fetchall()
    conn.close()

    hasil = {}

    for jadwal_id, nama, hari, mulai, selesai in rows:

        if nama not in hasil:
            hasil[nama] = []

        hasil[nama].append({
            "id": jadwal_id,
            "hari": hari,
            "mulai": mulai,
            "selesai": selesai
        })

    return hasil


def tampilkan_jadwal():

    data = ambil_semua_jadwal()

    if not data:
        print("Belum ada jadwal sibuk.")
        return

    for nama, daftar in data.items():

        print(f"\nJadwal sibuk {nama}:")

        for jadwal in daftar:
            print(
                f"ID: {jadwal['id']} | "
                f"{jadwal['hari']} | "
                f"{jadwal['mulai']} - "
                f"{jadwal['selesai']}"
            )


def hapus_jadwal(jadwal_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM jadwal WHERE id = ?",
        (jadwal_id,)
    )

    berhasil = cursor.rowcount > 0

    conn.commit()
    conn.close()

    if berhasil:
        print("Jadwal berhasil dihapus.")
    else:
        print("ID jadwal tidak ditemukan.")
