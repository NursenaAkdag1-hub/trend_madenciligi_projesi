# 📊 Product Hunt Teknoloji Trendleri ve Göreceli Başarı Analizi (2021–2026)

🌐 **Canlı Etkileşimli Karar Destek Panosu:** [Uygulamayı Tarayıcıda Aç](https://trendmadenciligiprojesi-nha.streamlit.app/)

Bu proje, **2021–2026** yılları arasında Product Hunt platformunda yayınlanan teknoloji ürünlerinin lansman verilerini inceleyerek yükselen teknoloji kümelerini, zamanlama dinamiklerini ve ürün başarısını etkileyen temel faktörleri ortaya koymayı amaçlar.

---

## 🎯 Projenin Amacı ve Metodoloji

Platformdaki toplam kullanıcı ve oy sayısının yıllar içinde değişmesi, farklı yıllardaki ürünlerin doğrudan ham oy sayılarıyla kıyaslanmasını yanıltıcı hale getirmektedir. Bu sorunu çözmek için projede şu adımlar uygulanmıştır:

* **Yıllık Oy Enflasyonu Normalizasyonu:** Her ürünün aldığı oy sayısı, yayınlandığı yılın platform ortalamasına oranlanarak **Göreceli Başarı Oranı** (`1.00x = Yıl Ortalaması`) hesaplanmıştır.
* **Doğal Dil İşleme ve Konu Modellemesi (BERTopic):** Ürün açıklamaları ve sloganları (tagline) üzerinde metin ön işleme uygulanmış; anlamsal olarak benzer ürünler **BERTopic** algoritması ile ana teknoloji kümelerine ayrılmıştır.
* **Etkileşimli Görselleştirme ve Lejant (Legend) Tasarımı:** Hiyerarşik **Sunburst** ve **Lansman Zamanlaması Isı Haritası** grafikleri; kategori/yıl filtreleri, dinamik KPI kartları ve seviye etiketli okuma rehberleriyle web ortamına aktarılmıştır.

---

## 🛠️ Kullanılan Teknolojiler

* **Veri İşleme ve Analiz:** Python, `pandas`, `numpy`
* **Doğal Dil İşleme (NLP):** `BERTopic`, Sentence-Transformers
* **Görselleştirme ve Canlı Web Arayüzü:** `Plotly`, `Streamlit Community Cloud`
* **Geliştirme ve Sürüm Kontrolü:** Jupyter Notebook, Git & GitHub Desktop

---

## 📁 Proje Klasör Yapısı

* `notebooks/` — Keşifsel veri analizi (EDA), normalizasyon hesaplamaları, BERTopic modelleme defterleri (`.ipynb`), Streamlit arayüz betiği (`app.py`) ve özet veri tabloları (`.csv`).
* `data/raw/` — Ham veri setleri *(GitHub 100 MB dosya boyutu sınırı nedeniyle `.gitignore` ile hariç tutulmuştur)*.
* `requirements.txt` — Bulut sunucusu bağımlılık listesi.
* `README.md` — Proje dokümantasyonu ve canlı uygulama bağlantısı.

---

## 🗺️ Geliştirme Yol Haritası

* [x] Veri temizleme, eksik değer yönetimi ve yıllık göreceli başarı metriğinin oluşturulması
* [x] BERTopic ile teknoloji kümelerinin çıkarılması ve konu etiketleme
* [x] Proje dokümantasyonunun (`README.md`) oluşturulması
* [x] Etkileşimli Streamlit görselleştirme arayüzünün (`app.py`), grafik lejandlarının ve özet veri tablolarının canlı web ortamında yayınlanması
* [ ] Makine öğrenmesi tahmin modeli ve SHAP açıklanabilirlik analizinin entegrasyonu
