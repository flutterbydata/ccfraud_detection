import streamlit as st
import pandas as pd
import plotly.express as px  
from database_config import ambil_data_transaksi
from chatbot_logic import analisa_pola_fraud

# ==============================================================================
# CONFIGURASI UTAMA DASHBOARD
# ==============================================================================
st.set_page_config(
    page_title="Credit Card Fraud Detection Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# ==============================================================================
# SIDEBAR: KENDALI & FITUR BAHASA (LANGUAGE SWITCHER)
# ==============================================================================
st.sidebar.markdown("### 🌐 Language / Bahasa")
bahasa = st.sidebar.selectbox(
    "Pilih Bahasa Dashboard:",
    ["Bahasa Indonesia ID", "English EN"]
)

st.sidebar.write("---")

# PERBAIKAN: Judul Kendali Dashboard dibungkus logika multi-bahasa dinamis
txt_sidebar_head = "### 🔄 Kendali Dashboard" if bahasa == "Bahasa Indonesia ID" else "### 🔄 Dashboard Control"
st.sidebar.markdown(txt_sidebar_head)

tombol_refresh = st.sidebar.button(
    "Perbarui Data & Grafik" if bahasa == "Bahasa Indonesia ID" else "Refresh Data & Charts", 
    help="Klik untuk menarik data segar dari PostgreSQL"
)

if tombol_refresh:
    st.rerun()

# ==============================================================================
# PENGATURAN TEKS MULTI-BAHASA OTOMATIS
# ==============================================================================
if bahasa == "Bahasa Indonesia ID":
    txt_judul = "🛡️ Dashboard Deteksi Fraud Kartu Kredit Real-Time"
    txt_subjudul = "Sistem Monitoring dan Analisis Anomali Transaksi Berbasis AI (Google Gemini)"
    txt_tabel = "📋 Tabel Transaksi Terkini"
    txt_err_db = "⚠️ Koneksi database berhasil, namun tidak ada data transaksi ditemukan di PostgreSQL."
    txt_bot_head = "🤖 Interogasi Asisten AI (Gemini)"
    txt_bot_sub = "Masukkan ID Transaksi dari tabel di atas untuk meminta AI menganalisis indikasi fraud secara mendalam."
    txt_bot_label = "Masukkan ID Transaksi:"
    txt_bot_placeholder = "Contoh: 9004 atau 1095"
    txt_bot_wait = "🔎 Menghubungkan ke API Google Gemini untuk menganalisis ID Transaksi"
    txt_bot_res = "### 📝 Hasil Analisis Pakar AI:"
    txt_bot_err = "❌ ID Transaksi tidak ditemukan di dalam database PostgreSQL."
    txt_graph_head = "📊 Analisis & Visualisasi Data Transaksi"
    txt_g1_title = "### **Perbandingan Transaksi Normal vs Fraud**"
    txt_g2_title = "### **Sebaran Tingkat Risiko (Fraud Score)**"
else:
    txt_judul = "🛡️ Credit Card Fraud Detection Real-Time Dashboard"
    txt_subjudul = "Transaction Anomaly Monitoring and Analysis System Powered by AI (Google Gemini)"
    txt_tabel = "📋 Latest Transaction Data Table"
    txt_err_db = "⚠️ Database connection successful, but no transaction data found in PostgreSQL."
    txt_bot_head = "🤖 AI Assistant Interrogation (Gemini)"
    txt_bot_sub = "Enter a Transaction ID from the table above to request a deep fraud analysis from the AI."
    txt_bot_label = "Enter Transaction ID:"
    txt_bot_placeholder = "Example: 9004 or 1095"
    txt_bot_wait = "🔎 Connecting to Google Gemini API to analyze Transaction ID"
    txt_bot_res = "### 📝 AI Expert Analysis Result:"
    txt_bot_err = "❌ Transaction ID not found in the PostgreSQL database."
    txt_graph_head = "📊 Transaction Data Analysis & Visualizations"
    txt_g1_title = "### **Normal vs Fraud Transactions Comparison**"
    txt_g2_title = "### **Risk Level Distribution (Fraud Score)**"


# --- MERENDER JUDUL UTAMA DASHBOARD ---
st.title(txt_judul)
st.markdown(txt_subjudul)
st.write("---")

# ==============================================================================
# BAGIAN 1: MENAMPILKAN TABEL DATA UTAMA DARI POSTGRESQL
# ==============================================================================
st.subheader(txt_tabel)

# Ambil data melalui fungsi database Anda
df = ambil_data_transaksi()

if df is not None and not df.empty:
    st.dataframe(df, use_container_width=True)
else:
    st.warning(txt_err_db)

st.write("---")

# ==============================================================================
# BAGIAN 2: FITUR INTEROGASI CHATBOT GEMINI AI
# ==============================================================================
st.subheader(txt_bot_head)
st.markdown(txt_bot_sub)

id_input = st.text_input(txt_bot_label, placeholder=txt_bot_placeholder)

if id_input:
    # Mengamankan pencarian ID baik di kolom bernama 'id' maupun 'transaction_id'
    kolom_id = 'transaction_id' if 'transaction_id' in df.columns else 'id'
    
    # Pencarian toleran spasi dan tipe data string/numeric
    transaksi_terpilih = df[df[kolom_id].astype(str).str.strip() == id_input.strip()]
    
    if not transaksi_terpilih.empty:
        detail_transaksi = transaksi_terpilih.iloc[0].to_dict()
        
        st.info(f"{txt_bot_wait}: **{id_input}**...")
        
        # PERBAIKAN UTAMA: Mengambil API Key dari secrets.toml dan melemparkan 3 parameter sesuai permintaan fungsi chatbot_logic.py
        api_key_gemini = st.secrets["GEMINI_API_KEY"]
        hasil_analisis = analisa_pola_fraud(api_key_gemini, id_input.strip(), detail_transaksi)
        
        st.markdown(txt_bot_res)
        st.write(hasil_analisis)
    else:
        st.error(f"{txt_bot_err} ('{id_input}')")

st.write("---")

# ==============================================================================
# BAGIAN 3: ANALISIS & VISUALISASI GRAFIK DINAMIS PLOTLY
# ==============================================================================
st.subheader(txt_graph_head)

if df is not None and not df.empty:
    kolom_grafik1, kolom_grafik2 = st.columns(2)
    
    # --- KOLOM 1: GRAFIK BATANG ---
    with kolom_grafik1:
        st.markdown(txt_g1_title)
        df_grafik = df.copy()
        
        lbl_fraud = '🚨 Fraud'
        lbl_normal = '✅ Normal'
        
        if 'is_fraud' in df_grafik.columns:
            df_grafik['Status'] = df_grafik['is_fraud'].map({1: lbl_fraud, 0: lbl_normal})
            counts = df_grafik['Status'].value_counts().reset_index()
            counts.columns = ['Status', 'Jumlah']
            
            fig_bar = px.bar(
                counts, x='Status', y='Jumlah', color='Status',
                color_discrete_map={lbl_fraud: '#FF4B4B', lbl_normal: '#00E676'},
                text='Jumlah',
                labels={'Jumlah': 'Total' if bahasa == "Bahasa Indonesia ID" else 'Count'}
            )
            fig_bar.update_traces(textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.caption("Kolom 'is_fraud' tidak ditemukan untuk grafik batang.")
        
    # --- KOLOM 2: GRAFIK LINGKARAN DONAT ---
    with kolom_grafik2:
        st.markdown(txt_g2_title)
        
        lbl_tinggi = 'Risiko Tinggi (>50)' if bahasa == "Bahasa Indonesia ID" else 'High Risk (>50)'
        lbl_rendah = 'Risiko Rendah (<=50)' if bahasa == "Bahasa Indonesia ID" else 'Low Risk (<=50)'
        
        if 'fraud_score' in df_grafik.columns:
            df_grafik['Kategori Risiko'] = df_grafik['fraud_score'].apply(
                lambda x: lbl_tinggi if x > 50 else lbl_rendah
            )
            risiko_counts = df_grafik['Kategori Risiko'].value_counts().reset_index()
            risiko_counts.columns = ['Kategori', 'Jumlah']
            
            fig_pie = px.pie(
                risiko_counts, values='Jumlah', names='Kategori', hole=0.4,
                color='Kategori',
                color_discrete_map={lbl_tinggi: '#D32F2F', lbl_rendah: '#1976D2'}
            )
            fig_pie.update_traces(textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.caption("Kolom 'fraud_score' tidak ditemukan untuk grafik donat.")
        
else:
    st.warning("⚠️ Data kosong.")