# COLLEST — cara menjalankan (Windows + XAMPP + VS Code)

COLLEST adalah platform kebutuhan event kampus: **Cari Event & Kepanitiaan**, **Cari Vendor**, dan **Buat Rundown**.

Isi folder: `frontend/` (tampilan), `backend/` (Flask), `database/` (schema.sql, seed.sql), `docs/`, `legacy/` (server Node lama, tidak dipakai).
Folder `frontend` harus sejajar dengan `backend`.

## Teknologi

| Bagian | Teknologi |
|---|---|
| Frontend | HTML, CSS, JavaScript biasa (ES module) — **bukan** React |
| Backend | Python 3.10+ dengan Flask, `mysql-connector-python`, `python-dotenv` |
| Database | MySQL/MariaDB lewat XAMPP + phpMyAdmin (database `db_collest`) |
| Animasi judul | GSAP 3.13 + ScrollTrigger (judul muncul kata demi kata) |
| Animasi card | Motion 12 (card masuk bertahap + hover) |
| Smooth scroll | Lenis 1.3 (disinkronkan dengan ScrollTrigger lewat satu ticker GSAP) |

Library animasi sudah disertakan di `frontend/vendor/` (tidak perlu `npm install`, tidak perlu internet kecuali Google Fonts). GSAP dipakai di bawah lisensi standar GreenSock (gratis).

## Instalasi dan menjalankan

1. XAMPP: Start **Apache** dan **MySQL**.
2. phpMyAdmin: import `database/schema.sql`, lalu `database/seed.sql`.
3. VS Code: buka folder ini, terminal ke `backend`, lalu:
   - `python -m venv venv` → `venv\Scripts\activate` → `pip install -r requirements.txt`
   - `copy .env.example .env`, lalu isi `SECRET_KEY` (buat dengan `python -c "import secrets; print(secrets.token_hex(32))"`) dan `DB_PASSWORD` bila MySQL-mu memakai password. File `.env` tidak ikut di ZIP dan jangan dibagikan.
   - `python app.py`
4. Buka http://localhost:5000 (Flask menyajikan frontend dan API di alamat yang sama).

Alternatif tanpa phpMyAdmin: `python init_db.py` (di folder `backend`) memuat schema + seed memakai isi `.env`.

## Login dan role

- Dialog login memiliki pilihan **Mahasiswa** atau **Panitia (Organizer)** (segmented control).
- Role dikirim bersama username dan password ke `POST /api/auth/login`, lalu dicocokkan server dengan kolom `users.role` (`user` = Mahasiswa, `organizer` = Panitia). Role tidak sesuai → login ditolak (403) dan tidak ada sesi yang dibuat. Tidak ada perubahan skema database.
- Panitia diarahkan ke Area Organizer (`admin.html`); mahasiswa tetap di beranda dengan akses ke event, pendaftaran kepanitiaan, vendor, dan rundown. Server memeriksa ulang hak akses di setiap API.
- Informasi akun demo tidak lagi ditampilkan di halaman. Akun uji tetap ada di `database/seed.sql` untuk pengembangan: organizer `panitia` / `panitia123`, mahasiswa `mahasiswa` / `collest123`. **Ganti atau hapus akun ini sebelum dipublikasikan.**

## Animasi (frontend/js/shared/fx.js, frontend/css/fx.css)

- Judul utama dan heading section (`.hero__title`, `.page-title`, `.about__title`, `.finder__title`, atau atribut `data-split`) dipecah per kata dan muncul berurutan (opacity + y, stagger 0,075 dtk) saat di-scroll; teks asli dipertahankan lewat `aria-label`.
- Card (`.card`, `.ev-card`, `.fr-card`) dan blok informasi masuk bertahap saat terlihat di layar, termasuk card yang dibuat JavaScript (hasil pencarian). Hover: naik 6px + skala 1,012 (hanya perangkat dengan mouse/trackpad).
- Lenis mengatur smooth scroll di desktop; layar sentuh memakai scroll bawaan browser. Anchor `#...` tetap berfungsi, dan scroll halaman berhenti saat dialog terbuka.
- Bila pengguna memilih "kurangi gerakan" di sistem operasi, atau library gagal dimuat, animasi dilewati dan halaman tampil normal.
- Area Organizer (`admin.html`) sengaja tidak diberi animasi/smooth scroll agar tabel dan dialog pengelolaan tetap stabil.

## Pengujian backend

Pengujian memakai database terpisah `db_collest_test` (data asli tidak tersentuh):

```
cd backend
pip install -r requirements.txt
pytest
```
