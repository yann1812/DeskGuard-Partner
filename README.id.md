# 115-1_FinalProject_D1529760_-郭彥均 

[English](README.md) | [Bahasa Indonesia](README.id.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner adalah sebuah program mendeteksi pergerakan, jam terbang, dan aktivitas kita selama di depan laptop, lalu mendeteksi pergerakan yang berpotensi menyebabkan dampak negatif pada diri kita, lalu memberikan peringatan.

1. Kenapa

(User Story)
Sebagai [mahasiswa jurusan komputer], dengan spesifik AI, saya sadar bahwa saya menghabiskan banyak waktu saya di depan layar komputer. Banyak tugas, ujian, latihan, yang mengharuskan kita untuk  terus berada di depan layar. [Tapi, efek samping berada di depan layar sangat bisa merugikan kita, mulai dari kerusakan postur, gangguan penglihatan, sampai stress karena menatap layar terus-menerus]. Maka dari itu, saya ingin membuat perangkat yang [bisa mendeteksi jarak aman layar dengan mata, pengingat durasi screentime, dan fitur tambahan lain seperti mode fokus yang mendeteksi pergerakan mata, posisi pengguna, dan aktivitas pengguna]. 

2. Bagaimana

Tentu, kita butuh alur dan tahapan yang jelas agar pekerjaan kita tidak berantakan. Alur kerja dari perangkat yang ingin saya buat adalah sebagai berikut: 


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sessions, CSV/JSON logs) & Camera Program (src/camera_main.py: presence, eye visibility, posture, screen time) & Node-RED Dashboard


Untuk menyelesaikan proyek ini, saya membagi tahapannya menjadi beberapa milestone:

- M1: Mendesain rencana, alur data, wiring perangkat, dan juga mendesain kode.
- M2: Mencatat beberapa fitur, syarat, dan komponen yang wajib ada sesuai persyaratan proyek
- M3: Merakit perangkat dan menghubungkannya dengan komputer, lalu mencoba dengan kode simpel terlebih dahulu.
- M4: Membangun kode bersamaan perangkat yang sudah terhubung, membangun logika dan juga menyambungkan ke MQTT dan Node-Red
- M5: Mencoba program dan melakukan debugging jika ada kesalahan.

MVP (Minimum Viable Product) ini mendeteksi jarak ke layar menggunakan sensor ultrasonik, memberikan peringatan melalui LED dan bel (buzzer), serta mencatat data dalam satu sesi penggunaan. Program kamera terpisah menambahkan fitur deteksi keberadaan pengguna, visibilitas mata, postur tubuh, dan durasi waktu di depan layar.

3. Apa 

Perangkat yang dibutuhkan:
![Exploded View](docs/exploded_view.png)
- ESP32
- HC-SR04
- Buzzer
- Breadboard
- Kabel Jumper 
- Kabel USB
- LED RGB
- Resistor 
- MQTT Client
- Node-Red Dashboard
- Thonny & MicroPython / VS Code (Aku menggunakan VS Code)
- Canva
- Notes
- Laptop webcam
- OpenCV (opencv-python)

Tabel Pengawatan: 
![Wiring Table](docs/wiring_table.png)

| Komponen | Pin / Sinyal Komponen | Pin / GPIO ESP32 | Tegangan | Catatan / Rekomendasi |
| :--- | :--- | :--- | :--- | :--- |
| **Sensor Jarak Ultrasonik HC-SR04** | `VCC` | `VIN (5V)` | `5.0 V` | Catu daya dari pin USB |
| **Sensor Jarak Ultrasonik HC-SR04** | `ECHO` | `GPIO 25` | `5.0 V → 3.3 V` | Perlu pembagi tegangan (5V ke 3.3V) |
| **Sensor Jarak Ultrasonik HC-SR04** | `TRIG` | `GPIO 26` | `3.3 V / 5.0 V` | Keluaran pulsa pemicu |
| **Sensor Jarak Ultrasonik HC-SR04** | `GND` | `GND` | `0 V (Ground)` | Ground bersama |
| **Buzzer Pasif** | `VCC` | `3V3` | `3.3 V` | Jalur daya 3.3V |
| **Buzzer Pasif** | `I/O (Sinyal)` | `GPIO 4` | `3.3 V` | Sinyal nada PWM (Cek logika active-low) |
| **Buzzer Pasif** | `GND` | `GND` | `0 V (Ground)` | Ground bersama |
| **LED RGB** | `RED` | `GPIO 27` | `3.3 V` |  Gunakan resistor pembatas arus |
| **LED RGB** | `GREEN` | `GPIO 17` | `3.3 V` |  Gunakan resistor pembatas arus |
| **LED RGB** | `BLUE` | `GPIO 32` | `3.3 V` | Gunakan resistor pembatas arus |
| **LED RGB** | `GND (-)` | `GND` | `0 V (Ground)` | Katoda bersama terhubung ke ground |

4. Dimana

Arsitektur dan tabel topik MQTT:

![Architecture](docs/architecture.png)
![MQTT Topics](docs/mqtt_topics.png)
[docs/topics.md](docs/topics.md)

- Broker MQTT: mqtt.clearsky.idv.tw
- Format topik: deskguard/115-1/D1529760/<device>

Pemilihan QoS 0/1 pada hcsr04 menyeimbangkan latensi pembacaan ultrasonik berkala dengan keandalan pengiriman, sedangkan QoS 1 dan retain aktif pada esp32 menjaga status terakhir tetap tersedia saat klien baru terhubung; perintah buzzer dan rgb memakai QoS 1 tanpa retain agar aksi sesaat tidak terulang otomatis setelah koneksi pulih.   

Saat Wi-Fi atau broker clearsky.idv.tw terputus, ESP32 dan backend Python melakukan penyambungan ulang bertahap serta memanfaatkan LWT/status retain untuk menandai kondisi luring, sementara pembacaan sensor yang gagal atau di luar jangkauan disaring dan log CSV/JSON diamankan lewat penanganan eksepsi serta penyangga lokal agar program tidak macet.   

5. Pembuktian

Dokumentasi dan uji kasus:
- [video/demo.mp4](video/demo.mp4)
- ![Case Study](docs/studycase.png)

6. Panduan Penggunaan

Kebutuhan
- Python 3.11+ dan [uv](https://docs.astral.sh/uv/)
- ESP32 dengan MicroPython dan `umqtt.simple` (jika belum ada, jalankan `import mip; mip.install("umqtt.simple")` di papan)
- Thonny (untuk mengunggah file ke ESP32)
- Node-RED dengan node Dashboard yang sudah terpasang

Langkah-langkah

**1. Unduh proyek dan pasang dependensi**
```
git clone https://github.com/<username-kamu>/<nama-repo>.git
cd <nama-repo>
uv sync
```

**2. Rakit perangkat** sesuai tabel pengawatan di bagian 3.

**3. Atur dan unggah program ESP32**
```
cp esp32/wifi_config.example.py esp32/wifi_config.py     (Windows: copy)
```
Edit `esp32/wifi_config.py` dengan nama dan sandi WiFi milikmu sendiri (file ini masuk `.gitignore`, jangan pernah di-commit). Lalu unggah `esp32/main.py` dan `esp32/wifi_config.py` ke papan lewat Thonny dan jalankan. Konsol Thonny akan menampilkan `WiFi OK` dan `MQTT OK`.

**4. Jalankan backend Python**
```
uv run src/mqtt_backend.py
```
Program menanyakan batas jarak aman (tekan Enter untuk default 45 cm), lalu membaca setiap jarak yang dikirim ESP32, menentukan statusnya, dan mengirim perintah LED dan buzzer kembali. Log disimpan ke `data/log.csv` dan `data/log.json` tiap 10 pembacaan dan saat dihentikan dengan `Ctrl + C`.

Untuk mencoba logikanya tanpa perangkat sama sekali (data simulasi):
```
uv run src/main.py
```

**5. Impor flow Node-RED**
Buka Node-RED, pilih Menu → Import, pilih `node-red/flow.json`, klik Deploy, lalu buka dashboard di `http://localhost:1880/ui`.

**6. (Opsional) Jalankan program kamera**
```
uv run src/camera_main.py
```
Program ini akan membuka kamera web laptop, mendeteksi keberadaan wajah, visibilitas mata, postur tubuh, serta durasi waktu menatap layar. Status tersebut akan dicetak setiap detik dan dipublikasikan ke `deskguard/115-1/D1529760/camera`. Tekan tombol `q` pada jendela kamera untuk berhenti. Untuk menguji fitur pengingat istirahat dengan cepat, atur nilai `BREAK_AFTER_SEC` (standarnya 1200 detik); contohnya di PowerShell: `$env:BREAK_AFTER_SEC="20"`. Program kamera ini bersifat independen dari ESP32: program dapat berjalan tanpa papan ESP32, dan papan ESP32 pun dapat beroperasi tanpa kamera.

**7. Lakukan pengujian**
Gerakkan tangan Anda mendekati sensor dan perhatikan perubahan pada LED.

| Jarak (batas aman = 45 cm) | Status | LED RGB | Buzzer |
| :--- | :--- | :--- | :--- |
| di atas 55 cm | `ok` | hijau | mati |
| 45 sampai 55 cm | `near` | biru | mati |
| di bawah 45 cm | `too_close` | merah (berkedip) | berbunyi |
| di luar 2 sampai 400 cm, atau tidak ada pembacaan | `out_of_range` / `invalid_reading` | mati | mati |

Variabel lingkungan (opsional)
| Variabel | Nilai default |
| :--- | :--- |
| `MQTT_BROKER` | `mqtt.clearsky.idv.tw` |
| `MQTT_PORT` | `1883` |
| `MQTT_PREFIX` | `deskguard/115-1/D1529760` |
| `MQTT_USER`, `MQTT_PASSWORD` | tidak diatur |

7. Masalah dan Pengembangan Lanjutan

Masalah yang dihadapi:
- Banyaknya spesifikasi; perlu membaca slide proyek dengan saksama.
- Kode yang cukup rumit; memanfaatkan AI untuk membantu memahami kode tersebut.
- Detail spesifikasi proyek yang kurang lengkap; meminta AI untuk mencari informasi yang belum tersedia.
- Keterbatasan waktu; perlu lebih fokus.
- Program kamera menggunakan *Haar cascades* dari OpenCV, sehingga hanya dapat mendeteksi apakah mata terlihat atau tidak, bukan ke arah mana pengguna sedang melihat. Kondisi cahaya redup, penggunaan kacamata, atau posisi wajah yang miring dapat menurunkan tingkat akurasi.
- Postur tubuh diestimasi berdasarkan ukuran dan posisi wajah menggunakan ambang batas (*threshold*) tetap, yang mungkin perlu disesuaikan untuk setiap meja dan kamera web (*webcam*).
- Status kamera belum terhubung dengan LED maupun *buzzer*; saat ini, keduanya hanya merespons berdasarkan jarak yang dideteksi oleh sensor ultrasonik.
- Versi `opencv-python` dibatasi di bawah versi 5 karena versi 5.0 tidak menyertakan berkas model untuk deteksi wajah.

Pengembangan di masa mendatang: 
- Menambahkan agen AI untuk mengotomatisasi program.
- Menambahkan sistem baterai dan pengisian daya.
- Menambahkan integrasi penyimpanan.
- Menambahkan situs web.
- Biarkan status kamera mengendalikan LED dan bel (sebagai contoh, LED kuning untuk *break_reminder*).
- Ganti *Haar cascades* dengan deteksi berbasis *landmark* untuk pelacakan tatapan mata yang sesungguhnya.

8. Penggunaan AI

Gemini:
- Memberikan penjelasan proyek yang lebih jelas dan mendetail, serta membantu meninjau kembali detail yang sempat terlewat.
- Membantu menyusun rencana proyek yang terstruktur.
- Membuat diagram visual untuk arsitektur sistem, tabel topik (topics table), dan tabel pengkabelan (wiring table).
- Menerjemahkan file README ke dalam beberapa bahasa (Indonesia, Inggris, dan Mandarin).
- Membantu membuat takarir (subtitle) multibahasa saat proses pembuatan video.
- Membantu melakukan debugging dan memperbaiki error selama pengembangan.

Claude:
- Membuat kode yang berkaitan dengan perangkat (device).
- Menjelaskan alur dan fungsi dari kode yang dibuat.

Modifikasi & Kontribusi Saya:
- Menyesuaikan batas jangkauan aman (safe range) pada perangkat.
- Mengubah dan menyesuaikan variabel pada kode.
- Menyesuaikan parameter kode agar sesuai dengan kebutuhan proyek.
- Melakukan modifikasi tambahan pada kode berdasarkan pemahaman teknis saya sendiri.