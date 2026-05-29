import requests
import json

def setup_gemini(api_key):
    """
    Mengembalikan API Key untuk digunakan pada jalur HTTP langsung.
    """
    return api_key

def analisa_pola_fraud(api_key, transaction_id, data_transaksi):
    """
    Mendeteksi fraud dengan mengirimkan data transaksi dinamis ke model gemini-2.5-flash.
    """
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    prompt = f"""
    Sistem Pakar Deteksi Kecurangan Finansial (Fraud AI Assistant).
    Tugas: Menganalisis data transaksi berikut dan memberikan rekomendasi singkat serta tegas untuk staf bank.

    [DATA TRANSAKSI MASUK]
    - ID Transaksi: {transaction_id}
    - ID Pelanggan: {data_transaksi.get('customer_id')}
    - Nominal Transaksi: Rp {data_transaksi.get('amount_original')}
    - Skor Risiko Fraud (Model ML): {data_transaksi.get('fraud_score')}%
    - Status Indikasi Fraud (0=Aman, 1=Fraud): {data_transaksi.get('is_fraud')}
    - Parameter Anomali (V1-V5): {data_transaksi.get('v1')}, {data_transaksi.get('v2')}, {data_transaksi.get('v3')}

    Berikan analisis singkat maksimal 3-4 kalimat berisi:
    1. Apakah transaksi ini mencurigakan atau aman?
    2. Apa alasan utamanya berdasarkan data di atas (misal: skor fraud tinggi atau nominal tidak wajar)?
    3. Tindakan apa yang harus segera diambil oleh staf (misal: Blokir sementara atau Loloskan)?
    """
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }
    
    headers = {'Content-Type': 'application/json'}
    
    try:
        respons = requests.post(url, headers=headers, data=json.dumps(payload))
        
        if respons.status_code == 200:
            data_respons = respons.json()
            teks_ai = data_respons['candidates'][0]['content']['parts'][0]['text']
            return teks_ai
        else:
            return f"Gagal mendapatkan analisis dari AI (Error {respons.status_code}): {respons.text}"
            
    except Exception as e:
        return f"Gagal menghubungkan sistem AI lewat jalur HTTP: {str(e)}"