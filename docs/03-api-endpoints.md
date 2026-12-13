# COLLEST — Dokumentasi API

Base URL: `http://localhost:5000/api` · Format: JSON · Autentikasi: cookie sesi `collest_session` (HttpOnly, SameSite=Lax).
Frontend memakai `fetch(url, { credentials: "same-origin" })` (atau `"include"` jika frontend di origin lain).

**Respons sukses:** `{ "data": ... }` · **Respons gagal:** `{ "error": { "message": "...", "fields": { "nama_field": "pesan" } } }`
`fields` hanya ada pada error validasi (422) / duplikat (409). Nama field bersarang memakai notasi `divisions[0].roles[1].name`.

| Kode | Arti |
|---|---|
| 400 | Body bukan JSON object |
| 401 | Belum login |
| 403 | Login tetapi tidak berhak (mis. user biasa membuka fitur organizer) |
| 404 | Data tidak ada (juga dipakai untuk data milik orang lain, agar keberadaannya tidak bocor) |
| 409 | Konflik aturan bisnis / duplikat / data masih dipakai |
| 415 | Permintaan tulis tidak memakai `Content-Type: application/json` |
| 422 | Validasi input gagal |
| 429 | Terlalu banyak percobaan login (5 gagal / 5 menit per IP + akun) |
| 503 | Database tidak terjangkau (pesan menjelaskan penyebabnya) |

Akses: **Publik** = siapa saja · **Login** = user atau organizer · **User** = hanya role `user` · **Organizer** = hanya role `organizer`.
Waktu selalu `"HH:MM"`, tanggal `"YYYY-MM-DD"`, harga bilangan bulat Rupiah.

## 1. Auth & akun
| Method & path | Akses | Fungsi |
|---|---|---|
| `POST /auth/register` | Publik | Daftar akun (`username, email, nim, full_name, password`). Role selalu `user`. Langsung login. 409 bila username/email/NIM sudah ada. |
| `POST /auth/login` | Publik | `{username, password, role}`; `role` wajib: `user` (Mahasiswa) atau `organizer` (Panitia). Username boleh diganti email. Role dicocokkan dengan kolom `users.role`: 422 bila `role` kosong/tidak dikenal, 401 bila username/kata sandi salah, 403 bila kata sandi benar tetapi role tidak sesuai akun (tidak ada sesi yang dibuat). Percobaan gagal, termasuk role salah, dihitung pada pembatasan login (429). |
| `POST /auth/logout` | Publik | Hapus sesi. |
| `GET /auth/me` | Publik | Akun saat ini, atau `data: null` bila belum login. |
| `PUT /users/me` | Login | Ubah `full_name` dan `email`. (NIM dan username tidak bisa diubah.) |
| `PUT /users/me/password` | Login | `{current_password, new_password}` (min. 8 karakter). |
| `GET /admin/users?role=&q=` | Organizer | Daftar akun. |
| `PATCH /admin/users/{id}` | Organizer | Ubah `role` / `is_active`. Tidak bisa mengubah akun sendiri. |

## 2. Event & kepanitiaan
| Method & path | Akses | Fungsi |
|---|---|---|
| `GET /events?q=&category=&open=1` | Publik | Daftar event beserta `divisions → roles → benefits`, `is_open`, dan `accepted_count` per divisi. Organizer juga mendapat `total_applications`. `category` = nama atau id. |
| `GET /events/{id}` | Publik | Satu event. |
| `POST /events` | Organizer | Buat event + struktur kepanitiaan (lihat contoh). |
| `PUT /events/{id}` | Organizer | Ubah event. Divisi/peran yang menyertakan `id` diperbarui, tanpa `id` dibuat baru, yang tidak dikirim dihapus. Menghapus divisi/peran yang sudah punya pendaftar → 409 (seluruh perubahan dibatalkan). |
| `PATCH /events/{id}/status` | Organizer | `{status: "published" \| "closed"}` |
| `DELETE /events/{id}` | Organizer | 409 bila sudah punya pendaftar (tutup saja). |

```json
{ "title": "Seminar AI", "category": "Teknologi", "organizer_name": "HMIF", "location": "Aula A",
  "starts_on": "2027-03-10", "registration_deadline": "2027-03-01", "start_time": "09:00", "end_time": "12:00",
  "status": "published", "description": "…",
  "divisions": [ { "name": "Acara", "slots": 2, "description": "…",
                   "roles": [ { "name": "MC", "benefits": ["Fee Rp100.000"] }, "Moderator" ] } ] }
```

## 3. Pendaftaran kepanitiaan
| Method & path | Akses | Fungsi |
|---|---|---|
| `POST /applications` | User | `{role_id, reason}`. Event harus terbuka; satu akun hanya satu pendaftaran. Mengembalikan kode `COL-XXXXX`. |
| `GET /applications/me` | Login | Pendaftaran milik sendiri atau `null`. |
| `DELETE /applications/me` | Login | Batalkan (hanya yang masih `pending`). |
| `GET /admin/applications?event_id=&status=&q=` | Organizer | Semua pendaftar. |
| `PATCH /admin/applications/{id}` | Organizer | `{status: "pending"\|"accepted"\|"rejected"}`. `accepted` ditolak (409) bila kuota divisi penuh. |
| `DELETE /admin/applications/{id}` | Organizer | Hapus pendaftaran. |

## 4. Vendor & referensi
| Method & path | Akses | Fungsi |
|---|---|---|
| `GET /vendors?category=&area=&q=` | Publik | Vendor aktif + `packages`, `specs`, `areas`. `category` nama/id, `area` nama. Organizer: `include_inactive=1` dan paket tak tersedia ikut tampil. |
| `GET /vendors/{id atau slug}` | Publik | Mis. `/vendors/v-catering-01`. |
| `POST /vendors` | Organizer | Buat vendor (`category_id, name, owner_name, address, ready_hours, pricing_model, terms, default_specs, is_active, area_ids[], specs[], packages[]`). Slug dibuat otomatis. |
| `PUT /vendors/{id}` | Organizer | Ubah vendor. Paket yang dihapus tetapi pernah dipesan → hanya ditandai `is_available=false`. |
| `PATCH /vendors/{id}/active` | Organizer | `{is_active}` |
| `DELETE /vendors/{id}` | Organizer | 409 bila pernah dipesan (nonaktifkan saja). |
| `GET /event-categories` · `/vendor-categories` · `/service-areas` | Publik | Daftar referensi. |
| `POST` · `PUT /{id}` · `DELETE /{id}` pada ketiga alamat di atas | Organizer | CRUD referensi. Hapus → 409 bila masih dipakai. |

## 5. Pesanan vendor
| Method & path | Akses | Fungsi |
|---|---|---|
| `POST /vendor-orders` | Login | Catat pesanan: `event_name, event_location, event_date, start_time, end_time, participants, punctuality (strict\|tolerant\|flexible), rundown_id?, items:[{vendor_id, package_id, specs, notes}]`. Satu vendor per kategori; harga dicatat sebagai `price`. |
| `GET /vendor-orders/me` | Login | Pesanan sendiri. |
| `GET /vendor-orders/{id}` | Login | Pemilik atau organizer. |
| `PATCH /vendor-orders/{id}/cancel` | Login | Batalkan pesanan sendiri yang masih `sent`. |
| `GET /admin/vendor-orders?status=` | Organizer | Semua pesanan. |
| `PATCH /admin/vendor-orders/{id}` | Organizer | `{status: sent\|contacted\|confirmed\|cancelled, admin_notes}` |
| `DELETE /admin/vendor-orders/{id}` | Organizer | Hapus pesanan. |

## 6. Rundown
Semua butuh login dan hanya menyentuh rundown milik sendiri.
| Method & path | Fungsi |
|---|---|
| `GET /rundowns` | Semua rundown sendiri. |
| `GET /rundowns/current` | Rundown yang terakhir diubah (atau `null`). Ini yang dipakai halaman Rundown dan Vendor. |
| `GET /rundowns/{id}` | Satu rundown. |
| `POST /rundowns` | `{title?, start_time, event_id?, sessions:[{title, start_time, duration_minutes, pic?}]}` |
| `PUT /rundowns/{id}` | Ganti isi rundown (seluruh sesi diganti dalam satu transaksi). |
| `DELETE /rundowns/{id}` | Hapus. |

Respons berisi `sessions` terurut menurut `start_time`, `end_time` tiap sesi, `total_minutes`, dan `end_time` rundown.
Logika "sesi berikutnya bergeser otomatis" tetap di frontend (`rundown-store.js`); server memvalidasi, mengurutkan, dan menyimpan.
Organizer: `GET /admin/rundowns?event_id=` melihat rundown yang terhubung ke suatu event.

## 7. Admin
| Method & path | Akses | Fungsi |
|---|---|---|
| `GET /admin/stats` | Organizer | Ringkasan: event buka/tutup, pendaftaran per status, vendor, pesanan per status, pengguna, rundown. |
| `GET /admin/activity-logs?limit=50` | Organizer | Log aktivitas (maks. 200). |
| `GET /health` | Publik | Cek server dan koneksi database. |

## 8. Keamanan yang diterapkan
- Password: hash Werkzeug (scrypt); tidak pernah dikirim ke klien. Panjang minimal 8.
- Semua query memakai parameter `%s`; pencarian `LIKE` meng-escape `%` dan `_`.
- Role dibatasi di server pada setiap rute; role tidak pernah diterima dari klien saat registrasi.
- Akun dibaca dari database pada tiap request, sehingga akun nonaktif / role yang diubah langsung berlaku.
- Pembatasan percobaan login, `session.clear()` saat login (anti session fixation), cookie HttpOnly + SameSite=Lax, dan permintaan tulis wajib `application/json` (menahan CSRF).
- Error database tidak membocorkan detail ke klien saat `FLASK_DEBUG=0`; detail hanya di log server.
- Kredensial dan `SECRET_KEY` dibaca dari `.env` (tidak ada di kode; `.env` ada di `.gitignore`).
- Pembatasan percobaan login disimpan di memori proses: cukup untuk server lokal/satu proses, perlu Redis atau sejenisnya bila dipasang multi-proses.
