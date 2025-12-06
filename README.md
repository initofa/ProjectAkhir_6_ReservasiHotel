🏨 Deskripsi Program
Sistem Reservasi Hotel adalah aplikasi berbasis web yang dibangun dengan Streamlit untuk mengelola reservasi kamar hotel secara digital. Aplikasi ini memungkinkan tamu untuk melakukan reservasi online dan admin untuk mengelola data hotel secara efisien.

🚀 Fitur Utama
👥 Untuk Tamu (User)
Registrasi Akun
Input data pribadi (username, password, NIK, WA, alamat)
Validasi data otomatis

Reservasi Kamar
Pilih tipe kamar (Standard, Deluxe, Suite)
Pilih tanggal check-in & check-out
Pilih nomor kamar
Gunakan kupon diskon
Pilih metode pembayaran
Cetak struk reservasi

Manajemen Reservasi
Lihat reservasi aktif
Lihat riwayat reservasi
Status reservasi real-time

Informasi Kamar
Detail fasilitas kamar
Harga per tipe kamar
Ketersediaan kamar

👑 Untuk Admin
Dashboard

Statistik keseluruhan hotel
Grafik ketersediaan kamar
Monitoring reservasi
Manajemen Kamar
Lihat semua kamar
Edit harga kamar
Update fasilitas kamar
Ubah status kamar
Manajemen Tamu
Tambah tamu baru
Edit data tamu
Hapus tamu
Lihat semua tamu
Manajemen Reservasi
Lihat semua reservasi
Filter reservasi berdasarkan status
Monitoring status reservasi

🗂️ Struktur Data
File Database: database.json
json
Copy
Download
{
  "kamar": [...],           // Data semua kamar hotel
  "fasilitas_kamar": {...},  // Fasilitas per tipe kamar
  "users": [...],           // Data semua user (admin & tamu)
  "kupon": {...},           // Kode kupon diskon
  "reservasi_list": [...]   // Data semua reservasi
}
Tipe Kamar
Standard (Rp 300.000/malam)

AC, WiFi, TV, Kamar Mandi Dalam

Deluxe (Rp 500.000/malam)

AC, WiFi, TV, Mini Bar

Suite (Rp 800.000/malam)

AC, WiFi, TV, Bathtub, Living Room

Struktur Data Kamar
python
Copy
Download
{
  "id": 1,
  "tipe": "standard",
  "nomor": "101",
  "harga": 300000,
  "status": "Tersedia"  # "Tersedia" atau "Tidak Tersedia"
}
Struktur Data User
python
Copy
Download
{
  "username": "string",
  "password": "string",
  "nik": "string",      # 16 digit
  "wa": "string",       # 11-12 digit diawali 08
  "alamat": "string",
  "role": "admin/tamu"
}
🔧 Instalasi dan Menjalankan Program
Prasyarat
Python 3.8 atau lebih tinggi

Streamlit

Text editor/IDE

Langkah Instalasi
bash
Copy
Download
# 1. Clone atau download kode
# 2. Install dependencies
pip install streamlit

# 3. Jalankan aplikasi
streamlit run nama_file.py
Konfigurasi Awal
Akun Admin Default

text
Copy
Download
Username: admin
Password: admin
Data Kamar Awal

12 kamar (4 setiap tipe)

Status awal: semua tersedia

Kupon Diskon

promo10: 10% diskon

diskon20: 20% diskon

promo5: 5% diskon

bigsale: 40% diskon

weekend: 15% diskon

⚙️ Cara Penggunaan
Untuk Tamu Baru
Register → Isi data lengkap

Login → Masuk dengan akun baru

Detail Kamar → Lihat informasi kamar

Reservasi Kamar → Buat reservasi baru

Lihat Reservasi Saya → Cek status reservasi

Untuk Admin
Login → Gunakan akun admin

Dashboard → Pantau statistik hotel

Manajemen Kamar → Kelola kamar hotel

Manajemen Tamu → Kelola data tamu

Manajemen Reservasi → Pantau semua reservasi

📊 Fitur Otomatis
1. Update Status Kamar
Sistem otomatis mengubah status kamar menjadi "Tersedia" setelah tanggal check-out

Status reservasi otomatis berubah menjadi "Selesai"

2. Validasi Data
NIK: 16 digit angka, harus unik

WA: 11-12 digit, diawali 08, harus unik

Alamat: Minimal mengandung 3 huruf

Tanggal: Check-out harus setelah check-in

3. Manajemen Kupon
Kupon sekali pakai

Validasi kode otomatis

Perhitungan diskon real-time

🛠️ Fungsi-Fungsi Penting
1. update_status_kamar_otomatis()
Cek tanggal check-out semua reservasi aktif

Update status kamar dan reservasi otomatis

Dijalankan setiap kali aplikasi dibuka

2. valid_wa(wa)
Validasi format nomor WhatsApp

Harus angka, 11-12 digit, diawali "08"

3. validasi_alamat(alamat)
Cek alamat tidak kosong

Pastikan mengandung minimal 3 huruf

4. simpan_database(data)
Simpan data ke file JSON

Format indentasi untuk readability

5. muat_database()
Muat data dari file JSON

Buat file baru jika belum ada

🔐 Keamanan
1. Validasi Input
Semua input divalidasi sebelum diproses

Cegah data duplikat (NIK, WA harus unik)

2. Session Management
Login/logout system

Role-based access control

Data terisolasi per user

3. Data Persistence
Data disimpan dalam JSON file

Auto-save setelah setiap perubahan

Backup data awal jika file tidak ditemukan

📈 Alur Kerja Sistem
Reservasi Kamar
text
Copy
Download
User Login → Pilih Kamar → Pilih Tanggal → Hitung Harga → 
Gunakan Kupon (opsional) → Pilih Pembayaran → Konfirmasi → 
Update Status Kamar → Generate Struk → Simpan Database
Check-out Otomatis
text
Copy
Download
Sistem Cek Tanggal → Bandingkan dengan Sekarang → 
Jika Lewat Check-out → Update Status Kamar → 
Update Status Reservasi → Simpan Perubahan
🎨 Tampilan Aplikasi
Layout
Header: Judul aplikasi

Sidebar: Menu navigasi + user info

Main Area: Konten utama

Responsive Design: Layout kolom untuk data

Komponen UI
Cards: Untuk statistik

Expanders: Untuk data detail

Tabs: Untuk grouping konten

Forms: Untuk input data

Tables: Untuk menampilkan data

🚨 Error Handling
1. File Database
Jika file tidak ditemukan, buat data awal

Format JSON yang konsisten

2. Input User
Pesan error spesifik untuk setiap validasi

User-friendly error messages

3. Sistem
Try-catch untuk operasi file

Fallback ke data default jika error

📝 Contoh Penggunaan
Contoh Reservasi
text
Copy
Download
User: john_doe
Kamar: Suite 301
Tanggal: 01-12-2024 sampai 03-12-2024
Lama: 2 malam
Harga: Rp 1.600.000
Kupon: weekend (15% diskon)
Potongan: Rp 240.000
Total: Rp 1.360.000
Contoh Struk
text
Copy
Download
STRUK RESERVASI HOTEL
Kode: RV015

INFORMASI RESERVASI:
- Nama: john_doe
- Kamar: 301 (Suite)
- Check-in: 01-12-2024
- Check-out: 03-12-2024
- Lama: 2 malam

RINCIAN PEMBAYARAN:
- Harga/malam: Rp 800.000
- Subtotal: Rp 1.600.000
- Diskon 15%: -Rp 240.000
- TOTAL: Rp 1.360.000
🔄 Teknologi yang Digunakan
1. Streamlit
Framework web Python

UI components built-in

Session state management

2. JSON
Data storage format

Lightweight dan mudah dibaca

Native Python support

3. Python Standard Library
datetime: untuk manipulasi tanggal

os: untuk operasi file system

json: untuk serialisasi data

📋 Persyaratan Sistem
Minimum
Python 3.8+

RAM 2GB

Storage 100MB

Browser modern

Recommended
Python 3.10+

RAM 4GB

Storage 500MB

Chrome/Firefox terbaru

🔮 Pengembangan Selanjutnya
Fitur yang Dapat Ditambahkan
Email Notification

Konfirmasi reservasi via email

Reminder check-in/check-out

Payment Gateway

Integrasi dengan pembayaran online

E-wallet support

Laporan Keuangan

Laporan pendapatan harian/bulanan

Grafik tren pemesanan

Multi-language

Support bahasa Indonesia/Inggris

Localization system

Mobile App

Aplikasi mobile version

Push notifications

Rating System

Ulasan dari tamu

Rating kamar

🐛 Troubleshooting
Masalah Umum dan Solusi
File JSON Corrupt

text
Copy
Download
Solusi: Hapus database.json, sistem akan buat baru
Streamlit Tidak Bisa Install

text
Copy
Download
Solusi: Update pip
pip install --upgrade pip
Aplikasi Lambat

text
Copy
Download
Solusi: 
- Kurangi data yang ditampilkan
- Optimasi query
- Gunakan pagination
Login Gagal

text
Copy
Download
Solusi: 
- Cek username/password
- Pastikan role user benar
- Clear cache browser
📞 Support
Bantuan Penggunaan
Dokumentasi: Baca README ini

📄 Lisensi
Program ini dibuat untuk keperluan edukasi dan dapat dimodifikasi sesuai kebutuhan.

Disclaimer: Program ini adalah contoh dan mungkin memerlukan penyesuaian untuk penggunaan produksi.

Version: 1.0.0
Last Updated: December 2025
Author: Sistem Reservasi Hotel Team
Status: Production Ready