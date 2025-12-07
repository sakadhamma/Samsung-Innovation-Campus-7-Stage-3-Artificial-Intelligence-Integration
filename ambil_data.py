import serial
import csv
import time

# --- KONFIGURASI (SESUAIKAN INI) ---
# Ganti 'COM3' dengan port ESP32 kamu.
# Cara cek: Buka Device Manager -> Ports (COM & LPT) -> Lihat "Silicon Labs CP210x..."
serial_port = 'COM5'  
baud_rate = 115200       # Harus sama dengan Serial.begin di Arduino
nama_file_csv = 'dataset_sensor_sic.csv' 

# --- PROGRAM UTAMA ---
print(f"Mencoba menghubungkan ke {serial_port}...")

try:
    # Membuka koneksi ke ESP32
    ser = serial.Serial(serial_port, baud_rate, timeout=1)
    time.sleep(2) # Memberi waktu agar koneksi stabil
    print("Koneksi BERHASIL! Sedang merekam data...")
    print("Tekan CTRL+C di keyboard untuk STOP dan menyimpan file.")

    # Membuka/Membuat file CSV
    with open(nama_file_csv, mode='a', newline='') as file:
        writer = csv.writer(file)
        
        # 1. TULIS HEADER (JUDUL KOLOM)
        # Sesuai urutan di Arduino: Suhu, Kelembaban, Cahaya, Label
        # writer.writerow(["Suhu", "Kelembaban", "Cahaya", "Label"])

        while True:
            if ser.in_waiting > 0:
                # 2. BACA DATA DARI SERIAL
                try:
                    line = ser.readline().decode('utf-8').strip()
                    
                    # Cek apakah datanya ada isinya
                    if line:
                        data = line.split(',')
                        
                        # 3. VALIDASI DATA
                        # Kita harapkan 4 item: Suhu, Hum, Cahaya, Label
                        if len(data) == 4:
                            writer.writerow(data)
                            print(f"Data Disimpan: {data}")
                        else:
                            print(f"Data tidak lengkap (diabaikan): {line}")
                            
                except UnicodeDecodeError:
                    # Kadang ada glitch data di awal koneksi, abaikan saja
                    continue

except serial.SerialException:
    print(f"\nERROR: Tidak bisa membuka port {serial_port}!")
    print("Solusi: Pastikan 'Serial Monitor' di Arduino IDE sudah DITUTUP.")

except KeyboardInterrupt:
    print(f"\n\nSTOP! Perekaman selesai.")
    print(f"File '{nama_file_csv}' berhasil dibuat.")
    if 'ser' in locals() and ser.is_open:
        ser.close()