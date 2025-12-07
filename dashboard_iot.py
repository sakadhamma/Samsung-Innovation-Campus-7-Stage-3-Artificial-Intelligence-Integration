import streamlit as st
import pandas as pd
import joblib
import serial
import time

# --- KONFIGURASI ---
SERIAL_PORT = 'COM5'
BAUD_RATE = 115200
MODEL_PATH = 'model_klasifikasi_sic.pkl'

# --- LOAD MODEL AI ---
try:
    model = joblib.load(MODEL_PATH)
except FileNotFoundError:
    st.error(f"File model '{MODEL_PATH}' tidak ditemukan. Pastikan sudah didownload dari Colab!")
    st.stop()

# --- SETUP TAMPILAN DASHBOARD ---
st.set_page_config(page_title="Dashboard AI IoT SIC Batch 7", layout="wide")

st.title("🤖 Monitoring & Prediksi AI Real-time")
st.write("Sistem mendeteksi kondisi lingkungan berdasarkan Sensor + Machine Learning.")

# Membuat kolom untuk metrik (tampilan angka besar)
col1, col2, col3, col4 = st.columns(4)
metric_suhu = col1.empty()
metric_hum = col2.empty()
metric_cahaya = col3.empty()
metric_prediksi = col4.empty()

# Grafik Historis (Placeholder)
st.subheader("Grafik Live Data")
chart_placeholder = st.empty()
data_history = []

# Tombol Start/Stop
run = st.checkbox('Mulai Monitoring Serial', value=True)

# --- FUNGSI UTAMA ---
if run:
    try:
        # Buka koneksi serial (Hanya sekali)
        if 'ser' not in st.session_state:
            st.session_state.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
            time.sleep(2) # Tunggu stabil
            st.toast(f"Terhubung ke {SERIAL_PORT}!", icon="✅")

        ser = st.session_state.ser
        
        # Loop pembacaan data (Streamlit akan me-rerun script ini secara parsial)
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                
                if line:
                    data_split = line.split(',')
                    # Kita butuh 3 fitur input: Suhu, Kelembaban, Cahaya
                    # (Label dari Arduino tidak kita pakai, karena kita mau AI yang mikir)
                    
                    if len(data_split) >= 3:
                        try:
                            # Parsing data
                            suhu = float(data_split[0])
                            hum = float(data_split[1])
                            cahaya = float(data_split[2])
                            
                            # --- PREDIKSI AI ---
                            # Masukkan data ke format DataFrame (sesuai saat training di Colab)
                            input_data = pd.DataFrame([[suhu, hum, cahaya]], 
                                                    columns=['Suhu', 'Kelembaban', 'Cahaya'])
                            
                            prediksi_label = model.predict(input_data)[0]
                            
                            # --- UPDATE DASHBOARD ---
                            metric_suhu.metric("Suhu", f"{suhu} °C")
                            metric_hum.metric("Kelembaban", f"{hum} %")
                            metric_cahaya.metric("Cahaya", f"{cahaya}")
                            
                            # Warna indikator prediksi
                            if prediksi_label == "Kritis":
                                metric_prediksi.error(f"Status: {prediksi_label}")
                            elif prediksi_label == "Waspada":
                                metric_prediksi.warning(f"Status: {prediksi_label}")
                            else:
                                metric_prediksi.success(f"Status: {prediksi_label}")

                            # Update Grafik
                            data_history.append({"Waktu": time.strftime("%H:%M:%S"), "Suhu": suhu, "Cahaya": cahaya})
                            if len(data_history) > 20: data_history.pop(0) # Batasi 20 data terakhir
                            df_chart = pd.DataFrame(data_history)
                            chart_placeholder.line_chart(df_chart.set_index("Waktu")[['Suhu', 'Cahaya']])
                            
                            # Jeda sedikit biar tidak lag
                            time.sleep(0.5)
                            
                        except ValueError:
                            pass # Abaikan data error parsing
                            
    except serial.SerialException:
        st.error(f"Gagal membuka port {SERIAL_PORT}. Tutup Serial Monitor Arduino IDE!")
        # Reset session state jika error
        if 'ser' in st.session_state:
            del st.session_state.ser

else:
    # Jika tombol dimatikan, tutup koneksi serial
    if 'ser' in st.session_state:
        st.session_state.ser.close()
        del st.session_state.ser
        st.info("Monitoring Berhenti.")