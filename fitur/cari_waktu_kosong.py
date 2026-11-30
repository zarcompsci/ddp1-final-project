HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

def to_minutes(jam):
    h, m = map(int, jam.split(":"))
    return h * 60 + m

    