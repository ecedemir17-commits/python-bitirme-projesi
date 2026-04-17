import math
import re
from datetime import date, datetime
from typing import Any, Optional

_AY_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
_TIPLER = {"gelir", "gider"}


def tutari_dogrula(tutar: Any) -> float:
    """Tutarı float'a çevirir, sıfırdan büyük ve sonlu olduğunu garanti eder."""
    try:
        deger = float(tutar)
    except (TypeError, ValueError):
        raise ValueError("Tutar sayısal bir değer olmalıdır.")
    if not math.isfinite(deger):
        raise ValueError("Tutar geçerli bir sayı olmalıdır.")
    if deger <= 0:
        raise ValueError("Tutar sıfırdan büyük olmalıdır.")
    return round(deger, 2)


def tarihi_dogrula(tarih: Any) -> date:
    """Tarihi date'e çevirir, bugünden ileri olamayacağını kontrol eder."""
    if isinstance(tarih, datetime):
        sonuc = tarih.date()
    elif isinstance(tarih, date):
        sonuc = tarih
    elif isinstance(tarih, str):
        try:
            sonuc = date.fromisoformat(tarih)
        except ValueError:
            raise ValueError("Tarih formatı geçersiz (YYYY-MM-DD bekleniyor).")
    else:
        raise ValueError("Tarih geçerli bir değer olmalıdır.")
    if sonuc > date.today():
        raise ValueError("Gelecek tarih seçilemez.")
    return sonuc


def tipi_dogrula(tip: Any) -> str:
    """Tipi 'gelir' veya 'gider' olarak doğrular."""
    if not isinstance(tip, str) or tip.strip() == "":
        raise ValueError("Tip seçilmelidir.")
    tip_norm = tip.strip().lower()
    if tip_norm not in _TIPLER:
        raise ValueError("Tip 'gelir' veya 'gider' olmalıdır.")
    return tip_norm


def aciklamayi_dogrula(aciklama: Optional[str]) -> Optional[str]:
    """Açıklamayı trim eder; boşsa None, 200 karakterden uzunsa hata."""
    if aciklama is None:
        return None
    if not isinstance(aciklama, str):
        raise ValueError("Açıklama metin olmalıdır.")
    kirpilmis = aciklama.strip()
    if kirpilmis == "":
        return None
    if len(kirpilmis) > 200:
        raise ValueError("Açıklama en fazla 200 karakter olabilir.")
    return kirpilmis


def kategori_adini_dogrula(ad: Any) -> str:
    """Kategori adı trim sonrası 1-40 karakter arasında olmalıdır."""
    if not isinstance(ad, str):
        raise ValueError("Kategori adı metin olmalıdır.")
    kirpilmis = ad.strip()
    if kirpilmis == "":
        raise ValueError("Kategori adı boş olamaz.")
    if len(kirpilmis) > 40:
        raise ValueError("Kategori adı en fazla 40 karakter olabilir.")
    return kirpilmis


def ayi_dogrula(ay: Any) -> str:
    """Ay değerini 'YYYY-MM' formatında doğrular."""
    if not isinstance(ay, str) or not _AY_REGEX.match(ay):
        raise ValueError("Ay formatı 'YYYY-MM' olmalıdır (örn. 2026-04).")
    return ay
