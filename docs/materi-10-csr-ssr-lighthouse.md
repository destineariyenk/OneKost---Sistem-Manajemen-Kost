# Materi 10 — CSR, SSR, dan Lighthouse OneKost

## Implementasi
- **CSR:** halaman login melakukan autentikasi melalui Fetch API; halaman manajemen kamar memuat dan memperbarui data melalui REST API; halaman pengaduan memuat dan mengirim data melalui REST API.
- **SSR:** `/ssr` dan `/dashboard.html` mengambil ringkasan dashboard dari PostgreSQL di server sebelum HTML dikirim. `/resident.html` mengambil informasi awal penghuni, kamar, dan tagihan dari PostgreSQL di server sebelum HTML dikirim.

## Cara menjalankan
Dari root proyek, aktifkan virtual environment lalu jalankan:

```powershell
uvicorn backend.main:app --reload
```

`http://127.0.0.1:8000/login.html`. Login seperti biasa. Halaman dashboard diarahkan berdasarkan role. Asset frontend disajikan dari origin FastAPI melalui `/public`.

## Verifikasi CSR

1. Buka `/csr` (halaman Manajemen Kamar) atau `/complaints.html`.
2. Buka DevTools → Network, aktifkan Preserve log, lalu reload.
3. Periksa request Fetch/XHR ke `/rooms/` atau `/complaints/`.
4. Halaman login juga mengirim `POST /auth/login` melalui Fetch API.

## Verifikasi SSR

1. Login sebagai admin lalu buka `/dashboard.html`.
2. Gunakan View Page Source (bukan hanya tab Elements). Nilai ringkasan awal seperti total kamar dan kamar terisi harus sudah ada di HTML yang dikirim server.
3. Login sebagai penghuni lalu buka `/resident.html`. Informasi nama, kamar, harga sewa, dan ringkasan tagihan awal dirender di server.
4. Endpoint halaman SSR memvalidasi cookie JWT dan role sebelum mengirim data.