# 115-1_FinalProject_D1529760_-郭彥均 

[Bahasa Indonesia](README.md) | [English](README.en.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner adalah sebuah program mendeteksi pergerakan, jam terbang, dan aktivitas kita selama di depan laptop, lalu mendeteksi pergerakan yang berpotensi menyebabkan dampak negatif pada diri kita, lalu memberikan peringatan.

1. Kenapa

(User Story)
Sebagai [mahasiswa jurusan komputer], dengan spesifik AI, saya sadar bahwa saya menghabiskan banyak waktu saya di depan layar komputer. Banyak tugas, ujian, latihan, yang mengharuskan kita untuk  terus berada di depan layar. [Tapi, efek samping berada di depan layar sangat bisa merugikan kita, mulai dari kerusakan postur, gangguan penglihatan, sampai stress karena menatap layar terus-menerus]. Maka dari itu, saya ingin membuat perangkat yang [bisa mendeteksi jarak aman layar dengan mata, pengingat durasi screentime, dan fitur tambahan lain seperti mode fokus yang mendeteksi pergerakan mata, posisi pengguna, dan aktivitas pengguna]. 

2. Bagaimana

Tentu, kita butuh alur dan tahapan yang jelas agar pekerjaan kita tidak berantakan. Alur kerja dari perangkat yang ingin saya buat adalah sebagai berikut: 


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sesi, screen time, log CSV/JSON) & Node-RED Dashboard + Fitur Software-Only (deteksi gerak mata, mode fokus, posisi/aktivitas)


Untuk menyelesaikan proyek ini, saya membagi tahapannya menjadi beberapa milestone:

- M1: Mendesain rencana, alur data, wiring perangkat, dan juga mendesain kode.
- M2: Mencatat beberapa fitur, syarat, dan komponen yang wajib ada sesuai persyaratan proyek
- M3: Merakit perangkat dan menghubungkannya dengan komputer, lalu mencoba dengan kode simpel terlebih dahulu.
- M4: Membangun kode bersamaan perangkat yang sudah terhubung, membangun logika dan juga menyambungkan ke MQTT dan Node-Red
- M5: Mencoba program dan melakukan debugging jika ada kesalahan.

MVP (Minimum Viable Product) pada proyek kali ini adalah, memastikan program bisa mendeteksi semua fitur yang diperlukan seperti jarak, aktivitas, posisi pengguna lalu memberikan output seperti peringatan, bunyi dari buzzer, dan mencatat data dalam sekali sesi. 

Fitur lanjutan yang akan saya tambahkan adalah penambahan database, dan alasan saya tidak memasukkannya ke dalam MVP karena masih kurangnya pengetahuan terhadap cakupan materi tersebut. Saya berencana menambahkan AI Agent untuk meng automatisasikan program ini.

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
| **LED RGB** | `RED` | `GPIO 34` | `3.3 V` | Peringatan: GPIO 34 khusus input! (Gunakan resistor) |
| **LED RGB** | `GREEN` | `GPIO 35` | `3.3 V` | Peringatan: GPIO 35 khusus input! (Gunakan resistor) |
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