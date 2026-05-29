import psycopg2
import pandas as pd
import streamlit as st

def ambil_data_transaksi():
    """
    Mengambil data transaksi asli dari PostgreSQL menggunakan 
    struktur sub-grup [postgres] dari secrets.toml.
    """
    try:
        # Memanggil dengan format: st.secrets["nama_grup"]["nama_variabel"]
        conn = psycopg2.connect(
            host=st.secrets["postgres"]["DB_HOST"],
            database=st.secrets["postgres"]["DB_NAME"],
            user=st.secrets["postgres"]["DB_USER"],
            password=st.secrets["postgres"]["DB_PASSWORD"],
            port=st.secrets["postgres"]["DB_PORT"]
        )
        
        query = "SELECT * FROM incoming_transactions ORDER BY transaction_id DESC;"
        
        df = pd.read_sql(query, conn)
        conn.close()
        return df
        
    except Exception as e:
        print(f"Error Koneksi Database: {str(e)}")
        return pd.DataFrame()