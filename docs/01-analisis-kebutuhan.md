# COLLEST — Analisis Kebutuhan Database

Hasil audit source code `Collest-Project-revised-v5_1.zip` (5 halaman HTML, 15 file JS, 7 file CSS, `server.js`, `package.json`, README). Tidak ada file website yang diubah.

## 1. Kondisi saat ini
- Prototipe **100% frontend**: tidak ada `fetch()` ke server. `server.js` hanya static file server (Node `http`), jadi tidak ada logika backend yang harus dimigrasi.
- Data tersimpan di localStorage (`collest:v1:*`) atau di-hardcode di JS: `events-store.js`, `vendors-data.js`, `auth.js`, `rundown-store.js`.

## 2. Fitur per halaman
| Halaman | Fitur | Sumber data sekarang |
|---|---|---|
| index.html | Hero, pencarian cepat, dialog login, menu akun | `auth.js` (hardcode) |
| events.html | Kartu event geser, filter kategori/kata kunci, divisi/peran/benefit, daftar kepanitiaan | `events-store.js` (2 seed + localStorage) |
| vendors.html | Katalog 10 vendor / 30 paket, finder (kebutuhan, harga, area), keranjang satu vendor per jenis, pesan via WhatsApp, lampiran rundown | `vendors-data.js`, keranjang di localStorage |
| rundown.html | Susun sesi (jam, durasi, PIC), sesi menyambung otomatis, salin teks | localStorage |
| admin.html | Statistik, tabel pendaftar, tabel event, buka/tutup, hapus, tambah event | localStorage |

## 3. Hak akses
| | Tamu | User | Organizer |
|---|---|---|---|
| Lihat event/vendor/rundown | ✅ | ✅ | ✅ |
| Daftar kepanitiaan | ❌ | ✅ | ❌ |
| Area Organizer (admin.html) | ❌ | ❌ | ✅ |

## 4. Bagian dummy / statis
Login hardcode (password plaintext, sesi bisa dipalsukan, pengecekan role hanya di klien); vendor statis; pendaftaran hanya terlihat di browser yang sama; pesanan vendor hanya lewat `wa.me` tanpa catatan; kategori event di-hardcode di HTML.

## 5. Keputusan yang disepakati
| # | Keputusan |
|---|---|
| 1 | Rundown opsional terhubung ke event (`event_id` nullable) |
| 2 | Pesanan vendor tetap dikirim via WhatsApp **dan** disimpan di database |
| 3 | Tambah modal "Daftar" di `index.html` (gaya sama dengan dialog login) |
| 4 | Dua role: `user` dan `organizer` |
| 5 | Aturan "satu akun satu event" dipertahankan (UK `applications.user_id`) |
| 6 | Struktur folder dipindah ke `frontend/` + `backend/` + `database/` (dilakukan di Tahap 7) |
| 7 | Admin mendapat fitur edit event penuh |

## 6. Pemetaan brief → tabel
| Entitas di brief | Realisasi | Catatan |
|---|---|---|
| Users | `users` | + registrasi, NIM |
| Events | `events`, `event_categories` | |
| Committee Opportunities | `committee_divisions`, `committee_roles`, `role_benefits` | Di website peluang = divisi/peran dalam event |
| Applications | `applications` | + status seleksi (baru) |
| Vendors | `vendors`, `vendor_specs`, `service_areas`, `vendor_service_areas` | |
| Vendor Categories | `vendor_categories` | |
| Vendor Services | `vendor_packages` | |
| Vendor Inquiries | `vendor_orders`, `vendor_order_items` | |
| Rundown | `rundowns`, `rundown_sessions` | |
| Activity Logs | `activity_logs` | |

## 7. Perubahan UI yang akan dibutuhkan (tahap berikutnya)
Dibatasi pada hal yang diminta brief atau diperlukan agar fitur tersambung ke database, dengan gaya visual yang sama:
1. Modal **Daftar akun** di `index.html`.
2. `admin.html`: tombol **Edit event**, kolom/aksi **status pendaftaran** (terima/tolak), serta bagian **Vendor & Pesanan Vendor** (kelola vendor, ubah status pesanan). Statistik menjadi berasal dari database.
3. Pemanggilan `eventStore`, `loadRundown/saveRundown`, `VENDORS`, dan login diganti ke API; beberapa fungsi menjadi `async`.

Tidak ada fitur pembayaran, notifikasi, atau AI generator.
