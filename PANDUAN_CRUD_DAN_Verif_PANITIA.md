# Panduan Lengkap Alur CRUD (FE -> BE -> MySQL) & Verifikasi 2 Langkah (2FA) Panitia

Dokumen ini juga sudah disematkan sebagai komentar di bagian atas file kode utama:
- `backend/controllers/auth_controller.py`
- `frontend/index.html`
- `frontend/js/shared/auth.js`

---

## 1. Fitur Baru: Daftar & Masuk Sebagai Panitia (2FA)

Siapa pun sekarang bisa **mendaftar akun baru** maupun **masuk (login)** sebagai **Panitia (Organizer)** asalkan mengetahui **Kode Khusus Panitia (2FA)**:
- **Kode bawaan (default):** `collest10`
- **Cara mengubah kode:** Edit file `backend/.env` pada baris `PANITIA_CODE=collest10` (atau ubah nilai cadangan di `backend/config.py` baris `PANITIA_CODE = os.getenv("PANITIA_CODE", "collest10").strip()`), lalu restart `py app.py`.
- **Alur di tampilan (Frontend):**
  1. Klik **Login** di beranda (`index.html`).
  2. Pada form **Masuk** atau **Daftar di sini**, pilih radio button **Panitia (Organizer)**.
  3. Kolom **Kode Khusus Panitia (2FA)** otomatis muncul di layar.
  4. Setelah diisi dengan benar (`collest10`), sistem otomatis membuat/membuka sesi panitia dan mengarahkan ke halaman **Area Organizer (`admin.html`)**.

---

## 2. Alur Create, Read, Update, Delete (CRUD) dari Frontend ke Database

Semua operasi data di COLLEST melewati 3 lapis:
**Frontend (`frontend/js/...`)** $\rightarrow$ **Backend API (`backend/routes/...` & `controllers/...`)** $\rightarrow$ **MySQL (`db_collest`)**.

### A. CREATE (Membuat / Insert Data Baru)
1. **Register Akun (Mahasiswa / Panitia 2FA):**
   - **Frontend:** `frontend/index.html` (`#registerForm`) mengirim input ke `register()` di `frontend/js/shared/auth.js` lewat `api.post('/auth/register', data)`.
   - **Backend:** `backend/routes/auth_routes.py` (`@bp.post("/auth/register")`) memanggil `register(data)` di `backend/controllers/auth_controller.py`.
   - **Database:** `tx.run("INSERT INTO users (username, email, nim, full_name, password_hash, role) VALUES (%s,%s,%s,%s,%s,%s)", ...)`.
2. **Tambah Event / Vendor / Pendaftaran Panitia / Pesanan Vendor:**
   - **Frontend:** `submitEvent()` / `submitVendor()` di `frontend/js/pages/admin-panel.js` memanggil `api.post('/events', ...)` atau `api.post('/vendors', ...)`.
   - **Backend:** `backend/controllers/events_controller.py` & `vendors_controller.py` memvalidasi input memakai class `Fields` (`backend/validation.py`).
   - **Database:** Menjalankan `INSERT INTO events ...`, `INSERT INTO committee_divisions ...`, `INSERT INTO vendors ...`.

### B. READ (Membaca / Menampilkan Data)
- **Frontend:** `loadEvents()`, `loadVendors()`, `loadApps()`, `loadOrders()` di `frontend/js/pages/admin-panel.js` memanggil `api.get(...)`.
- **Backend:** Mengeksekusi `fetch_all("SELECT ... FROM ...")` atau `fetch_one(...)` dari `backend/database.py`.
- **Database:** Membaca tabel dan view (`v_event_overview`, `v_application_details`).

### C. UPDATE (Mengubah / Memperbarui Data)
- **Frontend:**
  - Edit event: `eventStore.update(id, data)` $\rightarrow$ `PUT /api/events/<id>`.
  - Ubah status pendaftar / pesanan: dropdown `.js-app-status` / `.js-order-status` di `admin-panel.js` memanggil `api.patch('/admin/applications/<id>', { status })`.
- **Backend:** Mengecek dekorator `@organizer_required` (`backend/security.py`), lalu menjalankan `tx.run("UPDATE ... SET ... WHERE id = %s", ...)`.

### D. DELETE (Menghapus Data)
- **Frontend:** Tombol `.js-ev-del`, `.js-v-del`, `.js-app-del` di `admin-panel.js` memanggil `api.del(...)`.
- **Backend:** Mengecek relasi foreign key (misalnya event yang sudah punya pendaftar tidak bisa dihapus paksa, melainkan ditutup), lalu menjalankan `tx.run("DELETE FROM ... WHERE id = %s", ...)`.

---

## 3. Penjelasan Syntax & Function Utama

| Lokasi File | Nama Syntax / Function | Fungsi & Kegunaan |
|---|---|---|
| `backend/config.py` | `os.getenv("PANITIA_CODE", "collest10")` | Membaca kode rahasia 2FA dari file `.env`; jika `.env` tidak mencantumkan variabelnya, otomatis memakai `"collest10"`. |
| `backend/controllers/auth_controller.py` | `hmac.compare_digest(provided, expected)` | Membandingkan kode panitia yang diketik user dengan kode asli secara aman (mencegah *timing attack*). |
| `backend/controllers/auth_controller.py` | `generate_password_hash(password)` | Mengubah kata sandi teks biasa menjadi hash acak sebelum disimpan ke kolom `password_hash` di MySQL. |
| `backend/controllers/auth_controller.py` | `with transaction() as tx: tx.run(...)` | Membungkus perintah `INSERT`/`UPDATE`/`DELETE` dalam satu transaksi database. Jika terjadi error di tengah jalan, otomatis dibatalkan (*rollback*). |
| `backend/validation.py` | `Fields(data)` (`f.text`, `f.email`, `f.enum`, `f.done`) | Mengumpulkan semua kesalahan input form dan mengirimnya sekaligus sebagai status HTTP `422`. |
| `backend/security.py` | `@organizer_required` | Penjaga (*decorator*) pada route API agar hanya akun dengan `role == 'organizer'` yang boleh mengakses endpoint admin. |
| `frontend/js/shared/api.js` | `api.get` / `api.post` / `api.put` / `api.patch` / `api.del` | Pembungkus `fetch()` standar JavaScript agar otomatis mengirim cookie sesi (`credentials: 'same-origin'`) dan JSON header. |
| `frontend/js/pages/home.js` | `syncPanitiaCodeFields()` | Mendeteksi pilihan radio button **Mahasiswa** vs **Panitia (Organizer)** untuk menampilkan/menyembunyikan kolom input kode 2FA. |

---

## 4. Aturan Jika Ingin Mengubah Kode (Agar Tidak Error)

1. **Aturan Format `.env`:** Jangan memakai spasi di sekitar tanda `=` (contoh benar: `PANITIA_CODE=collest10`), dan restart `py app.py` setiap kali `.env` diubah.
2. **Aturan Sinkronisasi ID HTML & JS:** Jika mengubah `id="..."` di `frontend/index.html` (misal `id="regPanitiaCode"`), pastikan pemanggilan `$('regPanitiaCode')` di `frontend/js/pages/home.js` juga ikut diubah.
3. **Aturan Parameter SQL (`%s`):** Selalu gunakan tanda `%s` dan kirim nilainya lewat tuple `(val1, val2)` di `tx.run(...)` / `fetch_one(...)`. Jangan pernah menggabungkan string input user langsung ke query SQL dengan `f"..."`.
4. **Aturan Validasi Skema MySQL (`database/schema.sql`):**
   - `username`: wajib huruf kecil, angka, titik, atau garis bawah (3–30 karakter).
   - `nim`: wajib angka 5–20 digit dan unik (tidak boleh sama dengan akun lain yang sudah terdaftar).
   - `password`: minimal 8 karakter.
