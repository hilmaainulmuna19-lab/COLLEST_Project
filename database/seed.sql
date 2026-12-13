-- ============================================================================
--  COLLEST  -  database/seed.sql
--  Data awal untuk db_collest. Jalankan SETELAH schema.sql:
--      mysql -u root db_collest < seed.sql
--
--  Sumber data ASLI dari website: event (events-store.js), vendor + paket + spesifikasi
--  (vendors-data.js), dua akun demo (auth.js), rundown contoh (STARTER di rundown.js).
--  Data DUMMY tambahan untuk pengujian ditandai "DUMMY": akun mahasiswa lain,
--  pendaftaran, pesanan vendor, rundown event, dan log aktivitas.
--
--  Akun demo (password sama dengan yang tertulis di README, tetapi kini berupa hash):
--      panitia   / panitia123   (organizer)
--      mahasiswa / collest123   (user, belum punya pendaftaran sehingga bisa dipakai menguji)
--      akun DUMMY lain           / collest123
--  Email akun adalah alamat fiktif (domain .test).
--  Skrip ini mengosongkan isi semua tabel dulu, jadi aman dijalankan berulang.
-- ============================================================================
USE db_collest;
SET NAMES utf8mb4;
-- Kosongkan data lama (dari anak ke induk, memakai DELETE agar tidak bergantung pada FOREIGN_KEY_CHECKS,
-- lalu nomor otomatis diulang dari 1 supaya ID di bawah selalu sama).
DELETE FROM activity_logs;
DELETE FROM vendor_order_items;
DELETE FROM vendor_orders;
DELETE FROM rundown_sessions;
DELETE FROM rundowns;
DELETE FROM vendor_service_areas;
DELETE FROM vendor_specs;
DELETE FROM vendor_packages;
DELETE FROM vendors;
DELETE FROM service_areas;
DELETE FROM vendor_categories;
DELETE FROM applications;
DELETE FROM role_benefits;
DELETE FROM committee_roles;
DELETE FROM committee_divisions;
DELETE FROM events;
DELETE FROM event_categories;
DELETE FROM users;
ALTER TABLE activity_logs AUTO_INCREMENT = 1;
ALTER TABLE vendor_order_items AUTO_INCREMENT = 1;
ALTER TABLE vendor_orders AUTO_INCREMENT = 1;
ALTER TABLE rundown_sessions AUTO_INCREMENT = 1;
ALTER TABLE rundowns AUTO_INCREMENT = 1;
ALTER TABLE vendor_service_areas AUTO_INCREMENT = 1;
ALTER TABLE vendor_specs AUTO_INCREMENT = 1;
ALTER TABLE vendor_packages AUTO_INCREMENT = 1;
ALTER TABLE vendors AUTO_INCREMENT = 1;
ALTER TABLE service_areas AUTO_INCREMENT = 1;
ALTER TABLE vendor_categories AUTO_INCREMENT = 1;
ALTER TABLE applications AUTO_INCREMENT = 1;
ALTER TABLE role_benefits AUTO_INCREMENT = 1;
ALTER TABLE committee_roles AUTO_INCREMENT = 1;
ALTER TABLE committee_divisions AUTO_INCREMENT = 1;
ALTER TABLE events AUTO_INCREMENT = 1;
ALTER TABLE event_categories AUTO_INCREMENT = 1;
ALTER TABLE users AUTO_INCREMENT = 1;

START TRANSACTION;

-- ---------------------------------------------------------------------------
-- Pengguna
-- ---------------------------------------------------------------------------
INSERT INTO users (id, username, email, nim, full_name, password_hash, role) VALUES
  (1, 'panitia',   'siti.rahma@collest.test',       '2210512034', 'Siti Rahma',     'scrypt:32768:8:1$2oohCfm9ezkw78Fm$31639da3579051edd062d75dc846edc67d1c73fb147f75c3106d67f2e5e7d4eb188e8468fb26838fac4c11a8f01f361213774b9736babd70d6b7d1a9587904bd', 'organizer'),
  (2, 'mahasiswa', 'budi.santoso@collest.test',     '2210512001', 'Budi Santoso',   'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user'),
  -- DUMMY
  (3, 'andini.putri',     'andini.putri@collest.test',     '2210512015', 'Andini Putri',     'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user'),
  (4, 'raka.pratama',     'raka.pratama@collest.test',     '2210512022', 'Raka Pratama',     'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user'),
  (5, 'nadia.salsabila',  'nadia.salsabila@collest.test',  '2210512048', 'Nadia Salsabila',  'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user'),
  (6, 'fajar.ramadhan',   'fajar.ramadhan@collest.test',   '2210512057', 'Fajar Ramadhan',   'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user'),
  (7, 'intan.permata',    'intan.permata@collest.test',    '2210512063', 'Intan Permata',    'scrypt:32768:8:1$vDoipIfGfE1CAYN7$55051990c61c0cc00567e54f667e0e05fff2b02ca3bbcc1bd15266c99ec85bffc4564e6abd265acd5ff75f39c9791b610d7cc656ebeba5f21127c2056c9b8db1', 'user');

-- ---------------------------------------------------------------------------
-- Kategori event (pilihan dropdown di events.html dan admin.html)
-- ---------------------------------------------------------------------------
INSERT INTO event_categories (id, name, display_name) VALUES
  (1, 'Teknologi', 'Teknologi'),
  (2, 'Musik',     'Musik'),
  (3, 'Expo',      'Expo & Bisnis'),
  (4, 'Lomba',     'Lomba'),
  (5, 'Workshop',  'Workshop');

-- Event (dari SEED_EVENTS di events-store.js). created_by = 1 (akun panitia)
INSERT INTO events (id, category_id, created_by, title, organizer_name, location, starts_on, start_time, end_time, registration_deadline, status, description) VALUES
  (1, 2, 1, 'Campus Music Fest Vol. 3', 'UKM Musik', 'Lapangan Utama Kampus B, Depok', '2026-12-20', '14:00:00', '22:00:00', '2026-12-05', 'published', 'Festival musik kampus dengan 8 band mahasiswa dan 1 guest star. Target pengunjung 1.000 orang.'),
  (2, 3, 1, 'Bazaar UMKM & Expo Kewirausahaan', 'BEM Fakultas Ekonomi', 'Gedung Serbaguna Kampus C, Depok', '2027-01-10', '09:00:00', '17:00:00', '2026-12-20', 'published', 'Expo bisnis mahasiswa dan bazaar 40 stan UMKM lokal, dilengkapi talkshow kewirausahaan.');

-- Divisi kepanitiaan (peluang kepanitiaan tingkat divisi)
INSERT INTO committee_divisions (id, event_id, name, description, slots, sort_order) VALUES
  (1, 1, 'Divisi Panggung', 'Memandu penampil di atas panggung dan menjaga jadwal tampil tiap band.', 4, 1),
  (2, 1, 'Divisi Koordinasi Penampil', 'Mengatur antrean band di backstage dan koordinasi check sound.', 2, 2),
  (3, 2, 'Divisi Talkshow', 'Memandu talkshow dan mengatur transisi antar sesi pembicara.', 3, 1),
  (4, 2, 'Divisi Panggung Bazaar', 'Mengisi hiburan dan pengumuman di panggung bazaar sepanjang hari.', 2, 2);

-- Peran per divisi
INSERT INTO committee_roles (id, division_id, name) VALUES
  (1, 1, 'MC'),
  (2, 1, 'Pengatur Rundown'),
  (3, 2, 'MC'),
  (4, 2, 'Pengatur Rundown'),
  (5, 3, 'MC'),
  (6, 3, 'Pengatur Rundown'),
  (7, 4, 'MC'),
  (8, 4, 'Pengatur Rundown');

-- Benefit per peran
INSERT INTO role_benefits (role_id, benefit_text, sort_order) VALUES
  (1, 'Fee Rp150.000', 1),
  (1, 'Sertifikat pengalaman', 2),
  (2, 'Fee Rp150.000', 1),
  (2, 'Konsumsi hari-H', 2),
  (3, 'Sertifikat Panitia', 1),
  (4, 'Fee Rp100.000', 1),
  (4, 'Sertifikat Panitia', 2),
  (5, 'Fee Rp150.000', 1),
  (5, 'Sertifikat pengalaman', 2),
  (6, 'Sertifikat pengalaman', 1),
  (6, 'Makan siang', 2),
  (7, 'Fee Rp100.000', 1),
  (7, 'Konsumsi hari-H', 2),
  (8, 'Fee Rp100.000', 1),
  (8, 'Sertifikat Panitia', 2);

-- Kategori vendor
INSERT INTO vendor_categories (id, name, hint) VALUES
  (1, 'Konsumsi / Catering', 'makanan & snack'),
  (2, 'Sound System & Lighting', 'audio & lampu'),
  (3, 'Panggung & Tenda', 'stage, tenda, kursi'),
  (4, 'Fotografi & Dokumentasi', 'foto, video, drone');

-- Area layanan (pilihan chip di finder vendors.html)
INSERT INTO service_areas (id, name) VALUES
  (1, 'Depok'),
  (2, 'Jakarta'),
  (3, 'Bogor'),
  (4, 'Tangerang Selatan'),
  (5, 'Bekasi');

-- Vendor
INSERT INTO vendors (id, slug, category_id, name, owner_name, address, ready_hours, pricing_model, terms, default_specs) VALUES
  (1, 'v-catering-01', 1, 'Dapur Kampus Catering', 'Bu Rina', 'Jl. Margonda Raya No. 45, Beji, Kota Depok, Jawa Barat', 'Setiap hari, 06.00 - 20.00 WIB', 'Per paket / per porsi', 'Pesan minimal H-3 · DP 30% · Gratis ongkir area Depok untuk pemesanan 100 box ke atas', 'Menu: Nasi Box Spesial (ayam bakar), sambal dipisah.
Dibagikan untuk peserta, panitia, dan pembicara.
Pengantaran ke lokasi acara, mohon konfirmasi jam tiba.'),
  (2, 'v-sound-01', 2, 'Nada Prima Sound & Lighting', 'Pak Dedi', 'Jl. Raya Sawangan No. 12, Pancoran Mas, Kota Depok, Jawa Barat', 'Setiap hari, 07.00 - 23.00 WIB (setup min. 2 jam sebelum acara)', 'Per paket (durasi tertentu) + tambahan per jam', 'Booking minimal H-5 · DP 50% · Pelunasan di hari-H sebelum acara mulai', 'Kebutuhan: sound system untuk seminar dengan 2 pembicara dan sesi tanya jawab.
Butuh 2 mic wireless untuk moderator dan pembicara + 1 mic untuk peserta.
Setup 2 jam sebelum acara dimulai.'),
  (3, 'v-stage-01', 3, 'Panggung Jaya Rental', 'Pak Jaya', 'Jl. Raya Bojongsari No. 88, Bojongsari, Kota Depok, Jawa Barat', 'Setiap hari, pemasangan mulai 06.00 WIB, pembongkaran maks. 23.00 WIB', 'Per hari / per unit', 'Booking minimal H-7 · DP 50% · Ongkir mengikuti jarak (info setelah lokasi dikonfirmasi)', 'Kebutuhan: 1 panggung 4x6 m dan 2 tenda 5x5 m untuk area registrasi.
Pemasangan paling lambat H-1 sore, pembongkaran setelah acara selesai.'),
  (4, 'v-catering-02', 1, 'Warung Bu Tini Catering', 'Bu Tini', 'Jl. Raya Bogor Km 30, Cimanggis, Kota Depok, Jawa Barat', 'Senin - Sabtu, 07.00 - 18.00 WIB', 'Per porsi', 'Pesan minimal H-2 · DP 25% · Pelunasan saat pengantaran', 'Menu: Nasi Kotak Ekonomis, sambal dipisah.
Untuk peserta dan panitia.
Mohon konfirmasi jam tiba di lokasi.'),
  (5, 'v-catering-03', 1, 'Kenyang Jaya Premium Catering', 'Pak Hendra', 'Jl. TB Simatupang No. 8, Pasar Minggu, Jakarta Selatan', 'Setiap hari, 06.00 - 21.00 WIB', 'Per paket / per orang', 'Pesan minimal H-5 · DP 50% · Ongkir dihitung per jarak', 'Paket: Lunch Box Premium untuk pembicara dan tamu undangan.
Mohon dipisah label untuk vegetarian.'),
  (6, 'v-sound-02', 2, 'Studio Gema Audio', 'Mas Raka', 'Jl. Kelapa Dua Wetan No. 3, Ciracas, Jakarta Timur', 'Setiap hari, 08.00 - 22.00 WIB', 'Per paket + tambahan per jam', 'Booking minimal H-3 · DP 40% · Pelunasan H-1', 'Kebutuhan: sound ringan untuk workshop 50 peserta.
Butuh 2 mic wireless dan input laptop.
Setup 1 jam sebelum acara.'),
  (7, 'v-panggung-02', 3, 'Tenda Berkah Event', 'Pak Samsul', 'Jl. Raya Serpong No. 21, Serpong, Tangerang Selatan, Banten', 'Setiap hari, 06.00 - 20.00 WIB', 'Per unit / per hari', 'Booking minimal H-5 · DP 50% · Ongkir mengikuti jarak', 'Kebutuhan: 4 tenda 5 × 5 m dan 200 kursi untuk bazar kampus.
Akses truk dari gerbang belakang kampus.'),
  (8, 'v-sound-03', 2, 'Rajawali Pro Sound & Lighting', 'Pak Anton', 'Jl. Ahmad Yani No. 77, Bekasi Selatan, Kota Bekasi', 'Setiap hari, 24 jam (dengan konfirmasi)', 'Per paket konser', 'Booking minimal H-14 · DP 50% · Pelunasan H-3', 'Kebutuhan: konser outdoor 800 penonton, 4 band.
Panggung 8 × 6 m sudah disiapkan panitia.'),
  (9, 'v-foto-01', 4, 'Lensa Kampus Studio', 'Mas Dimas', 'Jl. Margonda Raya No. 210, Pancoran Mas, Kota Depok', 'Setiap hari, 07.00 - 22.00 WIB', 'Per paket durasi', 'Booking minimal H-7 · DP 30% · Pelunasan H-1', 'Kebutuhan: dokumentasi foto seminar 4 jam.
Mohon sertakan foto bersama panitia dan sesi pembicara.'),
  (10, 'v-foto-02', 4, 'Momen Bazar Dokumentasi', 'Kak Rani', 'Jl. Kalibata Raya No. 18, Pancoran, Jakarta Selatan', 'Senin - Sabtu, 08.00 - 20.00 WIB', 'Per paket acara', 'Booking minimal H-10 · DP 50% · Pelunasan H-2', 'Kebutuhan: dokumentasi bazar UMKM 6 jam.
Fokus pada suasana pengunjung dan booth.');

-- Vendor <-> area layanan ("Seluruh Jabodetabek" = kelima area; "Jakarta Selatan" dipetakan ke "Jakarta")
INSERT INTO vendor_service_areas (vendor_id, area_id) VALUES
  (1, 1),
  (1, 2),
  (1, 3),
  (2, 1),
  (2, 2),
  (2, 3),
  (2, 4),
  (2, 5),
  (3, 1),
  (3, 3),
  (3, 4),
  (3, 2),
  (4, 1),
  (4, 3),
  (5, 2),
  (5, 4),
  (5, 1),
  (6, 2),
  (6, 5),
  (6, 1),
  (7, 4),
  (7, 2),
  (7, 1),
  (8, 5),
  (8, 2),
  (8, 3),
  (9, 1),
  (9, 2),
  (9, 3),
  (9, 4),
  (10, 2),
  (10, 1),
  (10, 5);

-- Spesifikasi vendor
INSERT INTO vendor_specs (vendor_id, spec_text, sort_order) VALUES
  (1, 'Menu ready: ayam bakar, ayam geprek, ayam goreng kremes, rica-rica, nasi kuning', 1),
  (1, 'Bisa request tanpa pedas / porsi vegetarian (informasikan H-3)', 2),
  (1, 'Kapasitas produksi hingga 500 porsi per hari', 3),
  (1, 'Pengantaran dengan mobil boks, bisa diatur sesuai jadwal acara', 4),
  (2, 'Sudah termasuk operator, kabel, dan stand mic', 1),
  (2, 'Bisa tambah live band / DJ set (konfirmasi H-7)', 2),
  (2, 'Genset tersedia untuk acara outdoor (Rp500.000 per acara)', 3),
  (2, 'Gladi resik / soundcheck gratis 1 jam sebelum acara', 4),
  (3, 'Kapasitas panggung maksimal 25 orang', 1),
  (3, 'Tenda aman untuk hujan ringan, dilengkapi pemberat', 2),
  (3, 'Tim pasang 4 orang, estimasi 3 jam untuk panggung + 4 tenda', 3),
  (3, 'Bisa tambah meja lipat dan taplak (Rp25.000 per meja)', 4),
  (4, 'Menu rumahan, bisa request tanpa MSG', 1),
  (4, 'Kapasitas produksi hingga 250 porsi per hari', 2),
  (4, 'Pengantaran dengan motor boks area Depok dan Bogor', 3),
  (5, 'Cocok untuk seminar nasional dan gala dinner', 1),
  (5, 'Chef dan pramusaji disediakan untuk paket buffet', 2),
  (5, 'Menu halal tersertifikasi', 3),
  (6, 'Paket kecil cocok untuk workshop dan rapat besar', 1),
  (6, 'Operator ikut hingga acara selesai', 2),
  (6, 'Boleh sewa tanpa operator dengan potongan 20%', 3),
  (7, 'Kapasitas tenda tersedia hingga 40 unit', 1),
  (7, 'Tim pasang 4 orang, estimasi 2 jam per panggung', 2),
  (7, 'Tersedia backdrop dan meja tambahan', 3),
  (8, 'Cocok untuk konser kampus dan festival musik', 1),
  (8, 'Genset silent 20 kVA termasuk paket konser', 2),
  (8, 'Sudah termasuk gladi bersih', 3),
  (9, 'Hasil foto diedit dasar (warna dan crop)', 1),
  (9, 'File dikirim maksimal 3 hari setelah acara', 2),
  (9, 'Cocok untuk seminar, wisuda, dan acara organisasi', 3),
  (10, 'Cocok untuk bazar, konser, dan festival', 1),
  (10, '2 fotografer bergerak bergantian', 2),
  (10, 'Foto unggulan dikirim H+1 untuk keperluan media sosial', 3);

-- Paket / layanan vendor (harga dalam Rupiah). is_overtime menggantikan filter regex /^overtime/ di finder.
INSERT INTO vendor_packages (vendor_id, label, price, unit, note, is_overtime, sort_order) VALUES
  (1, 'Nasi Box Hemat', 22000, 'box', 'Nasi, ayam goreng, tumis sayur, kerupuk. Min. 50 box.', 0, 1),
  (1, 'Nasi Box Spesial', 30000, 'box', 'Nasi, ayam bakar/geprek, tumisan, buah, air mineral. Min. 50 box.', 0, 2),
  (1, 'Snack Box', 15000, 'box', '2 kue basah + 1 gorengan + air mineral. Min. 50 box.', 0, 3),
  (1, 'Coffee Break', 20000, 'orang', 'Kopi/teh tanpa batas + 2 jajanan. Min. 30 orang.', 0, 4),
  (2, 'Paket A: Indoor s.d. 150 orang (6 jam)', 1500000, 'paket', '2 speaker aktif 15", mixer 12 channel, 2 mic wireless, 2 mic kabel, 1 operator.', 0, 1),
  (2, 'Paket B: Indoor/Outdoor s.d. 500 orang (8 jam)', 3500000, 'paket', '4 speaker aktif + 2 subwoofer, mixer 24 channel, 4 mic wireless, monitor panggung, 2 operator.', 0, 2),
  (2, 'Tambahan Lighting LED Par', 750000, 'paket', '12 lampu LED par + controller.', 0, 3),
  (2, 'Overtime', 200000, 'jam', 'Berlaku jika melebihi durasi paket.', 1, 4),
  (3, 'Panggung 4 x 6 m (tinggi 80 cm)', 1200000, 'hari', 'Termasuk karpet, skirting, dan 1 tangga.', 0, 1),
  (3, 'Tenda Sarnafil 5 x 5 m', 350000, 'unit/hari', 'Rangka besi, atap putih, termasuk pasang bongkar.', 0, 2),
  (3, 'Kursi Futura', 3500, 'kursi/hari', 'Min. 100 kursi.', 0, 3),
  (3, 'Backdrop 3 x 6 m', 450000, 'paket', 'Rangka + banner (desain dari pemesan).', 0, 4),
  (4, 'Nasi Kotak Ekonomis', 17000, 'box', 'Nasi, telur balado, orek tempe, lalapan. Min. 40 box.', 0, 1),
  (4, 'Tumpeng Mini', 45000, 'porsi', 'Untuk acara seremonial. Min. 20 porsi.', 0, 2),
  (4, 'Snack Tradisional', 9000, 'box', '2 jajan pasar + air mineral. Min. 40 box.', 0, 3),
  (5, 'Lunch Box Premium', 48000, 'box', 'Nasi, steak ayam / dori, salad, buah, dessert. Min. 30 box.', 0, 1),
  (5, 'Buffet Prasmanan (s.d. 100 orang)', 65000, 'orang', 'Include meja prasmanan, petugas, dan peralatan. Min. 50 orang.', 0, 2),
  (5, 'Coffee Break Premium', 35000, 'orang', 'Kopi, teh, 3 jenis pastry. Min. 30 orang.', 0, 3),
  (6, 'Paket Mini: ruang kelas s.d. 60 orang (4 jam)', 450000, 'paket', '1 speaker aktif 12", 1 mixer 8 channel, 2 mic wireless, 1 operator.', 0, 1),
  (6, 'Paket Seminar s.d. 200 orang (6 jam)', 1200000, 'paket', '2 speaker aktif 15", mixer 12 channel, 3 mic wireless, 1 operator.', 0, 2),
  (6, 'Tambahan Proyektor + Layar', 350000, 'paket', 'Proyektor 4000 lumens + layar tripod 2 m.', 0, 3),
  (7, 'Tenda Kerucut 5 × 5 m', 300000, 'unit/hari', 'Sudah termasuk pasang dan bongkar.', 0, 1),
  (7, 'Kursi Chitose', 2500, 'kursi/hari', 'Min. 100 kursi.', 0, 2),
  (7, 'Panggung Modular 3 × 6 m', 2200000, 'hari', 'Tinggi 60 cm, karpet, tangga, skirting hitam.', 0, 3),
  (8, 'Paket Konser Outdoor s.d. 1.000 orang (10 jam)', 7500000, 'paket', 'Line array 8 box, 4 subwoofer, mixer digital, 6 mic, lighting moving head, 3 operator.', 0, 1),
  (8, 'Tambahan LED Wall 4 × 3 m', 3500000, 'paket', 'Layar LED indoor/outdoor + operator visual.', 0, 2),
  (9, 'Paket Foto Event 4 jam', 750000, 'paket', '1 fotografer, minimal 150 foto hasil edit, file via Google Drive.', 0, 1),
  (9, 'Paket Foto + Video Highlight 8 jam', 2200000, 'paket', '1 fotografer + 1 videografer, video highlight 2-3 menit.', 0, 2),
  (10, 'Paket Foto Bazar / Festival 6 jam', 1200000, 'paket', '2 fotografer, minimal 300 foto, termasuk foto booth UMKM.', 0, 1),
  (10, 'Tambahan Drone 1 jam', 600000, 'paket', 'Foto dan video udara area acara (butuh izin lokasi).', 0, 2);

-- ---------------------------------------------------------------------------
-- Rundown. #1 = rundown contoh bawaan website (STARTER, milik akun mahasiswa, tanpa event).
-- #2 = DUMMY, rundown Campus Music Fest milik panitia (terhubung ke event 1).
-- ---------------------------------------------------------------------------
INSERT INTO rundowns (id, user_id, event_id, title, start_time) VALUES
  (1, 2, NULL, 'Rundown Acara',                '09:00:00'),
  (2, 1, 1,    'Rundown Campus Music Fest Vol. 3', '14:00:00');

INSERT INTO rundown_sessions (rundown_id, title, start_time, duration_minutes, pic) VALUES
  (1, 'Registrasi Peserta & Check-In', '09:00:00', 30, 'Sie Kesekretariatan'),
  (1, 'Pembukaan & Sambutan',          '09:30:00', 20, 'MC Acara'),
  (1, 'Sesi Materi Utama',             '09:50:00', 45, 'Moderator'),
  (1, 'Tanya Jawab & Penutup',         '10:35:00', 15, 'Sie Acara'),
  (2, 'Pembukaan & Sambutan',          '14:00:00', 30,  'MC Acara'),
  (2, 'Penampilan Band 1-4',           '14:30:00', 120, 'Divisi Panggung'),
  (2, 'Istirahat & Ibadah',            '16:30:00', 60,  'Sie Acara'),
  (2, 'Penampilan Band 5-8',           '17:30:00', 120, 'Divisi Panggung'),
  (2, 'Guest Star',                    '19:30:00', 60,  'Divisi Koordinasi Penampil'),
  (2, 'Doorprize & Penutupan',         '20:30:00', 30,  'MC Acara');

-- ---------------------------------------------------------------------------
-- DUMMY: pendaftaran kepanitiaan (satu per akun). Akun 'mahasiswa' sengaja kosong.
-- role_id: 1=Panggung/MC, 2=Panggung/Pengatur Rundown, 3=Koordinasi Penampil/MC,
--          5=Talkshow/MC, 6=Talkshow/Pengatur Rundown, 7=Panggung Bazaar/MC
-- ---------------------------------------------------------------------------
INSERT INTO applications (code, user_id, role_id, reason, status, reviewed_by, reviewed_at, created_at) VALUES
  ('COL-K3M9A', 3, 1, 'Saya terbiasa memandu acara kampus dan ingin belajar mengatur panggung festival musik.', 'accepted', 1, '2026-12-01 10:15:00', '2026-11-28 19:40:00'),
  ('COL-P7X2Q', 4, 2, 'Pernah menjadi sie acara di dua kegiatan himpunan dan nyaman menjaga jadwal tampil.',   'accepted', 1, '2026-12-01 10:20:00', '2026-11-29 08:05:00'),
  ('COL-T5R8D', 5, 3, 'Tertarik koordinasi backstage karena pernah menjadi stage manager teater kampus.',      'pending',  NULL, NULL,                 '2026-12-01 21:12:00'),
  ('COL-W2N6V', 6, 6, 'Saya ingin berkontribusi mengatur transisi sesi talkshow kewirausahaan.',                'pending',  NULL, NULL,                 '2026-12-03 13:30:00'),
  ('COL-H9B4Z', 7, 7, 'Ingin mencoba menjadi MC di bazaar untuk menambah pengalaman.',                          'rejected', 1, '2026-12-04 09:00:00', '2026-12-02 16:45:00');

-- ---------------------------------------------------------------------------
-- DUMMY: pesanan vendor. Harga diambil dari paket vendor saat ini (price_snapshot).
-- ---------------------------------------------------------------------------
INSERT INTO vendor_orders (id, code, user_id, rundown_id, event_name, event_location, event_date, start_time, end_time, participants, punctuality, status, admin_notes, sent_at) VALUES
  (1, 'ORD-20261129-0001', 1, 2, 'Campus Music Fest Vol. 3', 'Lapangan Utama Kampus B, Depok', '2026-12-20', '14:00:00', '22:00:00', 1000, 'strict',   'confirmed', 'DP 50% sudah diterima. Setup sound mulai 10.00.', '2026-11-29 14:20:00'),
  (2, 'ORD-20261207-0002', 2, 1, 'Seminar Kewirausahaan Mahasiswa', 'Aula Kampus B, Depok', '2027-01-15', '09:00:00', '12:00:00', 150,  'tolerant', 'sent',      NULL,                                        '2026-12-07 20:05:00');

INSERT INTO vendor_order_items (order_id, vendor_id, package_id, price_snapshot, specs, notes)
SELECT 1, v.id, p.id, p.price, 'Sound system untuk 8 band dan guest star, check sound mulai 12.00.', 'Mohon konfirmasi kebutuhan daya listrik.'
  FROM vendors v JOIN vendor_packages p ON p.vendor_id = v.id
 WHERE v.slug = 'v-sound-03' AND p.label LIKE 'Paket Konser Outdoor%';

INSERT INTO vendor_order_items (order_id, vendor_id, package_id, price_snapshot, specs, notes)
SELECT 1, v.id, p.id, p.price, 'Panggung utama untuk band dan area backstage.', NULL
  FROM vendors v JOIN vendor_packages p ON p.vendor_id = v.id
 WHERE v.slug = 'v-stage-01' AND p.label LIKE 'Panggung 4 x 6 m%';

INSERT INTO vendor_order_items (order_id, vendor_id, package_id, price_snapshot, specs, notes)
SELECT 2, v.id, p.id, p.price, v.default_specs, NULL
  FROM vendors v JOIN vendor_packages p ON p.vendor_id = v.id
 WHERE v.slug = 'v-catering-01' AND p.label = 'Nasi Box Spesial';

INSERT INTO vendor_order_items (order_id, vendor_id, package_id, price_snapshot, specs, notes)
SELECT 2, v.id, p.id, p.price, 'Sound system ruang aula, 3 mic wireless.', 'Setup 1 jam sebelum acara.'
  FROM vendors v JOIN vendor_packages p ON p.vendor_id = v.id
 WHERE v.slug = 'v-sound-02' AND p.label LIKE 'Paket Seminar%';

-- ---------------------------------------------------------------------------
-- DUMMY: log aktivitas admin
-- ---------------------------------------------------------------------------
INSERT INTO activity_logs (user_id, action, entity_type, entity_id, description, created_at) VALUES
  (1, 'event.create',          'event',        1, 'Menambahkan event Campus Music Fest Vol. 3',          '2026-11-20 09:00:00'),
  (1, 'event.create',          'event',        2, 'Menambahkan event Bazaar UMKM & Expo Kewirausahaan',  '2026-11-20 09:10:00'),
  (1, 'application.accepted',  'application',  1, 'Menerima pendaftaran COL-K3M9A',                       '2026-12-01 10:15:00'),
  (1, 'application.accepted',  'application',  2, 'Menerima pendaftaran COL-P7X2Q',                       '2026-12-01 10:20:00'),
  (1, 'application.rejected',  'application',  5, 'Menolak pendaftaran COL-H9B4Z',                        '2026-12-04 09:00:00'),
  (1, 'vendor_order.confirmed','vendor_order', 1, 'Mengubah status pesanan ORD-20261129-0001 menjadi confirmed', '2026-11-30 11:00:00');

COMMIT;
