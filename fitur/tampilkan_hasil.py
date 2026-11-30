
HARI = ["Senin", "Selasa", "Rabu", "Kamis",
        "Jumat", "Sabtu", "Minggu"]

def urutkan_hasil(hasil):
    return sorted(
        hasil,
        key=lambda x: (
            HARI.index(x["hari"]),
            x["mulai"]
        )
    )

def tampilkan_hasil(hasil):
    hasil_urut = urutkan_hasil(hasil)

    if not hasil_urut:
        print("Tidak ada waktu kosong bersama.")
        return

    print("=== REKOMENDASI WAKTU KOSONG ===")

    for slot in hasil_urut:
        print(
            f'{slot["hari"]}: '
            f'{slot["mulai"]} - {slot["selesai"]}'
        )
