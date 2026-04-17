# Cüzdanım

Kişisel gelir ve giderlerinizi tek ekrandan takip etmenizi sağlayan, Streamlit ve SQLite ile yazılmış hafif bir finans paneli.

---

## İçindekiler

- [Özellikler](#özellikler)
- [Ekran Görüntüleri](#ekran-görüntüleri)
- [Gereksinimler](#gereksinimler)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Demo Verisi Üretme](#demo-verisi-üretme)
- [Dosya Yapısı](#dosya-yapısı)
- [Veri Modeli](#veri-modeli)
- [Testler](#testler)
- [Teknoloji Yığını](#teknoloji-yığını)
- [Lisans](#lisans)
- [Yazar](#yazar)

---

## Özellikler

### Temel Özellikler (MVP)

1. **İşlem Ekleme Formu** — Tarih, tutar, tip (gelir/gider), kategori ve isteğe bağlı açıklama ile yeni işlem kaydı. Form doğrulaması aktif: tutar sıfırdan büyük olmalı, tarih gelecekte olamaz, kategori zorunludur.
2. **İşlem Listeleme** — Tüm işlemler tablo halinde; tarih aralığı, tip, kategori ve açıklama araması ile filtreleme; tarihe göre sıralama.
3. **İşlem Düzenleme ve Silme** — Tablodan ID seçilerek düzenleme veya silme; silme öncesi iki aşamalı onay (onay kutusu + düğme).
4. **Kategori Yönetimi** — Önceden tanımlı 11 kategori (Maaş, Ek Gelir, Market, Kira, Faturalar, Ulaşım, Yemek, Eğlence, Sağlık, Eğitim, Diğer). Kullanıcı yeni kategori ekleyebilir, mevcut kategorilerin adını ve rengini düzenleyebilir, içinde işlem olmayan kategorileri silebilir. Kullanımdaki kategori silinmeye çalışılırsa Türkçe uyarı gösterilir.
5. **Dashboard** — Ana sayfada seçili ayın toplam gelir, toplam gider ve net bakiye KPI kartları; son 5 işlem özeti.
6. **Kategori Dağılım Grafiği** — Seçili ay için gider kategorilerinin Plotly ile pasta grafiği; kategori renkleri veritabanından gelir.
7. **Aylık Trend Grafiği** — Son 12 ayın gelir-gider karşılaştırmasını gösteren çubuk grafiği.
8. **SQLite Kalıcılığı** — Tüm veriler proje kökündeki `cuzdanim.db` dosyasında saklanır; uygulama kapatılıp açılsa da veri korunur. İlk açılışta şema ve seed kategoriler otomatik yüklenir.

### Ek Özellikler (Stretch)

9. **Aylık Bütçe Limiti** — Kategori başına ay bazlı limit belirleme, mevcut harcama ile karşılaştırma ve limit aşımında kırmızı uyarı.
10. **Açıklama Arama Kutusu** — İşlemler sayfasında açıklama alanı üzerinde serbest metin araması.
11. **Kümülatif Bakiye Grafiği** — Son bir yıllık zaman ekseninde toplam bakiyenin gün gün değişimi (çizgi grafiği).
12. **Türkçe Para Formatı** — Tüm tutarlar `1.234,56 ₺` biçiminde; binlik nokta, ondalık virgül, Türk Lirası simgesi.

Not: CSV içe/dışa aktarım ve tema değiştirme Stretch kapsamında değerlendirilmiş; Streamlit'in yerleşik tema menüsü mevcut olduğu için özel tema düğmesi eklenmemiştir. CSV özellikleri için altyapı hazırdır, ileride kolayca genişletilebilir.

---

## Ekran Görüntüleri

> Not: Demo ekran görüntüleri teslim öncesi `assets/ekran-goruntuleri/` klasörüne eklenecektir.

![Dashboard](assets/ekran-goruntuleri/dashboard.png)

![Islem Listesi](assets/ekran-goruntuleri/islem-listesi.png)

![Raporlar](assets/ekran-goruntuleri/raporlar.png)

---

## Gereksinimler

- **Python:** 3.11 veya üzeri (3.11, 3.12, 3.13 ile test edilmiştir)
- **İşletim Sistemi:** Windows 10/11, macOS veya Linux
- **Disk:** ~50 MB (sanal ortam ve bağımlılıklar dahil)
- **İnternet:** Yalnızca ilk kurulumda `pip install` için gereklidir; uygulama çevrimdışı çalışır.

---

## Kurulum

Projeyi çalıştırmak için aşağıdaki adımları sırasıyla uygulayın:

```bash
# 1. Proje klasörüne gidin
cd python-bitirme-projesi

# 2. Sanal ortam oluşturun
python -m venv .venv

# 3. Sanal ortamı etkinleştirin
# Windows (PowerShell / CMD):
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 4. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 5. Uygulamayı başlatın
streamlit run app.py
```

Tarayıcınız otomatik olarak `http://localhost:8501` adresini açacaktır. İlk açılışta proje kökünde `cuzdanim.db` dosyası oluşturulur ve 11 varsayılan kategori yüklenir.

---

## Kullanım

Sol menüden aşağıdaki sayfalara ulaşabilirsiniz:

- **Ana Sayfa (Dashboard):** Seçili ayın gelir, gider ve net bakiye özetini KPI kartlarında gösterir; altında son 5 işlem listelenir. Ay seçici ile son 12 ay arasında geçiş yapılır.
- **İşlem Ekle:** Gelir veya gider tipini seçtikten sonra tarih, tutar, kategori ve açıklama girilerek yeni işlem kaydı oluşturulur. Tüm form alanları Türkçe validasyon mesajları ile kontrol edilir.
- **İşlemler:** Tüm işlemler filtrelenebilir tabloda listelenir (tarih aralığı, tip, kategori, açıklama araması). Satır seçilerek düzenleme veya silme panelleri açılır.
- **Kategoriler:** Gelir ve gider kategorileri için ayrı sekmelerde CRUD arayüzü. Kullanımdaki kategori silinmeye çalışılırsa Türkçe uyarı gösterilir.
- **Raporlar:** Pasta grafiği (kategori dağılımı), çubuk grafik (aylık trend) ve çizgi grafik (kümülatif bakiye) ile görsel analiz.
- **Bütçe:** Kategori başına ay bazlı limit belirleme ve aşım uyarıları.

---

## Demo Verisi Üretme

Demo sırasında boş ekran görmemek için `scripts/seed_demo.py` scripti 50-100 arası rastgele işlem üretir:

```bash
# Varsayılan 75 işlem üret (mevcut veriye ekler)
python -m scripts.seed_demo

# Belirli sayıda işlem üret
python -m scripts.seed_demo --adet 100

# Önce mevcut işlemleri temizle, sonra yeniden seed et
python -m scripts.seed_demo --temizle

# Tekrarlanabilir sonuç için random seed belirle
python -m scripts.seed_demo --tohum 42
```

Kategoriler korunur, yalnızca işlem ve bütçe kayıtları etkilenir.

---

## Dosya Yapısı

```
python-bitirme-projesi/
├── app.py                        # Streamlit giriş noktası (sayfa yönlendirme)
├── README.md                     # Bu dosya
├── requirements.txt              # Bağımlılık listesi
├── .gitignore
├── cuzdanim.db                   # Çalışma zamanında oluşur (git'e dahil değil)
│
├── src/
│   ├── __init__.py
│   ├── database.py               # Şema, seed, SQLite bağlantı yönetimi
│   ├── models.py                 # Kategori, Islem, Butce dataclass'ları
│   ├── repository.py             # CRUD fonksiyonları
│   ├── validators.py             # Form doğrulama kuralları
│   ├── analytics.py              # Toplam, dağılım, trend hesaplamaları
│   └── utils.py                  # Para ve tarih formatlama yardımcıları
│
├── views/
│   ├── __init__.py
│   ├── dashboard.py              # Ana sayfa (KPI + son işlemler)
│   ├── islem_ekle.py             # İşlem ekleme formu
│   ├── islem_listesi.py          # Tablo + filtre + düzenle/sil
│   ├── kategoriler.py            # Kategori CRUD
│   ├── raporlar.py               # Grafikler
│   └── butce.py                  # Bütçe limitleri
│
├── tests/
│   ├── __init__.py
│   ├── test_validators.py
│   ├── test_repository.py
│   ├── test_analytics.py
│   └── test_edge_cases.py        # PM sınır durum matrisinin otomatik hali
│
├── scripts/
│   ├── __init__.py
│   └── seed_demo.py              # Demo verisi üretme scripti
│
└── assets/
    └── ekran-goruntuleri/        # README için görseller
```

---

## Veri Modeli

SQLite veritabanında üç tablo bulunur:

- **`kategoriler`** — `id`, `ad` (benzersiz), `tip` (`gelir` / `gider`), `renk` (HEX), `olusturma_tarihi`.
- **`islemler`** — `id`, `tarih` (ISO-8601), `tutar` (REAL, pozitif), `tip`, `kategori_id` (FK), `aciklama`, `olusturma_tarihi`.
- **`butceler`** — `id`, `kategori_id` (FK), `ay` (`YYYY-MM`), `limit_tutar`; `(kategori_id, ay)` çifti benzersizdir (UPSERT davranışı).

Foreign key kontrolleri her bağlantıda `PRAGMA foreign_keys = ON` ile etkinleştirilir. Listeleme ve filtreleme performansı için `islemler` tablosunda tarih, kategori ve tip sütunlarında indeksler bulunur.

---

## Testler

Projede `pytest` ile 55 birim testi mevcuttur (validators, repository, analytics ve PM sınır durum matrisi).

```bash
python -m pytest tests/ -v
```

Beklenen çıktı:

```
============================= 55 passed in ~8s ==============================
```

Test kapsamı:

- `tests/test_validators.py` — 21 test (tutar, tarih, açıklama, kategori adı, ay formatı)
- `tests/test_repository.py` — 10 test (kategori CRUD, işlem CRUD, `KategoriKullanimdaError`)
- `tests/test_analytics.py` — 7 test (aylık özet, kategori dağılımı, trend, kümülatif bakiye, son işlemler)
- `tests/test_edge_cases.py` — 17 test (sıfır/negatif/NaN tutar, gelecek tarih, 201 karakter açıklama, 41 karakter kategori adı, 13. ay, 500 işlem performansı, kalıcılık, DB silinip yeniden oluşturulması)

---

## Teknoloji Yığını

- **Python** 3.11+
- **Streamlit** >= 1.32 — Web arayüzü
- **Pandas** >= 2.1 — Veri manipülasyonu
- **Plotly** >= 5.18 — Grafikler (pasta, çubuk, çizgi)
- **SQLite 3** — Yerel veritabanı (Python standart kütüphane `sqlite3`)
- **pytest** >= 7 — Birim testleri
- **black** — Kod formatlaması

Harici API bağımlılığı yoktur; uygulama tamamen çevrimdışı çalışır.

---

## Lisans

Bu proje Arı Bilgi Python Eğitimi Bitirme Projesi olarak hazırlanmıştır. Eğitim amaçlı serbestçe incelenebilir ve çalıştırılabilir.

---

## Yazar

**Ece Demir** — Arı Bilgi Python Eğitimi, 2026.

İletişim: `ecedemir17@gmail.com`
