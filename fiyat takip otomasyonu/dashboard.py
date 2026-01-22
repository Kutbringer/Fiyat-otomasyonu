import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# Veritabanı Dosya Adı
DB_NAME = "generators.db"

def load_data():
    conn = sqlite3.connect(DB_NAME)
    # Veritabanındaki gerçek tablo yapısını kontrol ederek çekiyoruz
    query = """
    SELECT 
        g.title as 'Ürün Adı',
        g.url as 'Link',
        g.kva_normalized as 'kVA',
        ph.price_value as 'Fiyat',
        ph.currency as 'Para Birimi',
        ph.check_date as 'Tarih'
    FROM generators g
    JOIN price_history ph ON g.id = ph.generator_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# Arayüz Ayarları
st.set_page_config(page_title="Jeneratör Analiz Paneli", layout="wide", page_icon="⚡")
st.title("⚡ Jeneratör Fiyat Takip Paneli (Machineryline)")

try:
    df = load_data()
    
    if df.empty:
        st.warning("Veritabanı bağlantısı başarılı ancak tablo boş. Lütfen db_manager.py'yi çalıştırdığınızdan emin olun.")
    else:
        # Filtreler (Sol Panel)
        st.sidebar.header("🔍 Filtreler")
        currencies = df['Para Birimi'].unique()
        selected_curr = st.sidebar.selectbox("Para Birimi", currencies)
        
        df_f = df[df['Para Birimi'] == selected_curr]
        
        # Metrikler
        c1, c2, c3 = st.columns(3)
        c1.metric("Toplam İlan", f"{len(df_f)} Adet")
        c2.metric("Ortalama Fiyat", f"{df_f['Fiyat'].mean():,.0f} {selected_curr}")
        c3.metric("En Ucuz", f"{df_f['Fiyat'].min():,.0f} {selected_curr}")

        # Grafik
        st.subheader(f"📈 Fiyat vs Güç (kVA) Dağılımı ({selected_curr})")
        fig = px.scatter(df_f, x="kVA", y="Fiyat", hover_data=["Ürün Adı"], color="kVA", size="Fiyat")
        st.plotly_chart(fig, use_container_width=True)

        # Tablo
        st.subheader("📋 Tüm İlanlar")
        st.data_editor(
            df_f[['Ürün Adı', 'kVA', 'Fiyat', 'Para Birimi', 'Link']],
            column_config={"Link": st.column_config.LinkColumn("İlan Linki")},
            hide_index=True, use_container_width=True
        )

except Exception as e:
    st.error(f"Bir hata oluştu: {e}")