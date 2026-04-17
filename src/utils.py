from datetime import date
turkce_ay_adlari: list[str] = [
    "Ocak",
    "Şubat",
    "Mart",
    "Nisan",
    "Mayıs",
    "Haziran",
    "Temmuz",
    "Ağustos",
    "Eylül",
    "Ekim",
    "Kasım",
    "Aralık",
]


def para_formatla(tutar: float) -> str:
    """Float tutarı '1.234,56 ₺' formatına çevirir (Türkçe yerel)."""
    try:
        deger = float(tutar)
    except (TypeError, ValueError):
        deger = 0.0
    negatif = deger < 0
    mutlak = abs(round(deger, 2))
    ingilizce = f"{mutlak:,.2f}"
    turkce = ingilizce.replace(",", "X").replace(".", ",").replace("X", ".")
    isaret = "-" if negatif else ""
    return f"{isaret}{turkce} \u20ba"


def tarih_formatla(t: date) -> str:
    """date -> 'GG.AA.YYYY' (Türkçe yerel)."""
    if not isinstance(t, date):
        return ""
    return f"{t.day:02d}.{t.month:02d}.{t.year:04d}"


def ay_formatla(ay: str) -> str:
    """'2026-04' -> 'Nisan 2026'. Geçersiz girdide string olduğu gibi döner."""
    try:
        yil = int(ay[:4])
        ay_no = int(ay[5:7])
        if not (1 <= ay_no <= 12):
            return ay
        return f"{turkce_ay_adlari[ay_no - 1]} {yil}"
    except (ValueError, IndexError, TypeError):
        return str(ay)


def bu_ay() -> str:
    """Bugünün ay etiketini 'YYYY-MM' olarak döner."""
    bugun = date.today()
    return f"{bugun.year:04d}-{bugun.month:02d}"


def son_n_ay_listesi(n: int) -> list[str]:
    """Bugünden geriye son N ay (dahil, eski->yeni sırada)."""
    if n < 1:
        return []
    bugun = date.today()
    yil, ay = bugun.year, bugun.month
    aylar: list[str] = []
    for _ in range(n):
        aylar.append(f"{yil:04d}-{ay:02d}")
        ay -= 1
        if ay == 0:
            ay = 12
            yil -= 1
    aylar.reverse()
    return aylar
