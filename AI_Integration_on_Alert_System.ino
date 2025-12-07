#include "DHT.h"

// --- DEFENISI PIN ---
#define DHTPIN 4
#define DHTTYPE DHT11
#define PIRPIN 25
#define LDRPIN 34

// Pin Output Baru
#define LED_MERAH 15   // Contoh Pin untuk LED Merah
#define LED_KUNING 14  // Contoh Pin untuk LED Kuning
#define LED_HIJAU 27   // Contoh Pin untuk LED Hijau
#define BUZZER_PIN 26  // Contoh Pin untuk Buzzer

// --- INISIALISASI ---
DHT dht(DHTPIN, DHTTYPE);

// Variabel untuk membaca data
int gerak = 0;
int intensitasCahaya = 0;
float suhu = 0.0;
float kelembaban = 0.0;

// Variabel untuk menghitung waktu (Non-blocking delay/tanpa konflik timing)
unsigned long waktuSebelumnya = 0;
const long interval = 2000;  // Interval pembacaan (2 detik)

void setup() {
  Serial.begin(115200);
  dht.begin();

  // Setel pin sensor sebagai INPUT
  pinMode(PIRPIN, INPUT);
  pinMode(LDRPIN, INPUT);

  // Setel pin lampu dan buzzer sebagai OUTPUT
  pinMode(LED_MERAH, OUTPUT);
  pinMode(LED_KUNING, OUTPUT);
  pinMode(LED_HIJAU, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  // Pastikan semua lampu dan buzzer mati di awal
  digitalWrite(LED_MERAH, LOW);
  digitalWrite(LED_KUNING, LOW);
  digitalWrite(LED_HIJAU, LOW);
  digitalWrite(BUZZER_PIN, LOW);

  Serial.println("Dashboard Sensor Status & Sistem Notifikasi Lampu");
}

void loop() {
  unsigned long waktuSaatIni = millis();

  if (waktuSaatIni - waktuSebelumnya >= interval) {
    waktuSebelumnya = waktuSaatIni;

    // --- Requirement #1: Pembacaan Sensor ---
    gerak = digitalRead(PIRPIN);
    intensitasCahaya = analogRead(LDRPIN);

    float h = dht.readHumidity();
    float t = dht.readTemperature();

    if (isnan(h) || isnan(t)) {
      Serial.println("Gagal membaca dari sensor DHT!");
    } else {
      kelembaban = h;
      suhu = t;
    }

    // Hitung waktu simulasi
    long totalSeconds = waktuSaatIni / 1000;
    int minutes = (totalSeconds % 3600) / 60;
    int seconds = totalSeconds % 60;

    char timestamp[6];
    sprintf(timestamp, "[%02d:%02d]", minutes, seconds);

    // --- Requirement #2: Format Output Standar ---
    Serial.print(timestamp);
    Serial.print(" | Light: ");
    Serial.print(intensitasCahaya);
    // Serial.print(" | Motion: ");
    // Serial.print(gerak);
    Serial.print(" | Temp: ");
    Serial.print(suhu, 1);
    Serial.print("°C | Humidity: ");
    Serial.print(kelembaban, 0);
    Serial.println("%");

    // --- LOGIKA KONDISI BARU (Lampu dan Buzzer) ---

    // 1. Tentukan kondisi trigger
    // Gunakan 1 untuk TRUE (kondisi terpenuhi) dan 0 untuk FALSE
    int gelap = (intensitasCahaya > 400) ? 1 : 0;  // Asumsi gelap jika < 400
    int suhuTinggi = (suhu > 31.0) ? 1 : 0;
    int kelembabanTinggi = (kelembaban > 60.0) ? 1 : 0;

    // Hitung total kondisi yang terpenuhi
    int totalTrigger = gelap + suhuTinggi + kelembabanTinggi;

    // Matikan semua lampu dan buzzer sebelum menyalakan yang baru
    digitalWrite(LED_MERAH, LOW);
    digitalWrite(LED_KUNING, LOW);
    digitalWrite(LED_HIJAU, LOW);
    noTone(BUZZER_PIN);

    Serial.print("Kondisi Lampu: ");

    if (totalTrigger == 3) {
      // Kondisi: Lampu MERAH (Ketiga kondisi terpenuhi)
      digitalWrite(LED_MERAH, HIGH);
      tone(BUZZER_PIN, 1000);  // Buzzer berbunyi saat Merah menyala
      Serial.println("MERAH (Kritis) | Buzzer ON");
    } else if (totalTrigger == 2) {
      // Kondisi: Lampu KUNING (Dua dari tiga kondisi terpenuhi)
      digitalWrite(LED_KUNING, HIGH);
      Serial.println("KUNING (Waspada)");
    } else {
      // Kondisi: Lampu HIJAU (Satu atau nol kondisi terpenuhi)
      digitalWrite(LED_HIJAU, HIGH);
      Serial.println("HIJAU (Normal)");
    }

    // --- Requirement #3: Conditional Logic (Alert Tambahan - Gerakan) ---
    // Logika Alert sebelumnya tetap berjalan di bawah
    Serial.print("Alert Sensor: ");
    int alertCount = 0;

    if (gelap == 1) {  // Cahaya Rendah (<400)
      Serial.print("CAHAYA_RENDAH");
      alertCount++;
    }

    if (gerak == HIGH) {  // Gerakan Terdeteksi (HIGH / 1)
      if (alertCount > 0) Serial.print(", ");
      Serial.print("GERAKAN_TERDETEKSI");
      alertCount++;
    }

    if (suhuTinggi == 1) {  // Suhu Tinggi (>31°C)
      if (alertCount > 0) Serial.print(", ");
      Serial.print("SUHU_TINGGI");
      alertCount++;
    }

    if (kelembabanTinggi == 1 && alertCount > 0) {  // Tambahkan Kelembaban Tinggi ke Alert Sensor
      Serial.print(", KELEMBABAN_TINGGI");
      alertCount++;
    } else if (kelembabanTinggi == 1) {
      Serial.print("KELEMBABAN_TINGGI");
      alertCount++;
    }

    if (alertCount == 0) {
      Serial.print("Normal");
    }

    Serial.println();                                            // Baris baru untuk memisahkan hasil pembacaan
    Serial.println("----------------------------------------");  // Pemisah
  }
}