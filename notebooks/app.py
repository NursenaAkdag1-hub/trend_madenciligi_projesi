import os
import json
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Product Hunt Trend ve Başarı Endeksi",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Tantuni Endeksi Estetiği: Temiz Tipografi, Yatay Kontrol Şeridi ve Kart Izgarası CSS
st.markdown("""
<style>
    /* Sol kenar çubuğunu ve açma düğmesini tamamen gizle */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none !important;
    }
    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }
    .hero-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 65%, #1d4ed8 100%);
        padding: 1.75rem 2.1rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #e0f2fe;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.6rem;
        letter-spacing: 0.4px;
    }
    .hero-header h1 {
        color: #ffffff !important;
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
    }
    .hero-header p {
        color: #cbd5e1;
        font-size: 0.98rem;
        margin: 0;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 1rem 1.2rem;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0f172a;
    }
    .kontrol-etiket {
        font-size: 0.8rem;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.3rem;
    }
    .lejant-seridi {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 0.55rem 1rem;
        font-size: 0.86rem;
        color: #334155;
        margin-bottom: 0.8rem;
        display: flex;
        flex-wrap: wrap;
        gap: 1.1rem;
        align-items: center;
    }
    .soru-baslik {
        background-color: #f8fafc;
        border-left: 4px solid #2563eb;
        padding: 0.85rem 1.15rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        color: #1e293b;
        font-size: 0.96rem;
    }
    .tespit-karti {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        height: 100%;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
        margin-bottom: 0.9rem;
    }
    .tespit-baslik {
        font-size: 1.02rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.4rem;
    }
    .tespit-metin {
        font-size: 0.9rem;
        color: #475569;
        line-height: 1.5;
        margin: 0;
    }
</style>
""", unsafe_allow_html=True)

# 1. ÜST BAŞLIK ALANI
st.markdown("""
<div class="hero-header">
    <div class="hero-badge">VERİ MADENCİLİĞİ & GÖRSELLEŞTİRME ENDİKSİ (2021–2026)</div>
    <h1>📊 Product Hunt Teknoloji Trendleri ve Başarı Endeksi</h1>
    <p>320.969 ürün lansmanı üzerinden BERTopic tema analizi, Apriori etiket birliktelikleri, LightGBM + SHAP açıklanabilirlik ve DistilBERT karşılaştırması</p>
</div>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUNBURST_YOL = os.path.join(BASE_DIR, "sunburst_ozet_veri.csv")
HEATMAP_YOL = os.path.join(BASE_DIR, "heatmap_ozet_veri.csv")
APRIORI_YOL = os.path.join(BASE_DIR, "apriori_kurallar_ozet.csv")
SHAP_YOL = os.path.join(BASE_DIR, "lgbm_shap_ozet.csv")
MODEL_YOL = os.path.join(BASE_DIR, "model_karsilastirma_ozet.csv")
META_YOL = os.path.join(BASE_DIR, "arastirma_ozet_metrikler.json")

if not os.path.exists(SUNBURST_YOL) or not os.path.exists(HEATMAP_YOL):
    st.error(f"Temel özet veri dosyaları bulunamadı. Aranan dizin: {BASE_DIR}")
    st.stop()

@st.cache_data
def tum_verileri_yukle():
    df_sun = pd.read_csv(SUNBURST_YOL)
    df_heat = pd.read_csv(HEATMAP_YOL)

    df_sun['Lansman_Yili'] = df_sun['Lansman_Yili'].astype(str).str.strip()
    df_sun['Teknoloji_Kumesi'] = df_sun['Teknoloji_Kumesi'].astype(str).str.strip()
    df_sun['Urun_Sayisi'] = pd.to_numeric(df_sun['Urun_Sayisi'], errors='coerce').fillna(0)
    df_sun['Ort_Goreceli_Basari'] = pd.to_numeric(df_sun['Ort_Goreceli_Basari'], errors='coerce').fillna(1.0)
    df_sun['Ort_Slogan_Uzunlugu'] = pd.to_numeric(df_sun['Ort_Slogan_Uzunlugu'], errors='coerce').fillna(0.0)
    df_sun = df_sun[df_sun['Urun_Sayisi'] > 0].copy()

    df_apriori = pd.read_csv(APRIORI_YOL) if os.path.exists(APRIORI_YOL) else pd.DataFrame()
    df_shap = pd.read_csv(SHAP_YOL) if os.path.exists(SHAP_YOL) else pd.DataFrame()
    df_model = pd.read_csv(MODEL_YOL) if os.path.exists(MODEL_YOL) else pd.DataFrame()

    meta = {}
    if os.path.exists(META_YOL):
        with open(META_YOL, "r", encoding="utf-8") as f:
            meta = json.load(f)

    return df_sun, df_heat, df_apriori, df_shap, df_model, meta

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
            "Ürün Hacmi: <b>%{value} ürün</b> (Pay: %{percentParent:.1%})<br>"
            "Ort. Göreceli Başarı: <b>%{customdata[0]:.2f}x</b><br>"
            "Ort. Slogan Uzunluğu: <b>%{customdata[1]:.1f} kelime</b>"
            "<extra></extra>"
        )
    )
    fig.update_layout(
        height=560,
        coloraxis_colorbar=dict(
            title="<b>Başarı Ölçeği</b>",
            tickvals=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
            ticktext=["0.5x", "1.0x (Ort.)", "1.5x", "2.0x", "2.5x", "3.0x+"],
            len=0.82
        ),
        margin=dict(t=10, l=5, r=5, b=10)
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
        labels=dict(x="Lansman Ayı", y="Haftanın Günü", color="Başarı")
    )
    fig.update_layout(
        height=460,
        coloraxis_colorbar=dict(title="<b>Oran</b>", ticksuffix="x"),
        margin=dict(t=10, l=5, r=5, b=10)
    )
    return fig

df_sun, df_heat, df_apriori, df_shap, df_model, meta = tum_verileri_yukle()
tum_kumeler = sorted(df_sun['Teknoloji_Kumesi'].unique().tolist())
tum_yillar = sorted(df_sun['Lansman_Yili'].unique().tolist())

# 2. YATAY TEK SATIRLIK KONTROL ŞERİDİ (Tantuni Endeksi Tarzı)
with st.container(border=True):
    f_col1, f_col2, f_col3 = st.columns([1.45, 1.15, 1.1])

    with f_col1:
        st.markdown('<div class="kontrol-etiket">📅 Lansman Yılı</div>', unsafe_allow_html=True)
        yil_secenekleri = ["Tümü"] + tum_yillar
        secilen_yil = st.segmented_control(
            "Lansman Yılı Seçici",
            options=yil_secenekleri,
            default="Tümü",
            label_visibility="collapsed"
        )
        if not secilen_yil:
            secilen_yil = "Tümü"

    with f_col2:
        st.markdown('<div class="kontrol-etiket">🧩 Teknoloji Kümesi</div>', unsafe_allow_html=True)
        secilen_kume = st.selectbox(
            "Teknoloji Kümesi Seçici",
            options=["Tüm Teknoloji Kümeleri"] + tum_kumeler,
            index=0,
            label_visibility="collapsed"
        )

    with f_col3:
        st.markdown('<div class="kontrol-etiket">🎯 Başarı Eşiği Odağı</div>', unsafe_allow_html=True)
        secilen_odak = st.segmented_control(
            "Başarı Odağı",
            options=["Tümü", "Ort. Üstü (>1.0x)", "Yüksek (>1.5x)"],
            default="Tümü",
            label_visibility="collapsed"
        )
        if not secilen_odak:
            secilen_odak = "Tümü"

# Filtreleri Uygula
filtrelenmis_sun = df_sun.copy()
if secilen_yil != "Tümü":
    filtrelenmis_sun = filtrelenmis_sun[filtrelenmis_sun['Lansman_Yili'] == secilen_yil]
if secilen_kume != "Tüm Teknoloji Kümeleri":
    filtrelenmis_sun = filtrelenmis_sun[filtrelenmis_sun['Teknoloji_Kumesi'] == secilen_kume]
if secilen_odak == "Ort. Üstü (>1.0x)":
    filtrelenmis_sun = filtrelenmis_sun[filtrelenmis_sun['Ort_Goreceli_Basari'] > 1.0]
elif secilen_odak == "Yüksek (>1.5x)":
    filtrelenmis_sun = filtrelenmis_sun[filtrelenmis_sun['Ort_Goreceli_Basari'] > 1.5]

if filtrelenmis_sun.empty:
    st.warning("Seçili yıl ve başarı eşiği kesişiminde kayıt bulunamadı. Lütfen yukarıdaki şeritten 'Tümü' seçeneğine dönün.")
    st.stop()

# 3. VURUCU ÖZET GÖSTERGE KARTLARI (KPI Şeridi)
k1, k2, k3, k4 = st.columns(4)
en_iyi = filtrelenmis_sun.loc[filtrelenmis_sun['Ort_Goreceli_Basari'].idxmax()]
auc_yuzde = meta.get('lgbm_auc', 0.7609) * 100 if meta.get('lgbm_auc', 0.7609) <= 1.0 else meta.get('lgbm_auc', 76.09)

k1.metric(
    "İncelenen Örneklem",
    f"{int(filtrelenmis_sun['Urun_Sayisi'].sum()):,}",
    f"{filtrelenmis_sun['Teknoloji_Kumesi'].nunique()} aktif tema kümesi"
)
k2.metric(
    "Ort. Göreceli Başarı",
    f"{filtrelenmis_sun['Ort_Goreceli_Basari'].mean():.2f}x",
    "1.00x = Yıllık platform ortalaması"
)
k3.metric(
    "Zirve Performans Kümesi",
    f"{en_iyi['Teknoloji_Kumesi']}",
    f"↑ {en_iyi['Ort_Goreceli_Basari']:.2f}x ({en_iyi['Lansman_Yili']})"
)
k4.metric(
    "En Yüksek Model AUC",
    f"%{auc_yuzde:.1f}",
    "LightGBM (Metin + Zamanlama)"
)

st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

# 4. ARAŞTIRMA SORULARI SEKMELERİ
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Tematik Trendler & Etiketler",
    "2️⃣ Başarı & Zamanlama Öngörüsü",
    "3️⃣ DistilBERT vs. LightGBM",
    "💡 Öne Çıkan Tespitler & Veri"
])

# ==============================================================================
# SEKME 1: ARAŞTIRMA SORUSU 1
# ==============================================================================
with tab1:
    st.markdown("""
    <div class="soru-baslik">
        <b>Araştırma Sorusu 1:</b> Yeni teknoloji ürünlerinin açıklama metinleri ve etiketleri hangi tematik trendlerde kümelenmektedir?
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="lejant-seridi">
        <b>Renk Anahtarı (Göreceli Başarı):</b>
        <span>🔵 <b>&lt;1.0x:</b> Ortalamanın altı</span>
        <span>🟡 <b>1.0x:</b> Platform ortalaması</span>
        <span>🟠 <b>1.5x+:</b> Yüksek başarı</span>
        <span>🔴 <b>2.5x+:</b> Zirve etkileşim</span>
    </div>
    """, unsafe_allow_html=True)

    c_sol, c_sag = st.columns([1.35, 1])

    with c_sol:
        st.subheader("☀️ BERTopic Teknoloji Kümeleri ve Yıllık Dağılım")
        st.plotly_chart(sunburst_olustur(filtrelenmis_sun), use_container_width=True)

    with c_sag:
        st.subheader("🔗 Apriori Etiket Birliktelik Kuralları")
        if not df_apriori.empty:
            df_apriori["Kural"] = df_apriori["Oncul_Etiket"] + " ➔ " + df_apriori["Ardil_Etiket"]
            fig_apr = px.bar(
                df_apriori.head(10).sort_values("Ilgi_Artisi_Lift", ascending=True),
                x="Ilgi_Artisi_Lift",
                y="Kural",
                orientation="h",
                color="Guven_Confidence",
                color_continuous_scale="Blues",
                text_auto=".2f",
                labels={
                    "Ilgi_Artisi_Lift": "İlgi Artışı (Lift Katsayısı)",
                    "Kural": "",
                    "Guven_Confidence": "Güven"
                }
            )
            fig_apr.update_layout(height=500, margin=dict(t=10, l=5, r=5, b=10))
            st.plotly_chart(fig_apr, use_container_width=True)
        else:
            st.info("Apriori özet dosyası bulunamadı.")

# ==============================================================================
# SEKME 2: ARAŞTIRMA SORUSU 2
# ==============================================================================
with tab2:
    st.markdown("""
    <div class="soru-baslik">
        <b>Araştırma Sorusu 2:</b> Bir ürünün lansman günü öne çıkma / üst sırada yer alma olasılığı metin ve zamanlama öznitelikleriyle öngörülebilir mi?
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="lejant-seridi">
        <b>Zamanlama Eşiği:</b>
        <span>🟩 <b>&gt;1.15x (Koyu Lacivert/Yeşil):</b> İdeal lansman penceresi</span>
        <span>🟨 <b>&lt;0.90x (Açık Sarı):</b> Düşük etkileşim dönemi</span>
        <span>|</span>
        <span><b>SHAP:</b> Model kararını en çok etkileyen metin ve yapısal faktörler</span>
    </div>
    """, unsafe_allow_html=True)

    col_h, col_s = st.columns([1.15, 1])

    with col_h:
        st.subheader("🗓️ Lansman Zamanlaması Başarı Matrisi")
        st.plotly_chart(heatmap_olustur(df_heat), use_container_width=True)

    with col_s:
        st.subheader("🧠 LightGBM + SHAP Öznitelik Etki Sıralaması")
        if not df_shap.empty:
            fig_shap = px.bar(
                df_shap.head(10).sort_values("Ortalama_SHAP_Etkisi", ascending=True),
                x="Ortalama_SHAP_Etkisi",
                y="Oznitelik",
                orientation="h",
                color="Ortalama_SHAP_Etkisi",
                color_continuous_scale="Tealgrn",
                text_auto=".3f",
                labels={
                    "Ortalama_SHAP_Etkisi": "Ortalama Mutlak SHAP Etkisi",
                    "Oznitelik": ""
                }
            )
            fig_shap.update_layout(height=460, showlegend=False, coloraxis_showscale=False, margin=dict(t=10, l=5, r=5, b=10))
            st.plotly_chart(fig_shap, use_container_width=True)
        else:
            st.info("SHAP özet dosyası bulunamadı.")

# ==============================================================================
# SEKME 3: ARAŞTIRMA SORUSU 3
# ==============================================================================
with tab3:
    st.markdown("""
    <div class="soru-baslik">
        <b>Araştırma Sorusu 3:</b> Başarı tahmininde transformer tabanlı dil modeli (DistilBERT), klasik temel modele (LightGBM) üstünlük sağlar mı?
    </div>
    """, unsafe_allow_html=True)

    if not df_model.empty:
        c_m1, c_m2 = st.columns([1.25, 1])
        metrik_sutunlar = [c for c in df_model.columns if c != "Model"]

        with c_m1:
            st.subheader("⚖️ Model Performans Karşılaştırması (%)")
            df_uzun = df_model.melt(
                id_vars="Model",
                value_vars=metrik_sutunlar,
                var_name="Metrik",
                value_name="Yüzde"
            )
            fig_mod = px.bar(
                df_uzun,
                x="Metrik",
                y="Yüzde",
                color="Model",
                barmode="group",
                text="Yüzde",
                color_discrete_sequence=["#1d4ed8", "#0d9488"]
            )
            fig_mod.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig_mod.update_layout(
                height=440,
                yaxis_range=[0, 100],
                yaxis_title="Başarı Oranı (%)",
                legend=dict(orientation="h", y=-0.22),
                margin=dict(t=25, l=5, r=5, b=10)
            )
            st.plotly_chart(fig_mod, use_container_width=True)

        with c_m2:
            st.subheader("📊 Sayısal Karşılaştırma Tablosu")
            format_dict = {col: "%{:.1f}" for col in metrik_sutunlar}
            st.dataframe(df_model.style.format(format_dict), use_container_width=True, hide_index=True)

            st.markdown("""
            <div class="tespit-karti" style="margin-top: 1rem; border-left: 4px solid #0d9488;">
                <div class="tespit-baslik">🤖 Hibrit Veri Üstünlüğü</div>
                <p class="tespit-metin">
                    Yalnızca metin okuyan <b>DistilBERT (%74.1 ROC-AUC)</b> güçlü bir anlamsal ayrım yakalasa da,
                    metnin yanına <b>zamanlama ve yapısal uzunluk özelliklerini</b> ekleyen <b>LightGBM (%76.1 ROC-AUC)</b>
                    daha yüksek genel ayırt edicilik sağlamıştır.
                </p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Model karşılaştırma tablosu bulunamadı.")

# ==============================================================================
# SEKME 4: ÖNE ÇIKAN TESPİTLER (6'LI KART IZGARASI) & VERİ İNDİRME
# ==============================================================================
with tab4:
    st.subheader("💡 Araştırmadan Çıkan 6 Temel Bulgu")

    r1_c1, r1_c2 = st.columns(2)
    with r1_c1:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">🏷️ 1. Açık Kaynak ve GitHub Ekosistemi Lider</div>
            <p class="tespit-metin">Apriori birliktelik analizinde <b>open-source ➔ github</b> etiketi <b>8.41x Lift</b> ve %74.0 güven oranıyla en güçlü tematik eşleşme olarak öne çıkmıştır.</p>
        </div>
        """, unsafe_allow_html=True)
    with r1_c2:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">📈 2. Pazarlama ve SEO Birlikteliği</div>
            <p class="tespit-metin">Büyüme odaklı yazılım araçlarında <b>seo ➔ marketing</b> etiket çifti <b>4.13x Lift</b> değeriyle ikinci en güçlü ürün konumlandırma kümesini oluşturmuştur.</p>
        </div>
        """, unsafe_allow_html=True)

    r2_c1, r2_c2 = st.columns(2)
    with r2_c1:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">📝 3. Detaylı Açıklama Öne Çıkmayı Tetikliyor</div>
            <p class="tespit-metin">SHAP analizine göre ürünün editörlerce öne çıkarılmasını en güçlü etkileyen faktör <b>Açıklama Kelime Sayısı (0.516)</b> ve zengin içerik sunumudur.</p>
        </div>
        """, unsafe_allow_html=True)
    with r2_c2:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">🆓 4. "Free" (Ücretsiz) Vurgusu Etkileşimi Artırıyor</div>
            <p class="tespit-metin">Tanıtım metninde ücretsiz erişim veya freemium modelini vurgulayan <b>'free'</b> kelimesi, üst sıraya çıkma olasılığını pozitif yönde artırmaktadır.</p>
        </div>
        """, unsafe_allow_html=True)

    r3_c1, r3_c2 = st.columns(2)
    with r3_c1:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">⏱️ 5. Hafta İçi Lansman Zamanlaması Kritik</div>
            <p class="tespit-metin">Zamanlama ısı haritası, hafta sonu lansmanlarında etkileşimin belirgin şekilde düştüğünü, hafta içi dönemlerde ise platform ortalamasının aşıldığını göstermektedir.</p>
        </div>
        """, unsafe_allow_html=True)
    with r3_c2:
        st.markdown("""
        <div class="tespit-karti">
            <div class="tespit-baslik">⚖️ 6. Hibrit LightGBM (%76.1) vs. DistilBERT (%74.1)</div>
            <p class="tespit-metin">Metin ve zamanlama verilerini birlikte işleyen LightGBM modeli, yalnızca metin tabanlı çalışan ince ayarlı DistilBERT modeline kıyasla +2.0 puan daha yüksek ROC-AUC skoru üretmiştir.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 📥 Filtrelenmiş Özet Tabloyu Dışa Aktar")
    gosterim_df = filtrelenmis_sun.rename(columns={
        'Teknoloji_Kumesi': 'Teknoloji Kümesi',
        'Lansman_Yili': 'Lansman Yılı',
        'Urun_Sayisi': 'Ürün Sayısı',
        'Ort_Goreceli_Basari': 'Ort. Göreceli Başarı (x)',
        'Ort_Slogan_Uzunlugu': 'Ort. Slogan Uzunluğu (Kelime)'
    }).sort_values(by='Ort. Göreceli Başarı (x)', ascending=False)

    csv_veri = gosterim_df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="⬇️ Filtrelenmiş Trend Verisini CSV Olarak İndir",
        data=csv_veri,
        file_name="product_hunt_trend_endeksi.csv",
        mime="text/csv"
    )
    st.dataframe(gosterim_df, use_container_width=True, hide_index=True)
