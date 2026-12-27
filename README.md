# OneKost – Sistem Manajemen Kost - Kelompok 3

**OneKost** merupakan aplikasi berbasis web yang dikembangkan untuk membantu pengelolaan operasional rumah kost secara terintegrasi. Aplikasi ini menyediakan pengelolaan data kamar, penghuni, penyewaan, pembayaran, pengaduan, serta monitoring aktivitas dalam satu sistem.

Proyek ini dikembangkan sebagai Final Project mata kuliah Pemrograman Lanjut.

---

## 1. Fitur Utama

### Manajemen Kamar
- Mengelola data kamar kost.
- Menampilkan informasi tipe, harga, dan status kamar.
- Memantau kamar tersedia dan kamar terisi.
- Pencarian dan filter data kamar.

### Manajemen Penghuni
- Mengelola data penghuni.
- Menampilkan informasi penghuni aktif.
- Menghubungkan data penghuni dengan penyewaan kamar.

### Manajemen Penyewaan
- Mengelola transaksi penyewaan kamar.
- Memantau status dan periode penyewaan.
- Mengelola hubungan antara kamar dan penghuni.

### Manajemen Pembayaran
- Mengelola tagihan penghuni.
- Mencatat pembayaran.
- Memverifikasi pembayaran.
- Menampilkan informasi pendapatan dan tunggakan.

### Pengaduan
- Mengelola pengaduan penghuni.
- Memantau status penanganan pengaduan.

### Chat & Monitoring
- Mendukung komunikasi melalui fitur chat.
- Menyediakan monitoring aktivitas secara real-time melalui WebSocket.

### Dashboard
- Menampilkan ringkasan kondisi operasional kost.
- Menampilkan jumlah kamar, penghuni aktif, dan pendapatan.
- Menyajikan visualisasi data pembayaran dan distribusi kamar.

### Autentikasi dan Hak Akses
- Login menggunakan email dan password.
- Autentikasi menggunakan JSON Web Token (JWT).
- Pembagian hak akses Admin dan Penghuni.
- Proteksi halaman berdasarkan role pengguna.

---

## 2. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLAlchemy |
| Database Migration | Alembic |
| Authentication | JWT |
| API Documentation | Swagger UI |
| Real-time Communication | WebSocket |
| Version Control | Git & GitHub |

---

## 3. Metode Rendering

Aplikasi mengimplementasikan dua pendekatan rendering untuk membandingkan proses pemuatan halaman.

**Client-Side Rendering (CSR)**

HTML dikirim ke browser, kemudian JavaScript mengambil dan memperbarui data melalui Fetch API. Data ditampilkan setelah proses komunikasi dengan backend.

**Server-Side Rendering (SSR)**

Backend memproses data dari database dan menyusun HTML sebelum dikirimkan ke browser. Dengan demikian, sebagian konten halaman sudah tersedia ketika browser menerima respons.

Kedua pendekatan tersebut diuji menggunakan Google Lighthouse untuk mengevaluasi performa aplikasi.

