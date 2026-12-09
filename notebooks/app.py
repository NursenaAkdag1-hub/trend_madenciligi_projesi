import os
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Product Hunt Trend ve Başarı Analizi",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Product Hunt Teknoloji Trendleri ve Göreceli Başarı Analizi (2021–2026)")
st.markdown(
    "Bu karar destek panosu, **BERTopic** konu modellemesi ile çıkarılan teknoloji kümelerinin "
    "yıllara göre hacmini ve yıllık oy enflasyonundan arındırılmış **göreceli başarı oranlarını** sunar."
)

# Web sunucusunda (Streamlit Cloud) ve yerelde dosya yolu hatasını önleyen dinamik dizin tanımı
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUNBURST_YOL = os.path.join(BASE_DIR, "sunburst_ozet_veri.csv")
HEATMAP_YOL = os.path.join(BASE_DIR, "heatmap_ozet_veri.csv")

if not os.path.exists(SUNBURST_YOL) or not os.path.exists(HEATMAP_YOL):
    st.error(f"Özet veri dosyaları bulunamadı. Aranan dizin: {BASE_DIR}")
    st.stop()

@st.cache_data
def veri_yukle():
    df_sun = pd.read_csv(SUNBURST_YOL)
    df_heat = pd.read_csv(HEATMAP_YOL)

    # Web ortamında boş (NaN) değer kaynaklı grafik çizim hatalarını önleme
    df_sun['Lansman_Yili'] = df_sun['Lansman_Yili'].astype(str).str.strip()
    df_sun['Teknoloji_Kumesi'] = df_sun['Teknoloji_Kumesi'].astype(str).str.strip()
    df_sun['Urun_Sayisi'] = pd.to_numeric(df_sun['Urun_Sayisi'], errors='coerce').fillna(0)
    df_sun['Ort_Goreceli_Basari'] = pd.to_numeric(df_sun['Ort_Goreceli_Basari'], errors='coerce').fillna(1.0)
    df_sun['Ort_Slogan_Uzunlugu'] = pd.to_numeric(df_sun['Ort_Slogan_Uzunlugu'], errors='coerce').fillna(0.0)
    df_sun = df_sun[df_sun['Urun_Sayisi'] > 0].copy()

    return df_sun, df_heat

@st.cache_data
def sunburst_olustur(df):
    fig = px.sunburst(
        df,
        path=['Teknoloji_Kumesi', 'Lansman_Yili'],
        values='Urun_Sayisi',
        color='Ort_Goreceli_Basari',
        color_continuous_scale='RdYlBu_r',
        range_color=[0.5, 3.0],
        custom_data=['Ort_Goreceli_Basari', 'Ort_Slogan_Uzunlugu']
    )
    fig.update_traces(
        textinfo='label+percent parent',
        insidetextorientation='auto',
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Ürün Hacmi: <b>%{value} ürün</b> (Küme Payı: %{percentParent:.1%})<br>"
            "Ort. Göreceli Başarı: <b>%{customdata[0]:.2f}x</b><br>"
            "Ort. Slogan Uzunluğu: <b>%{customdata[1]:.1f} kelime</b>"
            "<extra></extra>"
        )
    )
    # Renk skalasına anlamlı seviye etiketleri (Legend) ekleme
    fig.update_layout(
        height=620,
        coloraxis_colorbar=dict(
            title="<b>Göreceli Başarı<br>(Legend / Ölçek)</b>",
            tickvals=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
            ticktext=[
                "0.5x (Ort. Altı)",
                "1.0x (Platform Ort.)",
                "1.5x (Ort. Üstü)",
                "2.0x (Yüksek Başarı)",
                "2.5x (Çok Yüksek)",
                "3.0x+ (Zirve)"
            ],
            len=0.85
        ),
        margin=dict(t=20, l=10, r=10, b=20)
    )
    return fig

@st.cache_data
def heatmap_olustur(df_heat):
    gun_isimleri = {0: 'Pazartesi', 1: 'Salı', 2: 'Çarşamba', 3: 'Perşembe', 4: 'Cuma', 5: 'Cumartesi', 6: 'Pazar'}
    ay_isimleri = {1: 'Oca', 2: 'Şub', 3: 'Mar', 4: 'Nis', 5: 'May', 6: 'Haz', 7: 'Tem', 8: 'Ağu', 9: 'Eyl', 10: 'Eki', 11: 'Kas', 12: 'Ara'}

    heat_pivot = df_heat.pivot(index='launch_dayofweek', columns='launch_month', values='normalize_basari_orani')
    heat_pivot.index = [gun_isimleri[i] for i in heat_pivot.index]
    heat_pivot.columns = [ay_isimleri[c] for c in heat_pivot.columns]

    fig = px.imshow(
        heat_pivot,
        text_auto='.2f',
        aspect='auto',
        color_continuous_scale='YlGnBu',
        labels=dict(x="Lansman Ayı", y="Haftanın Günü", color="Göreceli Başarı")
    )
    fig.update_layout(
        height=500,
        coloraxis_colorbar=dict(
            title="<b>Başarı Lejandı</b>",
            ticksuffix="x"
        ),
        margin=dict(t=20, l=10, r=10, b=20)
    )
    return fig

df_sun, df_heat = veri_yukle()
tum_kumeler = sorted(df_sun['Teknoloji_Kumesi'].unique().tolist())
tum_yillar = sorted(df_sun['Lansman_Yili'].unique().tolist())

if "filtre_versiyon" not in st.session_state:
    st.session_state.filtre_versiyon = 0

st.sidebar.header("🎛️ Görselleştirme Filtreleri")
if st.sidebar.button("🔄 Tümünü Seç / Sıfırla", use_container_width=True):
    st.session_state.filtre_versiyon += 1
    st.rerun()

with st.sidebar.form("filtre_formu"):
    secilen_kumeler = st.multiselect(
        "Teknoloji Kümeleri:",
        options=tum_kumeler,
        default=tum_kumeler,
        key=f"kume_{st.session_state.filtre_versiyon}"
    )
    secilen_yillar = st.multiselect(
        "Lansman Yılları:",
        options=tum_yillar,
        default=tum_yillar,
        key=f"yil_{st.session_state.filtre_versiyon}"
    )
    st.form_submit_button("✅ Filtreyi Uygula", use_container_width=True)

filtrelenmis_sun = df_sun[
    (df_sun['Teknoloji_Kumesi'].isin(secilen_kumeler)) &
    (df_sun['Lansman_Yili'].isin(secilen_yillar))
].copy()

if filtrelenmis_sun.empty:
    st.warning("Lütfen en az bir teknoloji kümesi ve yıl seçip 'Filtreyi Uygula' butonuna basın.")
    st.stop()

col1, col2, col3 = st.columns(3)
en_iyi = filtrelenmis_sun.loc[filtrelenmis_sun['Ort_Goreceli_Basari'].idxmax()]
col1.metric("Seçili Örneklem Hacmi", f"{int(filtrelenmis_sun['Urun_Sayisi'].sum()):,} Ürün")
col2.metric("Ort. Göreceli Başarı", f"{filtrelenmis_sun['Ort_Goreceli_Basari'].mean():.2f}x", help="1.00x = İlgili yılın platform ortalaması")
col3.metric("Zirve Küme", f"{en_iyi['Teknoloji_Kumesi']} ({en_iyi['Lansman_Yili']})", f"{en_iyi['Ort_Goreceli_Basari']:.2f}x")

tab1, tab2, tab3 = st.tabs([
    "☀️ Hiyerarşik Sunburst Haritası",
    "🗓️ Lansman Zamanlaması Isı Haritası",
    "📋 Özet Veri Tablosu"
])

with tab1:
    st.subheader("Teknoloji Kümelerinin Yıllara Göre Hacim ve Göreceli Başarı Dağılımı")
    st.info(
        "**📌 Görsel Okuma Rehberi (Legend):**\n"
        "- **İç Halka:** BERTopic algoritmasıyla gruplanan ana teknoloji kümesini gösterir.\n"
        "- **Dış Halka:** İlgili kümedeki ürünlerin lansman yıllarını (`2021–2026`) gösterir.\n"
        "- **Dilim Genişliği (Alan):** Yayınlanan toplam ürün sayısını (hacmi) temsil eder.\n"
        "- **Renk Tonu:** Yıllık oy enflasyonundan arındırılmış başarıyı gösterir (**Mavi:** `<1.0x` ortalamanın altı, **Sarı/Beyaz:** `1.0x` yıl ortalaması, **Turuncu/Kırmızı:** `>1.5x` yüksek başarı)."
    )
    st.plotly_chart(sunburst_olustur(filtrelenmis_sun), use_container_width=True)

with tab2:
    st.subheader("Haftanın Günü ve Lansman Ayına Göre Göreceli Başarı Matrisi")
    st.info(
        "**📌 Görsel Okuma Rehberi (Legend):**\n"
        "- **Koyu Lacivert/Yeşil Hücreler (`>1.15x`):** Platform ortalamasının üzerinde yüksek etkileşim alan ideal lansman zamanlarını gösterir.\n"
        "- **Açık Sarı Hücreler (`<0.90x`):** Göreceli başarının ortalamanın altında kaldığı dönemleri ifade eder."
    )
    st.plotly_chart(heatmap_olustur(df_heat), use_container_width=True)

with tab3:
    st.subheader("Filtrelenmiş Küme ve Yıl Bazlı Metrikler")
    gosterim_df = filtrelenmis_sun.rename(columns={
        'Teknoloji_Kumesi': 'Teknoloji Kümesi',
        'Lansman_Yili': 'Lansman Yılı',
        'Urun_Sayisi': 'Ürün Sayısı',
        'Ort_Goreceli_Basari': 'Ort. Göreceli Başarı (x)',
        'Ort_Slogan_Uzunlugu': 'Ort. Slogan Uzunluğu (Kelime)'
    })
    st.dataframe(gosterim_df.sort_values(by='Ort. Göreceli Başarı (x)', ascending=False), use_container_width=True)
