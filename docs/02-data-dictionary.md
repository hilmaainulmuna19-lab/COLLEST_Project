# COLLEST — Data Dictionary (db_collest)

Engine: MySQL (XAMPP), InnoDB, `utf8mb4_unicode_ci`. Seluruh kolom `NOT NULL` kecuali tertulis *nullable*.
Semua tabel utama memiliki `created_at` dan `updated_at` (`TIMESTAMP`, otomatis) kecuali dinyatakan lain.
Total: **18 tabel**.

Legenda: **PK** primary key · **FK** foreign key · **UK** unique · **CK** check constraint

---

## 1. Kelompok Pengguna

### `users`
Akun pengguna. Menggantikan array `USERS` yang di-hardcode di `js/shared/auth.js`.

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED AUTO_INCREMENT | PK | |
| username | VARCHAR(30) | UK | Dipakai untuk login (sesuai form login saat ini). Huruf kecil. |
| email | VARCHAR(120) | UK | Tidak boleh terdaftar dua kali (syarat brief G). |
| nim | VARCHAR(20) | UK | 5–20 digit angka (validasi yang sudah ada di `events.js`). Satu NIM = satu akun. |
| full_name | VARCHAR(100) | | Nama tampil, juga dipakai untuk inisial avatar. |
| password_hash | VARCHAR(255) | | Hash (werkzeug / bcrypt). Tidak pernah menyimpan password asli. |
| role | ENUM('user','organizer') | | Default `user`. `organizer` mengakses `admin.html`. |
| is_active | TINYINT(1) | | Default 1. Menonaktifkan akun tanpa menghapus data. |

Relasi: 1 user → banyak `applications`, `vendor_orders`, `rundowns`, `activity_logs`; 1 organizer → banyak `events` (created_by).

---

## 2. Kelompok Event & Kepanitiaan

### `event_categories`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| name | VARCHAR(40) | UK | `Teknologi, Musik, Expo, Lomba, Workshop` (nilai yang dipakai ilustrasi SVG di `events.js`). |
| display_name | VARCHAR(60) | | Label di dropdown, mis. "Expo & Bisnis". |

### `events`
Menggantikan `SEED_EVENTS` dan `eventStore`.

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| category_id | INT UNSIGNED | FK → event_categories.id | `ON DELETE RESTRICT` |
| created_by | INT UNSIGNED | FK → users.id | *nullable*, `ON DELETE SET NULL` |
| title | VARCHAR(150) | | |
| organizer_name | VARCHAR(100) | | Teks bebas (mis. "UKM Musik"). Tidak dibuat tabel sendiri karena website tidak memiliki entitas organisasi. |
| location | VARCHAR(200) | | |
| starts_on | DATE | | Tanggal pelaksanaan (`startsAt`). |
| start_time | TIME | | *nullable*. Menggantikan teks `'14.00 - 22.00 WIB'`. |
| end_time | TIME | | *nullable*. |
| registration_deadline | DATE | | |
| status | ENUM('published','closed') | | Sesuai toggle Buka/Tutup di admin. |
| description | TEXT | | *nullable* |

Constraint: **CK** `registration_deadline <= starts_on` (aturan yang sudah ada di `admin-panel.js`). `end_time > start_time` bila keduanya terisi.
Aturan turunan (tidak disimpan): event dianggap **terbuka** jika `status='published'` AND `registration_deadline >= CURDATE()` (setara `isEventOpen()`).
Index: `(status, registration_deadline)`, `(category_id)`, `FULLTEXT(title, location, organizer_name)` untuk pencarian.

### `committee_divisions`
Peluang kepanitiaan tingkat divisi (blok "Kebutuhan panitia" di kartu event).

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| event_id | INT UNSIGNED | FK → events.id | `ON DELETE CASCADE` |
| name | VARCHAR(100) | | UK gabungan `(event_id, name)` |
| description | VARCHAR(300) | | *nullable* |
| slots | SMALLINT UNSIGNED | | *nullable*. Kuota orang (`slots`). |
| sort_order | SMALLINT | | Urutan tampil. |

### `committee_roles`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| division_id | INT UNSIGNED | FK → committee_divisions.id | `ON DELETE CASCADE` |
| name | VARCHAR(80) | | Mis. "MC", "Pengatur Rundown". UK gabungan `(division_id, name)`. |

### `role_benefits`
Benefit per peran (badge "Fee Rp150.000", "Sertifikat pengalaman"). Dipisah agar 1NF terpenuhi (sebelumnya array `benefits[]`).

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| role_id | INT UNSIGNED | FK → committee_roles.id | `ON DELETE CASCADE` |
| benefit_text | VARCHAR(120) | | Badge bergaya "fee" tetap ditentukan UI dari awalan teks "Fee", sama seperti sekarang. |
| sort_order | SMALLINT | | |

### `applications`
Pendaftaran kepanitiaan (menggantikan `registrationLog`).

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| code | VARCHAR(12) | UK | Kode bukti `COL-XXXXX` yang ditampilkan di layar sukses. |
| user_id | INT UNSIGNED | FK → users.id, **UK** | `ON DELETE CASCADE`. **UK tunggal pada user_id = aturan "satu akun hanya satu event"** (dipertahankan sesuai keputusan Anda). Untuk melonggarkan nanti cukup ubah menjadi UK `(user_id, role_id)`. |
| role_id | INT UNSIGNED | FK → committee_roles.id | `ON DELETE RESTRICT`. Divisi dan event diturunkan lewat join, tidak disimpan ulang (menjaga 3NF). |
| reason | TEXT | | Alasan bergabung (wajib). |
| status | ENUM('pending','accepted','rejected') | | Default `pending`. **Fitur baru** (brief E.3). |
| reviewed_by | INT UNSIGNED | FK → users.id | *nullable*, `ON DELETE SET NULL` |
| reviewed_at | DATETIME | | *nullable* |

Aturan di lapisan aplikasi: hanya role `user` yang boleh mendaftar; event harus terbuka; jumlah `accepted` tidak melebihi `slots` divisi (hanya divalidasi saat admin menerima).
Catatan: pendaftaran dibuat `ON DELETE CASCADE` dari user, tetapi **menghapus event** dengan pendaftar akan ditolak (`RESTRICT` pada role) — admin diminta menutup event, bukan menghapus. Lihat "Pertanyaan terbuka".

---

## 3. Kelompok Vendor

### `vendor_categories`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| name | VARCHAR(60) | UK | `Konsumsi / Catering`, `Sound System & Lighting`, `Panggung & Tenda`, `Fotografi & Dokumentasi`. |
| hint | VARCHAR(80) | | *nullable*. Teks kecil di finder ("makanan & snack"). |

### `service_areas`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| name | VARCHAR(40) | UK | `Depok, Jakarta, Bogor, Tangerang Selatan, Bekasi` (pilihan chip di finder). |

### `vendor_service_areas` (Many-to-Many)
| Kolom | Tipe | Kunci |
|---|---|---|
| vendor_id | INT UNSIGNED | PK, FK → vendors.id (`CASCADE`) |
| area_id | INT UNSIGNED | PK, FK → service_areas.id (`CASCADE`) |

Vendor dengan "Seluruh Jabodetabek" diberi kelima area. Ini menggantikan pencocokan teks `v.area.includes()` dan pengecualian regex `jabodetabek`.
Catatan: sebagian teks lama lebih rinci (mis. "Jakarta Selatan"); setelah dinormalisasi tampil sebagai "Jakarta".

### `vendors`
Menggantikan `VENDORS` di `vendors-data.js`.

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| slug | VARCHAR(40) | UK | ID lama (`v-catering-01`, dst.) dipertahankan agar keranjang dan tombol di frontend tidak berubah. |
| category_id | INT UNSIGNED | FK → vendor_categories.id | `RESTRICT` |
| name | VARCHAR(120) | | |
| owner_name | VARCHAR(80) | | |
| address | VARCHAR(255) | | |
| ready_hours | VARCHAR(150) | | Teks jam ready. |
| pricing_model | VARCHAR(100) | | "Per paket / per porsi", dsb. |
| terms | TEXT | | Syarat (min. booking, DP, dll). |
| default_specs | TEXT | | Template spesifikasi awal di form pesanan (`defaultSpecs`). |
| is_active | TINYINT(1) | | Default 1. Vendor nonaktif tidak tampil di katalog. |

Website tidak menampilkan nomor kontak vendor (semua pemesanan lewat Admin), jadi **tidak ada kolom kontak vendor**; ditambahkan hanya bila Anda memintanya.

### `vendor_specs`
Butir spesifikasi (`specs[]`) yang tampil sebagai bullet di detail vendor.

| Kolom | Tipe | Kunci |
|---|---|---|
| id | INT UNSIGNED | PK |
| vendor_id | INT UNSIGNED | FK → vendors.id (`CASCADE`) |
| spec_text | VARCHAR(255) | |
| sort_order | SMALLINT | |

### `vendor_packages` (Vendor Services)
Menggantikan `prices[]`.

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| vendor_id | INT UNSIGNED | FK → vendors.id | `CASCADE` |
| label | VARCHAR(150) | | Nama layanan/paket. |
| price | DECIMAL(12,0) | | Rupiah. CK `price >= 0`. |
| unit | VARCHAR(30) | | `box, orang, paket, hari, jam, unit/hari, kursi/hari`. |
| note | VARCHAR(300) | | *nullable* |
| is_overtime | TINYINT(1) | | Default 0. Menggantikan filter regex `/^overtime/` di finder. |
| is_available | TINYINT(1) | | Default 1. Ketersediaan layanan (brief B.7). |
| sort_order | SMALLINT | | Urutan = indeks paket di dropdown. |

### `vendor_orders` (Vendor Inquiries)
Satu pesanan = satu pengiriman pesan (bisa mencakup beberapa vendor). Dicatat saat user menekan Kirim; tautan WhatsApp tetap dibuka seperti sekarang.

| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| code | VARCHAR(14) | UK | Mis. `ORD-20261208-A1B2`. |
| user_id | INT UNSIGNED | FK → users.id | `RESTRICT` |
| rundown_id | INT UNSIGNED | FK → rundowns.id | *nullable*, `SET NULL`. Terisi jika checkbox "sertakan rundown" aktif. |
| event_name | VARCHAR(150) | | *nullable*. Teks bebas seperti form saat ini. |
| event_location | VARCHAR(200) | | *nullable* |
| event_date | DATE | | |
| start_time | TIME | | |
| end_time | TIME | | CK `end_time > start_time` (validasi yang sudah ada). |
| participants | INT UNSIGNED | | CK `>= 1` |
| punctuality | ENUM('strict','tolerant','flexible') | | Sama dengan konstanta `PUNCTUALITY`. |
| status | ENUM('sent','contacted','confirmed','cancelled') | | Default `sent`. Dikelola admin. Status komunikasi (brief B.8). |
| admin_notes | TEXT | | *nullable* |
| sent_at | DATETIME | | |

### `vendor_order_items`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| order_id | INT UNSIGNED | FK → vendor_orders.id | `CASCADE`. UK `(order_id, vendor_id)`. |
| vendor_id | INT UNSIGNED | FK → vendors.id | `RESTRICT` |
| package_id | INT UNSIGNED | FK → vendor_packages.id | `RESTRICT` |
| price_snapshot | DECIMAL(12,0) | | Harga saat dipesan. **Bukan redundansi:** harga paket bisa berubah, riwayat pesanan harus tetap. |
| specs | TEXT | | Spesifikasi kebutuhan (diedit user). |
| notes | TEXT | | *nullable* |

Aturan "satu vendor per kategori dalam satu pesanan" divalidasi di API (kategori diturunkan dari vendor; tidak disimpan ulang agar 3NF terjaga).

---

## 4. Kelompok Rundown

### `rundowns`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| user_id | INT UNSIGNED | FK → users.id | `CASCADE`. Pemilik rundown. |
| event_id | INT UNSIGNED | FK → events.id | **nullable** (keputusan ★: opsional), `SET NULL`. |
| title | VARCHAR(150) | | Default "Rundown Acara". |
| start_time | TIME | | Jam mulai acara (`startTime`), dipakai juga di form vendor. |

Frontend saat ini mengelola **satu** rundown; API `GET /api/rundowns/current` mengembalikan rundown terakhir diubah milik user.

### `rundown_sessions`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | INT UNSIGNED | PK | |
| rundown_id | INT UNSIGNED | FK → rundowns.id | `CASCADE` |
| title | VARCHAR(150) | | Nama kegiatan. |
| start_time | TIME | | |
| duration_minutes | SMALLINT UNSIGNED | | CK `> 0`. |
| pic | VARCHAR(100) | | *nullable*. Default tampil "Sie Acara". |

Jam selesai **tidak disimpan**: `start_time + duration_minutes` (menghindari data turunan). Urutan = `ORDER BY start_time`. Logika "sesi setelahnya ikut bergeser" tetap dijalankan frontend/`rundown-store.js` lalu disimpan sekaligus (replace-all per rundown).
Tanggal kegiatan tidak ada karena rundown saat ini berbasis jam saja; tanggal diambil dari `events.starts_on` bila rundown terhubung ke event.

---

## 5. Kelompok Sistem

### `activity_logs`
| Kolom | Tipe | Kunci | Keterangan |
|---|---|---|---|
| id | BIGINT UNSIGNED | PK | |
| user_id | INT UNSIGNED | FK → users.id | *nullable*, `SET NULL` |
| action | VARCHAR(40) | | `event.create`, `event.close`, `application.accept`, `vendor_order.status`, dst. |
| entity_type | VARCHAR(30) | | |
| entity_id | INT UNSIGNED | | *nullable* |
| description | VARCHAR(255) | | |
| created_at | DATETIME | | Tidak ada `updated_at` (log tidak diubah). |

---

## 6. Ringkasan Relasi

| Relasi | Jenis |
|---|---|
| users → applications / vendor_orders / rundowns / activity_logs / events | One-to-Many |
| users → applications (hanya satu per user) | One-to-One secara efektif (UK `user_id`) |
| event_categories → events | One-to-Many |
| events → committee_divisions → committee_roles → role_benefits | One-to-Many berantai |
| committee_roles → applications | One-to-Many |
| events → rundowns | One-to-Many (opsional di sisi rundown) |
| rundowns → rundown_sessions | One-to-Many |
| vendor_categories → vendors → vendor_packages / vendor_specs | One-to-Many |
| vendors ↔ service_areas | **Many-to-Many** via `vendor_service_areas` |
| vendor_orders ↔ vendors | **Many-to-Many** via `vendor_order_items` (+ atribut paket, harga, spesifikasi) |
| rundowns → vendor_orders | One-to-Many (opsional) |

## 7. Normalisasi

- **1NF:** semua list di kode lama (`divisions[]`, `roles[]`, `benefits[]`, `prices[]`, `specs[]`, string area) dipecah menjadi tabel/baris; tidak ada kolom berisi banyak nilai.
- **2NF:** semua tabel memakai PK surrogate tunggal, kecuali dua tabel pivot (`vendor_service_areas`) yang tidak punya atribut non-kunci.
- **3NF:** tidak ada atribut non-kunci yang bergantung pada atribut non-kunci lain. Contohnya: `applications` tidak menyimpan `event_id`/`division`, `vendor_order_items` tidak menyimpan `category`, `rundown_sessions` tidak menyimpan jam selesai.
- **Duplikasi yang disengaja:** hanya `price_snapshot` (riwayat harga).

## 8. Pertanyaan terbuka (tidak menghalangi Tahap 3)

1. **Hapus event yang sudah punya pendaftar:** usulan saya ditolak dan admin diminta menutup event (data pendaftar aman). Alternatif `CASCADE` menghapus pendaftar ikut. Jika tidak dijawab, saya pakai usulan.
2. **Rundown untuk tamu (belum login):** sekarang bisa dipakai tanpa login. Usulan: tamu tetap bisa menyusun rundown (disimpan di browser seperti sekarang), dan baru disimpan ke database setelah login. Jika tidak dijawab, saya pakai usulan.
