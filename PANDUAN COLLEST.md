CONTEKAN COLLEST
Panduan belajar dan persiapan menjawab pertanyaan dosen
Dokumen ini dibuat sebagai catatan belajar saat presentasi/demonstrasi project COLLEST. Jawaban dibuat singkat agar mudah diingat dan diucapkan. Kalau dosen meminta penjelasan lebih dalam, jelaskan alur file dan prosesnya, jangan hanya menghafal definisi.

1. GAMBARAN UMUM COLLEST
COLLEST adalah platform kebutuhan event kampus. Website ini memiliki fitur seperti melihat event, mencari vendor, pendaftaran kepanitiaan, dan pengelolaan data event oleh Organizer.
Teknologi yang digunakan
Bagian	Teknologi	Fungsi
Struktur halaman	HTML	Membuat elemen halaman seperti form, tombol, tabel
Tampilan	CSS	Mengatur warna, ukuran, jarak, dan layout
Frontend	JavaScript	Mengatur interaksi dan mengirim request ke backend
Backend	Python	Menjalankan logika aplikasi
Framework backend	Flask	Mengatur route, request, response, dan API
Database	MySQL	Menyimpan data aplikasi
Konektor	mysql-connector-python	Menghubungkan Python dengan MySQL
Konfigurasi	python-dotenv	Membaca pengaturan dari file .env
Hosting aplikasi	Vercel	Menyajikan aplikasi sesuai konfigurasi deployment
Hosting database	Railway	Menyediakan database online pada deployment
Jawaban ringkas teknologi:

"Frontend COLLEST menggunakan HTML, CSS, dan JavaScript. Backend menggunakan Python dengan framework Flask. Database menggunakan MySQL. Frontend berkomunikasi dengan backend melalui API, kemudian backend mengakses database menggunakan mysql-connector-python."
Gambaran alur website
PENGGUNA
   |
   v
FRONTEND (HTML + CSS + JavaScript)
   |
   | request melalui API
   v
BACKEND (Python + Flask)
   |
   +--> ROUTES: menerima dan mengarahkan request
   |
   +--> CONTROLLER: menjalankan logika dan validasi
   |
   +--> DATABASE.PY: menjalankan query melalui konektor
              |
              v
          MYSQL
              |
              v
       hasil dikembalikan
              |
              v
      BACKEND mengirim JSON
              |
              v
      FRONTEND menampilkan hasil
Cara gampang mengingat:
- Frontend = bagian yang dilihat dan digunakan pengguna.
- Backend = bagian yang memproses permintaan di belakang layar.
- API = jalur komunikasi frontend dan backend.
- Routes = menerima dan mengarahkan permintaan.
- Controller = mengerjakan proses atau aturan fitur.
- Database = tempat menyimpan data.
- Query = perintah yang dikirim ke database.
2. ISTILAH DASAR YANG WAJIB PAHAM
Istilah	Arti sederhana
HTML	Membentuk struktur halaman website
CSS	Mengatur tampilan website
JavaScript	Membuat halaman interaktif
Python	Bahasa pemrograman untuk logika backend
Flask	Framework Python untuk membangun aplikasi web/API
Frontend	Bagian yang berinteraksi langsung dengan pengguna
Backend	Bagian yang memproses request dan aturan aplikasi
API	Cara frontend dan backend saling berkomunikasi
Request	Permintaan yang dikirim ke server
Response	Jawaban yang dikirim server
Endpoint	Alamat API untuk fungsi tertentu
JSON	Format data untuk komunikasi frontend dan backend
MySQL	Sistem pengelola database
SQL	Bahasa untuk memberi perintah ke database
Query	Perintah SQL yang dijalankan
Connector	Library penghubung Python dengan MySQL
Session	Membantu server mengenali pengguna yang sudah login
Validation	Pemeriksaan apakah data sesuai aturan
Authentication	Memastikan identitas pengguna
Authorization	Memastikan hak akses pengguna
JSON dan database itu berbeda
- JSON adalah format untuk membawa data saat frontend dan backend berkomunikasi.
- Database adalah tempat data disimpan.
- JSON tidak menggantikan database.
Contoh JSON:
{
  "title": "Seminar Teknologi",
  "location": "Auditorium Kampus",
  "status": "published"
}
3. STRUKTUR FOLDER DAN FILE PENTING
Frontend
File	Fungsi
frontend/index.html	Halaman utama dan elemen form
frontend/admin.html	Halaman Area Organizer
frontend/js/pages/home.js	Interaksi beranda, login, dan registrasi
frontend/js/pages/admin-panel.js	Interaksi panel Organizer dan pengelolaan event
frontend/js/features/events-store.js	Penghubung fitur event dengan API dan penyesuaian format data
frontend/js/shared/api.js	Pusat pengiriman request HTTP
frontend/js/shared/auth.js	Mengelola proses autentikasi di frontend
frontend/js/shared/config.js	Konfigurasi frontend, termasuk alamat API
Backend
File	Fungsi
backend/app.py	Membuat aplikasi Flask, mendaftarkan route, dan menjalankan server lokal
backend/vercel_app.py	Entry point Flask untuk konfigurasi deployment Vercel
backend/config.py	Membaca konfigurasi aplikasi dan database
backend/database.py	Mengatur koneksi MySQL, query, dan transaksi
backend/routes/auth_routes.py	Endpoint autentikasi
backend/routes/events_routes.py	Endpoint pengelolaan event
backend/controllers/auth_controller.py	Logika login, registrasi, dan autentikasi
backend/controllers/events_controller.py	Logika membaca, membuat, mengubah, dan menghapus event
backend/security.py	Pemeriksaan session dan hak akses
backend/validation.py	Membantu validasi data
backend/tests/	Pengujian otomatis
Folder database
- database/schema.sql = membuat struktur database, tabel, kolom, relasi, dan objek database lain yang didefinisikan di dalam file.
- database/seed.sql = memasukkan data awal atau data contoh.
Perhatian: file SQL harus diperiksa bagian USE nama_database; sebelum dijalankan. Jangan asal menjalankan file schema atau seed ke database online yang sudah berisi data.
4. MENJALANKAN COLLEST DI LOCALHOST
Persiapan
1. Ekstrak ZIP project.
2. Buka VS Code.
3. Pilih File → Open Folder.
4. Buka folder utama COLLEST_KEL1, bukan hanya folder frontend atau backend.
5. Pastikan folder frontend, backend, dan database terlihat.
Menyiapkan database lokal
1. Buka XAMPP Control Panel.
2. Nyalakan MySQL.
3. Nyalakan Apache jika ingin membuka phpMyAdmin melalui XAMPP.
4. Buka http://localhost/phpmyadmin.
5. Import schema.sql ke database lokal yang memang dituju.
6. Import seed.sql hanya setelah memastikan target database dan isi file sudah benar.
Catatan penting: schema.sql dapat berisi perintah DROP yang menghapus lalu membuat ulang tabel. seed.sql dapat menghapus data tertentu sebelum memasukkan data contoh. Jangan menjalankannya ulang pada database yang berisi data penting tanpa backup dan pemeriksaan terlebih dahulu.
Menyiapkan backend
Buka terminal VS Code, lalu:
cd backend

Aktifkan virtual environment:

Command Prompt
venv\Scripts\activate
PowerShell
.\venv\Scripts\Activate.ps1
Install library:
pip install -r requirements.txt
Jalankan Flask:
python app.py
Buka browser:
http://localhost:5000
Menghentikan servpython -m venv venver Flask: tekan Ctrl + C di terminal.
XAMPP, Apache, MySQL, dan Flask
- MySQL XAMPP menjalankan database lokal yang dipakai backend saat konfigurasi lokal diarahkan ke komputer sendiri.
- Apache digunakan XAMPP untuk layanan web seperti phpMyAdmin.
- Flask menjalankan aplikasi COLLEST lokal melalui python app.py.
- Jadi, Apache bukan server utama yang menjalankan backend COLLEST pada konfigurasi lokal ini.
Localhost dan Railway
Localhost dan Railway adalah lingkungan yang berbeda.
- localhost atau 127.0.0.1 menunjuk ke komputer sendiri.
- Database Railway berada di server online.
- Nama database seperti db_collest atau railway adalah nama database yang dipilih oleh konfigurasi koneksi. Nama itu tidak otomatis menunjukkan lokasi servernya.
- DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, dan DB_NAME bersama-sama menentukan koneksi database.
- Website online yang berjalan di deployment menggunakan konfigurasi environment/hosting, bukan otomatis memakai MySQL XAMPP di laptop.
Jangan menyamakan nama database dengan lokasi database. Database bernama db_collest bisa saja berada di server online jika DB_HOST-nya menunjuk ke server online.
5. API DAN HTTP METHOD
Method	Kegunaan	Operasi umum
GET	Meminta/membaca data	Read
POST	Mengirim atau membuat data baru	Create
PUT	Memperbarui data resource	Update
PATCH	Mengubah sebagian data/aksi tertentu	Partial Update
DELETE	Menghapus data	Delete
Contoh endpoint event COLLEST:
Endpoint	Fungsi
GET /api/events	Mengambil daftar event
GET /api/events/3	Mengambil detail event ID 3
POST /api/events	Membuat event
PUT /api/events/3	Memperbarui event ID 3
PATCH /api/events/3/status	Mengubah status event ID 3
DELETE /api/events/3	Menghapus event ID 3
Status HTTP yang sering ditemui
Kode	Arti
200	Permintaan berhasil
201	Data berhasil dibuat
400	Permintaan tidak sesuai
401	Belum login atau autentikasi tidak valid
403	Tidak memiliki izin
404	Data/alamat tidak ditemukan
409	Konflik dengan kondisi data
415	Format request tidak sesuai
422	Data tidak lolos validasi
500	Kesalahan pada server
6. ALUR LOGIN
Pengguna mengisi form login
        |
        v
index.html menyediakan form
        |
        v
home.js menangkap submit
        |
        v
auth.js menjalankan fungsi login
        |
        v
api.js mengirim POST melalui fetch
        |
        v
auth_routes.py menerima request
        |
        v
auth_controller.py memeriksa akun
        |
        v
database.py menjalankan SELECT ke tabel users
        |
        v
MySQL mengembalikan data akun
        |
        v
Controller memeriksa password hash, role, dan status akun
        |
        v
Backend membuat session dan mengirim response
        |
        v
Frontend memperbarui tampilan
Jawaban singkat: pengguna mengisi form, JavaScript mengirim data melalui API, Flask menerima request, controller memeriksa akun ke database, lalu backend mengirim hasil login ke frontend.
7. ALUR CRUD EVENT
CREATE — menambah event
Klik Tambah Event
→ Form dibuka
→ Pengguna mengisi data
→ admin-panel.js mengambil nilai form
→ events-store.js menyesuaikan format data
→ api.js mengirim POST
→ events_routes.py menerima request
→ events_controller.py memvalidasi data
→ database.py menjalankan INSERT
→ MySQL menyimpan data
→ transaction commit
→ response dikirim
→ tabel event diperbarui
SQL konsep:
INSERT INTO events (title, location)
VALUES (%s, %s);
READ — membaca event
Halaman meminta daftar event
→ JavaScript memanggil eventStore.list()
→ api.js mengirim GET
→ events_routes.py menerima request
→ events_controller.py menjalankan proses baca
→ database.py menjalankan SELECT
→ MySQL mengembalikan data
→ response JSON dikirim
→ frontend menampilkan daftar event
SQL konsep:
SELECT * FROM events;
UPDATE — mengubah event
Klik Edit
→ Data lama dimasukkan ke form
→ Pengguna mengubah data
→ Klik Simpan
→ editingEventId berisi ID event
→ eventStore.update(id, data)
→ api.js mengirim PUT
→ Route menerima request
→ Controller memvalidasi data
→ Query UPDATE dijalankan dengan WHERE berdasarkan ID
→ Commit
→ Tabel diperbarui
SQL konsep:
UPDATE events
SET title = %s
WHERE id = %s;
Penting: WHERE id = ... membatasi perubahan hanya pada event yang dipilih.
DELETE — menghapus event
Klik Hapus
→ Pengguna mengonfirmasi
→ eventStore.remove(id)
→ api.js mengirim DELETE
→ Route menerima request
→ Controller memeriksa aturan penghapusan
→ Query DELETE dijalankan jika diizinkan
→ Commit
→ Tabel diperbarui
SQL konsep:
DELETE FROM events
WHERE id = %s;
Pada COLLEST, event yang sudah memiliki pendaftar tidak boleh dihapus. Controller menolak penghapusan tersebut dengan status 409. Event dapat ditutup dengan mengubah statusnya menjadi closed.
Perbedaan UPDATE isi dan UPDATE status
- Mengedit judul, lokasi, tanggal, atau deskripsi menggunakan PUT /api/events/{id}.
- Mengubah status, misalnya published menjadi closed, menggunakan PATCH /api/events/{id}/status.
8. SYNTAX YANG SERING DITANYAKAN
JavaScript
Syntax	Fungsi
const	Membuat variabel yang tidak diberi nilai ulang
let	Membuat variabel yang nilainya bisa diubah
function	Membuat fungsi
async	Menandai fungsi asynchronous
await	Menunggu proses asynchronous selesai
return	Mengembalikan hasil fungsi
.value	Mengambil nilai input HTML
.trim()	Menghapus spasi di awal dan akhir teks
addEventListener()	Memasang pendengar event seperti klik/submit
preventDefault()	Mencegah perilaku bawaan browser
if/else	Memilih proses berdasarkan kondisi
===	Membandingkan nilai dan tipe data
.map()	Mengubah setiap item array menjadi bentuk baru
.find()	Mencari item pertama yang cocok
.filter()	Menyaring item berdasarkan kondisi
JSON.stringify()	Mengubah object menjadi teks JSON
fetch()	Mengirim request HTTP
try/catch	Menangani error
Python dan Flask
Syntax	Fungsi
import	Mengambil module/library
def	Membuat fungsi
return	Mengembalikan hasil
bp.get	Mendaftarkan endpoint GET
bp.post	Mendaftarkan endpoint POST
bp.put	Mendaftarkan endpoint PUT
@bp.patch	Mendaftarkan endpoint PATCH
@bp.delete	Mendaftarkan endpoint DELETE
request.args	Mengambil parameter query URL
json_body()	Membaca body request JSON melalui helper project
@organizer_required	Memeriksa hak akses Organizer
None	Menandakan tidak ada nilai/objek
raise	Melempar error dan menghentikan alur normal
try/except	Menangani error
SQL
Perintah	Fungsi
SELECT	Membaca data
INSERT INTO	Menambahkan data
UPDATE	Mengubah data
DELETE FROM	Menghapus data
WHERE	Membatasi baris yang terkena operasi
JOIN	Menggabungkan data dari tabel terkait
ORDER BY	Mengurutkan hasil
COUNT(*)	Menghitung jumlah baris
%s	Placeholder parameter MySQL Connector
Connector, cursor, dan transaction
- Connector: library yang menghubungkan Python dengan MySQL.
- Cursor: objek untuk menjalankan query dan membaca hasilnya.
- Connection pool: kumpulan koneksi yang dikelola agar aplikasi dapat menggunakan koneksi secara teratur.
- Transaction: sekumpulan operasi database yang diperlakukan sebagai satu kesatuan.
- Commit: mengesahkan perubahan transaksi.
- Rollback: membatalkan perubahan transaksi yang belum disahkan jika terjadi kegagalan.
9. KESALAHAN UMUM SAAT MENJALANKAN PROJECT
Gejala	Hal yang perlu diperiksa
python tidak dikenali	Instalasi Python dan PATH
pip install gagal	Koneksi, versi Python, dan virtual environment
SECRET_KEY bermasalah	File .env
Access denied for user	Username/password database
Unknown database	Nama database pada DB_NAME
Can't connect to MySQL server	MySQL aktif, host, dan port
Halaman tidak terbuka	Flask sudah dijalankan dan port benar
API gagal terhubung	Server Flask dan alamat API
Event kosong	Data seed, query, dan filter
Login gagal	Akun, password, role, dan status akun
10. RINGKASAN SUPER SINGKAT
Kalau dosen menyebut...	Ingat...
HTML	Struktur halaman
CSS	Tampilan
JavaScript	Interaksi frontend
Python	Bahasa backend
Flask	Framework Python
API	Komunikasi frontend-backend
Routes	Menerima/mengarahkan request
Controller	Menjalankan logika
database.py	Koneksi dan query database
MySQL	Penyimpanan data
GET	Membaca
POST	Membuat
PUT	Memperbarui
PATCH	Mengubah sebagian/status
DELETE	Menghapus
schema.sql	Struktur database
seed.sql	Data awal/contoh
XAMPP MySQL	Database lokal
Apache	Layanan web XAMPP/phpMyAdmin
Flask	Menjalankan aplikasi lokal COLLEST
Railway	Hosting database online pada konfigurasi deployment
Commit	Mengesahkan transaksi
Rollback	Membatalkan transaksi yang gagal
11. 70 PERTANYAAN DOSEN DAN JAWABANNYA
Jawaban di bawah dibuat sebagai jawaban awal. Kalau dosen meminta contoh, hubungkan dengan file, endpoint, atau alur yang dijelaskan pada bagian sebelumnya.
A. Teknologi dan konsep
1. COLLEST menggunakan bahasa pemrograman apa?
Frontend menggunakan JavaScript, sedangkan backend menggunakan Python. Struktur halaman dibuat dengan HTML dan tampilannya diatur dengan CSS.

2. Python digunakan untuk apa?
Python digunakan untuk menulis logika backend, misalnya memeriksa login, memvalidasi data event, mengambil data, dan memproses CRUD.

3. Flask itu apa?
Flask adalah framework Python untuk membangun aplikasi web dan API. Flask membantu mengatur endpoint, menerima request, dan mengirim response.

4. Kenapa menggunakan Flask?
Karena Flask ringan dan fleksibel. Flask menyediakan fasilitas dasar seperti routing dan pengelolaan request-response sehingga backend bisa dibuat lebih praktis.

5. Apa itu frontend?
Frontend adalah bagian website yang dilihat dan digunakan pengguna, seperti halaman, tombol, form, dan tabel.

6. Apa itu backend?
Backend adalah bagian di belakang layar yang memproses permintaan, menjalankan aturan aplikasi, memeriksa hak akses, dan berkomunikasi dengan database.

7. Apa itu API?
API adalah jalur atau aturan komunikasi antara frontend dan backend. Frontend mengirim request, backend memprosesnya, lalu mengirim response.

8. Apa itu JSON?
JSON adalah format teks terstruktur untuk mengirim data antara frontend dan backend.

9. Apa bedanya JSON dengan database?
JSON adalah format untuk membawa data saat komunikasi, sedangkan database adalah tempat data disimpan.

10. Apa itu endpoint?
Endpoint adalah alamat API untuk menjalankan fungsi tertentu, misalnya GET /api/events untuk mengambil daftar event.

11. Apa itu request dan response?
Request adalah permintaan dari frontend ke backend. Response adalah jawaban yang dikirim backend kembali ke frontend.

12. Apakah JavaScript langsung menyimpan data ke MySQL?
Tidak. JavaScript mengirim data melalui API. Backend Python menerima dan memprosesnya, lalu menggunakan konektor MySQL untuk menjalankan query.

13. Apa itu MySQL?
MySQL adalah sistem pengelola database yang digunakan COLLEST untuk menyimpan data seperti akun dan event.

14. Apa itu phpMyAdmin?
phpMyAdmin adalah alat berbasis web untuk mengelola MySQL melalui tampilan visual. phpMyAdmin bukan database-nya.

15. Apa itu konektor database?
Konektor adalah library yang memungkinkan Python berkomunikasi dengan MySQL. Di COLLEST digunakan mysql-connector-python.
B. Menjalankan project
16. Bagaimana cara membuka project COLLEST di VS Code?
Ekstrak ZIP, lalu di VS Code pilih File → Open Folder dan buka folder utama COLLEST yang berisi frontend, backend, dan database.

17. Bagaimana cara menjalankan COLLEST secara lokal?
Nyalakan MySQL melalui XAMPP, siapkan database dan file .env, masuk ke folder backend, buat dan aktifkan virtual environment, install requirements, lalu jalankan python app.py. Setelah itu buka http://localhost:5000.

18. Apa fungsi virtual environment?
Virtual environment adalah lingkungan Python terpisah untuk menyimpan library yang dibutuhkan project agar tidak bercampur dengan project lain.

19. Apa fungsi requirements.txt?
File itu mencatat library Python yang dibutuhkan project. Perintah pip install -r requirements.txt memasang library tersebut.

20. Apa fungsi file .env?
File .env menyimpan konfigurasi seperti host, user, password, nama database, dan secret key. Isinya tidak boleh dibagikan karena dapat memuat informasi rahasia.

21. Apa fungsi python app.py?
Perintah itu menjalankan aplikasi Flask dari file app.py, sehingga server lokal COLLEST bisa menerima request.

22. Apa itu localhost?
Localhost berarti aplikasi dijalankan di komputer sendiri dan diakses melalui alamat lokal, bukan alamat website publik.

23. Kenapa harus menyalakan MySQL?
Karena backend membutuhkan database untuk membaca dan menyimpan data. Jika backend diarahkan ke MySQL lokal dan MySQL mati, operasi database tidak dapat berjalan.

24. Apakah Apache yang menjalankan website COLLEST?
Pada konfigurasi lokal project ini, Flask yang menjalankan aplikasi COLLEST di port 5000. Apache dapat digunakan untuk membuka phpMyAdmin melalui XAMPP, tetapi bukan server utama aplikasi Flask.
C. Routes, Controller, dan database
25. Apa fungsi Routes?
Routes menerima request dari frontend berdasarkan endpoint dan mengarahkannya ke fungsi controller yang sesuai.

26. Apa fungsi Controller?
Controller menjalankan logika fitur, seperti validasi, pengecekan data, dan menentukan query yang harus dijalankan.

27. Apa perbedaan Routes dan Controller?
Routes menerima dan mengarahkan permintaan, sedangkan Controller mengerjakan prosesnya.

28. Apa fungsi database.py?
File ini mengatur koneksi Python ke MySQL dan menyediakan fungsi untuk menjalankan query serta transaksi.

29. Apa fungsi events_routes.py?
File ini mendefinisikan endpoint untuk membaca daftar/detail event, membuat event, memperbarui event, mengubah status, dan menghapus event.

30. Apa fungsi events_controller.py?
File ini berisi logika pengelolaan event, seperti mengambil data, memvalidasi event, membuat, memperbarui, mengubah status, dan menghapus event.

31. Apa fungsi events-store.js?
File ini menjadi penghubung khusus fitur event di frontend dengan API. File ini juga menyesuaikan format data halaman dan format data API.

32. Apa fungsi api.js?
File ini menjadi pusat pengiriman request HTTP dari frontend. Di dalamnya ada helper GET, POST, PUT, PATCH, dan DELETE.

33. Apa fungsi organizer_required?
Decorator ini memastikan endpoint pengelolaan event hanya bisa digunakan oleh pengguna dengan hak Organizer.
D. CRUD
34. Apa itu CRUD?
CRUD adalah empat operasi dasar data: Create untuk menambah, Read untuk membaca, Update untuk mengubah, dan Delete untuk menghapus.

35. Bagaimana alur CREATE event?
Panitia mengisi form, JavaScript mengambil input, events-store mengirim POST melalui API, route menerima request, controller memvalidasi, database layer menjalankan INSERT, lalu MySQL menyimpan event.

36. Bagaimana alur READ event?
Frontend meminta daftar event dengan GET. Route memanggil controller, controller menjalankan SELECT melalui database layer, MySQL mengembalikan data, lalu frontend menampilkan hasilnya.

37. Bagaimana alur UPDATE nama event?
Panitia klik Edit, sistem mengisi form dengan data lama, panitia mengubah judul dan menekan Simpan. Frontend mengirim PUT beserta ID dan data event. Controller memvalidasi lalu menjalankan UPDATE pada tabel events dengan WHERE berdasarkan ID. Setelah commit, frontend memuat ulang tabel.

38. Bagaimana alur DELETE event?
Panitia klik Hapus dan mengonfirmasi. Frontend mengirim DELETE dengan ID event. Controller memeriksa apakah event ada dan apakah sudah punya pendaftar. Jika belum memiliki pendaftar, query DELETE dijalankan. Jika sudah memiliki pendaftar, penghapusan ditolak.

39. Apa perbedaan POST dan PUT di COLLEST?
POST digunakan untuk membuat event baru. PUT digunakan untuk memperbarui event yang sudah ada berdasarkan ID.

40. Apa perbedaan PUT dan PATCH di pengelolaan event?
PUT digunakan untuk memperbarui data event melalui form edit. PATCH pada endpoint status digunakan untuk mengubah status event, misalnya dari published menjadi closed.

41. Kenapa UPDATE harus memakai WHERE?
WHERE membatasi baris yang diubah. Pada COLLEST, WHERE id = ... memastikan hanya event yang dipilih yang diperbarui.

42. Kenapa DELETE harus memakai WHERE?
Supaya hanya data dengan ID yang dituju yang dihapus, bukan semua baris dalam tabel.

43. Apakah event yang sudah memiliki pendaftar bisa dihapus?
Tidak. Controller menghitung jumlah pendaftar. Jika jumlahnya lebih dari nol, penghapusan ditolak dengan status 409. Panitia dapat menutup event dengan status closed.

44. Apa yang terjadi jika panitia hanya mengganti teks di form tetapi belum menekan Simpan?
Perubahan baru ada di tampilan form/browser. Database belum berubah. Database berubah setelah request PUT diproses dan query UPDATE berhasil di-commit.

45. Bagaimana sistem tahu tombol Simpan itu CREATE atau UPDATE?
Di admin-panel.js ada variabel editingEventId. Jika nilainya null, sistem memanggil eventStore.add() untuk CREATE. Jika berisi ID event, sistem memanggil eventStore.update() untuk UPDATE.
E. SQL dan syntax
46. Apa itu SQL?
SQL adalah bahasa untuk memberi perintah kepada database, misalnya mengambil, menambah, mengubah, dan menghapus data.

47. Apa itu query?
Query adalah perintah SQL yang dikirim ke database untuk dijalankan.

48. Apa fungsi SELECT?
SELECT digunakan untuk membaca atau mengambil data.

49. Apa fungsi INSERT?
INSERT digunakan untuk menambahkan data baru ke tabel.

50. Apa fungsi UPDATE?
UPDATE digunakan untuk mengubah nilai data yang sudah ada.

51. Apa fungsi DELETE?
DELETE digunakan untuk menghapus data dari tabel.

52. Apa fungsi JOIN?
JOIN menggabungkan data dari beberapa tabel yang saling berhubungan. Contohnya event digabung dengan kategori event.

53. Apa fungsi %s di query Python?
Itu placeholder parameter dari MySQL Connector. Nilai dikirim terpisah dari teks SQL, sehingga lebih aman dan rapi.

54. Apa fungsi async dan await di JavaScript?
async menandai fungsi asynchronous. await membuat kode menunggu hasil operasi asynchronous seperti request API sebelum melanjutkan.

55. Apa fungsi try-catch?
Untuk menangani error. Kode di try dicoba, jika gagal error ditangani di catch.

56. Apa fungsi preventDefault()?
Mencegah perilaku bawaan browser, misalnya submit form biasa, karena proses submit ditangani JavaScript.
F. Validasi dan keamanan
57. Apa itu validasi?
Validasi adalah pemeriksaan apakah data sesuai aturan sebelum diproses atau disimpan.

58. Apa contoh validasi event di COLLEST?
Judul dan lokasi harus diisi, kategori harus ada, deadline tidak boleh setelah tanggal event, dan jam selesai harus setelah jam mulai.

59. Apa itu session?
Session membantu server mengenali pengguna yang sudah login ketika pengguna mengirim request berikutnya.

60. Apa bedanya authentication dan authorization?
Authentication memastikan siapa pengguna yang login. Authorization memeriksa apakah pengguna itu boleh melakukan tindakan tertentu.

61. Kenapa hanya Organizer yang boleh menambah event?
Karena route create, update, status, dan delete event dilindungi organizer_required, sehingga server memeriksa hak akses sebelum menjalankan proses.
G. Transaction dan error
62. Apa itu commit?
Commit mengesahkan perubahan transaksi database agar disimpan.

63. Apa itu rollback?
Rollback membatalkan perubahan transaksi jika terjadi kesalahan sebelum transaksi berhasil diselesaikan.

64. Kenapa CREATE event memakai transaction?
Karena pembuatan event dapat melibatkan beberapa operasi, seperti menyimpan data event dan struktur divisi/peran. Transaction membantu agar proses tidak tersimpan setengah-setengah.

65. Apa arti error 404?
Data atau alamat yang diminta tidak ditemukan.

66. Apa arti error 403?
Pengguna tidak memiliki izin untuk melakukan tindakan tersebut.

67. Apa arti error 409 saat menghapus event?
Terjadi konflik dengan kondisi data. Dalam kasus ini, event sudah memiliki pendaftar sehingga tidak boleh dihapus.

68. Apa arti error 422?
Data yang dikirim tidak memenuhi aturan validasi.

69. Apa fungsi Test?
Test digunakan untuk menguji apakah endpoint dan fitur bekerja sesuai harapan. Project COLLEST menyiapkan database tes terpisah agar pengujian tidak mengganggu data utama.

70. Apa perbedaan schema.sql dan seed.sql?
schema.sql digunakan untuk membuat struktur database seperti tabel, kolom, dan relasi. seed.sql digunakan untuk memasukkan data awal atau data contoh ke tabel. Keduanya memiliki fungsi berbeda dan harus diperiksa target databasenya sebelum dijalankan.
12. KALIMAT HAFALAN JIKA DIMINTA MENJELASKAN CRUD
- CREATE: "Form diisi, data dikirim dengan POST, controller memvalidasi, lalu INSERT menyimpan data baru."
- READ: "Frontend meminta data dengan GET, controller menjalankan SELECT, lalu hasilnya ditampilkan."
- UPDATE: "Data lama diisi ke form, pengguna mengubahnya, request PUT dikirim, lalu query UPDATE dengan WHERE mengubah baris berdasarkan ID."
- DELETE: "Pengguna mengonfirmasi penghapusan, request DELETE dikirim, controller memeriksa aturan, lalu query DELETE dengan WHERE menghapus baris yang diizinkan."
Kalau mendadak blank saat ditanya
Ingat tiga hal:
1. Siapa yang mengirim? Frontend/JavaScript.
2. Siapa yang memproses? Routes mengarahkan, Controller memproses.
3. Siapa yang menyimpan? MySQL, melalui query yang dijalankan database.py.
Kalau dosen meminta detail, jelaskan urutannya:

Frontend → API → Routes → Controller → database.py → MySQL → Response → Frontend.
Catatan akhir: gunakan dokumen ini untuk memahami dan mengingat alur project, bukan sekadar menghafal. Cocokkan nama file, endpoint, dan konfigurasi dengan versi project yang sedang dipakai saat demonstrasi.

# Panduan Lengkap Alur CRUD (FE -> BE -> MySQL) & Verifikasi 2 Langkah Panitia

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
## MATERI TAMBAHAN: PRAKTIK CRUD MENGGUNAKAN SQL

### 1. Pengertian CRUD

CRUD merupakan empat operasi dasar yang digunakan untuk mengelola data di dalam database.

| Operasi | Fungsi | SQL |
|---|---|---|
| Create | Menambahkan data baru | `INSERT INTO` |
| Read | Menampilkan atau membaca data | `SELECT` |
| Update | Mengubah data yang sudah ada | `UPDATE` |
| Delete | Menghapus data | `DELETE FROM` |

CRUD dapat dilakukan melalui dua cara:
1. **Melalui aplikasi COLLEST:** Pengguna melakukan aksi melalui tampilan website, kemudian JavaScript mengirim permintaan ke backend Flask, dan backend memprosesnya ke database.
2. **Secara langsung menggunakan SQL:** Pengguna menuliskan perintah SQL melalui phpMyAdmin atau MySQL Client untuk mengelola data secara langsung.

### 2. Di Mana Menuliskan Syntax SQL?

Syntax SQL dapat ditulis melalui:

**A. phpMyAdmin (lebih mudah untuk praktik)**

1. Jalankan XAMPP.
2. Aktifkan MySQL.
3. Buka browser dan akses `http://localhost/phpmyadmin`.
4. Pilih database yang ingin digunakan, misalnya `db_collest`.
5. Klik menu **SQL**.
6. Masukkan syntax SQL.
7. Klik **Go/Kirim** untuk menjalankan perintah.

**B. MySQL melalui Terminal**

1. Buka terminal atau CMD.
2. Masuk ke MySQL Client, misalnya:
   ```bash
   mysql -u root -p
   ```
3. Masukkan password jika diminta.
4. Pilih database:
   ```sql
   USE db_collest;
   ```
5. Masukkan perintah SQL yang ingin dijalankan.

**Catatan:**
- Terminal biasa tidak langsung memahami syntax SQL. Kita harus masuk ke MySQL Client terlebih dahulu.
- Jika menggunakan database lokal XAMPP, pastikan MySQL aktif.
- Jika menggunakan database Railway, perintah harus dijalankan melalui koneksi ke database Railway, bukan otomatis melalui MySQL lokal XAMPP.
- Apache tidak wajib aktif untuk menjalankan Flask. Apache biasanya digunakan untuk mengakses phpMyAdmin pada instalasi XAMPP.

### 3. Contoh Praktik CRUD Menggunakan SQL

Contoh berikut menggunakan tabel `events`. Nama tabel dan kolom perlu disesuaikan dengan struktur database COLLEST yang sebenarnya.

#### A. CREATE (Menambahkan Data)

CREATE digunakan untuk memasukkan data baru ke dalam tabel.

Syntax:
```sql
INSERT INTO events (title, location)
VALUES ('Seminar Teknologi', 'Auditorium Kampus');
```

Penjelasan:
- `INSERT INTO`: Perintah untuk memasukkan data.
- `events`: Nama tabel tujuan.
- `(title, location)`: Kolom yang akan diisi.
- `VALUES`: Nilai yang akan dimasukkan.

Jika berhasil, data baru akan tersimpan di tabel `events`.

Catatan: Contoh tersebut hanya ilustrasi sederhana. Jika tabel memiliki kolom wajib lainnya (`NOT NULL` tanpa nilai default), kolom tersebut juga harus diisi.

#### B. READ (Menampilkan Data)

READ digunakan untuk mengambil atau menampilkan data dari database.

Syntax:
```sql
SELECT * FROM events;
```

Penjelasan:
- `SELECT`: Perintah untuk mengambil data.
- `*`: Menampilkan seluruh kolom.
- `FROM`: Menentukan tabel sumber data.
- `events`: Nama tabel yang ingin dibaca.

Jika hanya ingin menampilkan kolom tertentu:
```sql
SELECT title, location
FROM events;
```

Jika ingin mencari data berdasarkan ID:
```sql
SELECT *
FROM events
WHERE id = 1;
```

#### C. UPDATE (Mengubah Data)

UPDATE digunakan untuk mengubah data yang sudah tersimpan di dalam tabel.

Syntax:
```sql
UPDATE events
SET title = 'Seminar Nasional'
WHERE id = 1;
```

Penjelasan:
- `UPDATE events`: Menentukan tabel yang datanya akan diubah.
- `SET`: Menentukan kolom dan nilai baru.
- `WHERE id = 1`: Menentukan data yang ingin diubah berdasarkan ID.

Contoh mengubah nama pengguna pada tabel `users`:
```sql
UPDATE users
SET name = 'Putri'
WHERE nim = '53260071';
```

**Apakah syntax yang benar `UPDATE user FROM users SET ...`?**

Bukan. Untuk MySQL, bentuk yang benar adalah:
```sql
UPDATE nama_tabel
SET nama_kolom = 'nilai_baru'
WHERE kondisi;
```

Jadi, `FROM` tidak perlu ditulis pada syntax UPDATE MySQL seperti contoh tersebut.

Penting: `WHERE` digunakan agar hanya data yang sesuai kondisi yang diubah. Tanpa `WHERE`, seluruh baris dalam tabel bisa terkena perubahan.

#### D. DELETE (Menghapus Data)

DELETE digunakan untuk menghapus data dari tabel.

Syntax:
```sql
DELETE FROM events
WHERE id = 1;
```

Penjelasan:
- `DELETE FROM`: Perintah untuk menghapus data.
- `events`: Nama tabel.
- `WHERE id = 1`: Menentukan data yang akan dihapus.

**Perhatian:** Jangan menjalankan perintah berikut sembarangan:
```sql
DELETE FROM events;
```

Karena tanpa `WHERE`, seluruh data pada tabel `events` akan dihapus.

### 4. Perbedaan CRUD Melalui Website dan SQL

| Aspek | Melalui Website COLLEST | Melalui SQL |
|---|---|---|
| Cara menjalankan | Klik tombol pada website | Menulis syntax SQL |
| Pengguna | Pengguna aplikasi | Developer/admin database |
| Proses | Frontend → Backend → Database | SQL Client → Database |
| Contoh Create | Mengisi form tambah event | `INSERT INTO` |
| Contoh Read | Membuka daftar event | `SELECT` |
| Contoh Update | Mengedit event melalui form | `UPDATE` |
| Contoh Delete | Klik tombol hapus | `DELETE FROM` |

**Contoh alur ketika pengguna memperbarui event melalui website:**

1. Pengguna membuka halaman event.
2. Pengguna memilih tombol Edit.
3. Pengguna mengubah informasi event pada form.
4. JavaScript mengirimkan data ke API menggunakan HTTP method yang sesuai, biasanya `PUT` atau `PATCH`.
5. Backend Flask menerima permintaan.
6. Backend memproses perubahan dan menjalankan query SQL.
7. Database menyimpan perubahan.
8. Website menampilkan data event yang sudah diperbarui.

Dengan demikian, pengguna tidak perlu mengetik syntax SQL setiap kali ingin mengubah data melalui website. SQL dijalankan oleh backend secara otomatis.

### 5. Hubungan HTTP Method dengan CRUD

Dalam pengembangan aplikasi berbasis API, operasi CRUD biasanya dihubungkan dengan HTTP method berikut:

| CRUD | HTTP Method | Kegunaan |
|---|---|---|
| Create | POST | Mengirim data baru |
| Read | GET | Mengambil data |
| Update | PUT/PATCH | Memperbarui data |
| Delete | DELETE | Menghapus data |

Contoh gambaran endpoint API:
- `POST /api/events` → Menambahkan event.
- `GET /api/events` → Menampilkan daftar event.
- `PUT /api/events/1` → Memperbarui event dengan ID 1.
- `DELETE /api/events/1` → Menghapus event dengan ID 1.

Endpoint tersebut merupakan ilustrasi pola API. Endpoint aktual harus mengikuti route yang benar-benar tersedia pada backend COLLEST.

### 6. Hal yang Harus Diperhatikan Saat Menjalankan SQL

1. Pastikan database yang dipilih sudah benar.
2. Pastikan nama tabel dan kolom sesuai dengan struktur database.
3. Gunakan tanda petik satu (`'...'`) untuk nilai teks.
4. Gunakan `WHERE` pada UPDATE dan DELETE agar tidak mengubah atau menghapus seluruh data secara tidak sengaja.
5. Periksa kembali data sebelum menjalankan perintah.
6. Jangan menjalankan query penghapusan atau perubahan massal pada database produksi tanpa memastikan dampaknya dan menyiapkan backup.

### 7. Contoh Pertanyaan Dosen dan Jawabannya

**Q: Kalau diminta membuat data event menggunakan SQL, syntax-nya bagaimana?**

A: Menggunakan `INSERT INTO`, misalnya:
```sql
INSERT INTO events (title, location)
VALUES ('Seminar Teknologi', 'Auditorium Kampus');
```
Perintah tersebut digunakan untuk menambahkan data baru ke tabel events.

**Q: Kalau ingin menampilkan seluruh event?**

A: Menggunakan:
```sql
SELECT * FROM events;
```
Perintah tersebut mengambil seluruh kolom dan baris dari tabel events.

**Q: Kalau ingin mengubah nama event?**

A: Menggunakan:
```sql
UPDATE events
SET title = 'Seminar Nasional'
WHERE id = 1;
```
Perintah tersebut mengubah judul event dengan ID 1.

**Q: Kalau ingin menghapus event?**

A: Menggunakan:
```sql
DELETE FROM events
WHERE id = 1;
```
Perintah tersebut menghapus event yang memiliki ID 1.

**Q: Kalau syntax SQL-nya ditulis di mana?**

A: Bisa melalui phpMyAdmin pada menu SQL atau melalui MySQL Client di terminal. Jika menggunakan phpMyAdmin, kita harus memilih database terlebih dahulu sebelum menjalankan query.

**Q: Apa perbedaan UPDATE melalui website dan UPDATE melalui SQL?**

A: Jika melalui website, pengguna mengubah data melalui form dan backend akan menjalankan query SQL secara otomatis. Sedangkan jika melalui SQL, developer menuliskan perintah UPDATE secara langsung melalui database client.

**Q: Apa akibatnya jika UPDATE tidak menggunakan WHERE?**

A: Seluruh baris dalam tabel bisa mengalami perubahan karena tidak ada kondisi yang membatasi data mana yang akan diperbarui.

**Q: Apakah SQL harus ditulis setiap kali pengguna menambahkan event?**

A: Tidak. Pada aplikasi COLLEST, pengguna cukup mengisi form melalui website. Backend Flask akan menerima data dan menjalankan query SQL untuk menyimpannya ke database.

---

**Kunci hafalan CRUD:**
- CREATE = `INSERT INTO` → Menambahkan.
- READ = `SELECT` → Menampilkan.
- UPDATE = `UPDATE ... SET ... WHERE` → Mengubah.
- DELETE = `DELETE FROM ... WHERE` → Menghapus.

Ingat juga: SQL adalah bahasa untuk mengelola database, sedangkan Flask berperan sebagai backend yang menghubungkan permintaan dari aplikasi dengan database.

# MATERI TAMBAHAN: BEDAH LOGIKA HALAMAN ADMIN, HOME, DAN EVENT COLLEST

# 10. BEDAH HALAMAN ADMIN

## 10.1 Fungsi halaman Admin

Halaman Admin digunakan oleh Organizer untuk mengelola data dan aktivitas di COLLEST.

Beberapa fitur yang tersedia:
- Mengelola data event.
- Mengelola data vendor.
- Melihat dan mengelola pendaftaran panitia.
- Melihat pesanan vendor.
- Mengelola kategori event, kategori vendor, dan area layanan.
- Melihat statistik dashboard.
- Melihat activity log.

File utama yang digunakan:

| File | Fungsi |
|---|---|
| `frontend/admin.html` | Struktur halaman admin |
| `frontend/js/pages/admin.js` | Inisialisasi halaman admin |
| `frontend/js/pages/admin-panel.js` | Logika utama pengelolaan admin |
| `backend/routes/events_routes.py` | Endpoint pengelolaan event |
| `backend/controllers/events_controller.py` | Proses bisnis dan query event |
| `backend/routes/vendors_routes.py` | Endpoint vendor |
| `backend/controllers/vendors_controller.py` | Proses bisnis dan query vendor |

## 10.2 Memahami fungsi penting admin-panel.js

Beberapa fungsi yang perlu diketahui:

| Fungsi | Kegunaan |
|---|---|
| `loadStats()` | Mengambil statistik dashboard |
| `loadApps()` | Mengambil data pendaftaran panitia |
| `loadEvents()` | Mengambil daftar event |
| `loadVendors()` | Mengambil daftar vendor |
| `loadOrders()` | Mengambil daftar pesanan |
| `loadVcats()` | Mengambil kategori vendor |
| `loadLogs()` | Mengambil activity log |
| `openEventModal()` | Membuka form tambah/edit event |
| `submitEvent()` | Mengirim data event |
| `openVendorModal()` | Membuka form tambah/edit vendor |
| `submitVendor()` | Mengirim data vendor |
| `packagesToText()` | Mengubah data paket menjadi teks |
| `textToPackages()` | Mengubah teks paket menjadi struktur data |

## 10.3 Jika dosen meminta mengubah data event dari Admin

Misalnya dosen meminta:
- Mengubah nama event.
- Mengubah lokasi event.
- Mengubah tanggal pelaksanaan.
- Mengubah deadline pendaftaran.
- Mengubah kuota.
- Mengubah deskripsi atau benefit.

Bagian yang diperiksa:

1. `admin.html` untuk melihat form input.
2. `admin-panel.js` untuk melihat cara mengambil nilai form.
3. `submitEvent()` untuk melihat proses pengiriman data.
4. `events_routes.py` untuk melihat endpoint.
5. `events_controller.py` untuk melihat validasi dan query database.

Alur update event:

```text
Admin membuka form edit
        ↓
admin-panel.js
        ↓
submitEvent()
        ↓
api.put('/events/' + id, data)
        ↓
PUT /api/events/<id>
        ↓
events_routes.py
        ↓
events_controller.py
        ↓
UPDATE tabel events
        ↓
MySQL
```

Contoh gambaran data yang dikirim:

```javascript
const data = {
  title: 'Seminar Teknologi',
  location: 'Auditorium Kampus',
  capacity: 100
};
```

Contoh tersebut hanya ilustrasi bentuk data. Nama properti harus disesuaikan dengan field yang digunakan COLLEST.

Jika dosen bertanya: "Kalau nama event mau diubah, bagian mana yang diedit?"

Jawaban:
"Perubahan dimulai dari form di halaman Admin. JavaScript mengambil nilai input dan mengirimkannya melalui fungsi submitEvent(). Backend menerima request melalui events_routes.py, kemudian events_controller.py memvalidasi dan menjalankan query UPDATE pada database."

## 10.4 Jika dosen meminta menambah event

Menambahkan event termasuk operasi CREATE.

Bagian yang diperiksa:
- Form event pada `admin.html`.
- Fungsi `openEventModal()`.
- Fungsi `submitEvent()`.
- Endpoint POST pada `events_routes.py`.
- Fungsi `create_event()` pada `events_controller.py`.

Alurnya:

```text
Admin mengisi form
        ↓
JavaScript mengambil nilai input
        ↓
submitEvent()
        ↓
api.post('/events', data)
        ↓
POST /api/events
        ↓
events_routes.py
        ↓
events_controller.create_event()
        ↓
INSERT ke database
```

Contoh SQL sederhana:

```sql
INSERT INTO events (title, location)
VALUES ('Seminar Teknologi', 'Auditorium Kampus');
```

Catatan: Query di atas hanya ilustrasi. Pembuatan event COLLEST dapat melibatkan beberapa data tambahan seperti kategori, tanggal, deadline, divisi, posisi, benefit, dan kuota. Controller dapat menyimpan beberapa bagian tersebut dalam satu transaksi.

## 10.5 Jika dosen meminta mengubah status pendaftaran

Pada halaman Admin, Organizer dapat mengubah status pendaftaran panitia.

Status yang digunakan:
- `pending`: Menunggu keputusan.
- `accepted`: Diterima.
- `rejected`: Ditolak.

Bagian yang perlu dicari:
- `admin-panel.js`
- Selector `.js-app-status`
- `applications_routes.py`
- `applications_controller.py`

Contoh kode pengiriman perubahan status:

```javascript
api.patch('/admin/applications/' + id, {
  status: 'accepted'
});
```

Alurnya:

```text
Admin memilih status
        ↓
JavaScript membaca status baru
        ↓
api.patch()
        ↓
applications_routes.py
        ↓
applications_controller.py
        ↓
UPDATE applications
        ↓
Database
```

Contoh SQL konsepnya:

```sql
UPDATE applications
SET status = 'accepted'
WHERE id = 1;
```

Mengapa menggunakan PATCH?

Karena yang diubah hanya sebagian data, yaitu status pendaftaran, bukan seluruh informasi pendaftaran.

## 10.6 Jika dosen meminta mengubah harga vendor

Pengelolaan vendor dari sisi Admin menggunakan:
- `loadVendors()`
- `openVendorModal()`
- `submitVendor()`
- `vendors_routes.py`
- `vendors_controller.py`

Harga paket vendor merupakan bagian dari data vendor yang dikelola.

Alurnya:

```text
Admin membuka form vendor
        ↓
Mengubah harga paket
        ↓
submitVendor()
        ↓
Backend menerima data
        ↓
vendors_controller.py
        ↓
Validasi dan penyimpanan paket
        ↓
Database
```

Jika harga vendor disimpan dalam database, perubahan dilakukan melalui proses update backend, bukan sekadar mengubah format Rupiah di frontend.

Contoh SQL ilustrasi:

```sql
UPDATE vendor_packages
SET price = 1750000
WHERE id = 1;
```

Nama tabel dan kolom tersebut harus diperiksa pada schema.sql dan controller sebelum digunakan. Jangan menganggap nama tabel ilustrasi ini pasti sama dengan database COLLEST.

## 10.7 Jika dosen meminta mengubah statistik dashboard

Bagian yang diperiksa:
- `loadStats()` pada `admin-panel.js`.
- Endpoint `/api/admin/stats`.
- `admin_routes.py`.
- `admin_controller.py`.

Alurnya:

```text
Halaman Admin dibuka
        ↓
loadStats()
        ↓
GET /api/admin/stats
        ↓
admin_routes.py
        ↓
admin_controller.py
        ↓
Query perhitungan data
        ↓
Response JSON
        ↓
Statistik ditampilkan
```

Statistik dashboard bukan selalu angka yang ditulis secara manual. Backend dapat menghitung jumlah event, pendaftar, vendor, dan pesanan dari database.

Contoh konsep SQL:

```sql
SELECT COUNT(*) AS total_events
FROM events;
```

`COUNT(*)` digunakan untuk menghitung jumlah baris data.

Jika dosen meminta mengubah cara perhitungan statistik, periksa `admin_controller.py`, bukan hanya bagian tampilan `admin-panel.js`.

---

# 11. BEDAH HALAMAN HOME

## 11.1 Fungsi halaman Home

Halaman Home merupakan halaman utama COLLEST yang menjadi pintu masuk pengguna.

Fitur yang berkaitan dengan halaman ini:
- Menampilkan halaman utama.
- Form registrasi.
- Form login.
- Pemilihan role pengguna.
- Pengelolaan sesi pengguna.
- Menampilkan informasi akun setelah berhasil login.

File yang digunakan:

| File | Fungsi |
|---|---|
| `frontend/index.html` | Struktur halaman utama dan form login/registrasi |
| `frontend/js/pages/home.js` | Logika interaksi form Home |
| `frontend/js/shared/auth.js` | Fungsi autentikasi |
| `frontend/js/shared/api.js` | Menghubungkan JavaScript dengan API |
| `backend/routes/auth_routes.py` | Endpoint login dan registrasi |
| `backend/controllers/auth_controller.py` | Proses autentikasi dan pengelolaan akun |

## 11.2 Jika dosen meminta mengubah tampilan Home

Contoh:
- Mengubah judul halaman.
- Mengubah deskripsi.
- Mengubah tulisan tombol.
- Menambahkan bagian informasi.
- Mengubah susunan form.

File yang diperiksa:
- `index.html` untuk struktur dan teks.
- `css/pages/home.css` untuk desain.
- `home.js` jika perubahan berkaitan dengan interaksi.

Jika hanya mengubah tulisan judul, tidak perlu mengubah backend atau database.

## 11.3 Jika dosen meminta mengubah proses login

Login melibatkan beberapa file.

Alurnya:

```text
Pengguna mengisi username dan password
        ↓
index.html
        ↓
home.js
        ↓
auth.js
        ↓
api.post('/auth/login', data)
        ↓
auth_routes.py
        ↓
auth_controller.py
        ↓
MySQL memeriksa akun
        ↓
Backend membuat sesi login
        ↓
Frontend memperbarui status akun
```

Pada login, backend memeriksa:
- Apakah akun tersedia.
- Apakah password sesuai dengan password hash.
- Apakah akun aktif.
- Apakah role sesuai.
- Apakah kode panitia valid jika mendaftar/login sebagai Organizer sesuai aturan sistem.

Password tidak disimpan sebagai teks biasa. Sistem menggunakan password hash.

Jika dosen bertanya: "Kalau proses login mau diubah, bagian mana yang harus diperiksa?"

Jawaban:
"Bagian form berada di index.html, pengiriman datanya di home.js dan auth.js, sedangkan pemeriksaan akun dan password berada di auth_controller.py."

## 11.4 Jika dosen meminta menambahkan input registrasi

Misalnya dosen meminta menambahkan input nomor telepon saat registrasi.

Ada beberapa bagian yang harus diperhatikan:

1. Tambahkan input pada `index.html`.
2. Berikan ID pada input tersebut.
3. Ambil nilai input pada `home.js`.
4. Masukkan nilai ke object data registrasi.
5. Pastikan `auth.js` mengirim data tersebut.
6. Tambahkan validasi di backend.
7. Jika perlu disimpan, tambahkan kolom database dan sesuaikan query INSERT.

Contoh HTML:

```html
<input
  type="text"
  id="regPhone"
  placeholder="Nomor telepon"
>
```

Contoh pengambilan nilai di JavaScript:

```javascript
phone: $('regPhone').value
```

Contoh object yang dikirim:

```javascript
const data = {
  full_name: $('regName').value,
  nim: $('regNim').value,
  email: $('regEmail').value,
  username: $('regUser').value,
  password: $('regPass').value,
  phone: $('regPhone').value
};
```

Contoh di atas merupakan ilustrasi penambahan field. Agar benar-benar tersimpan, backend dan struktur database juga harus mendukung field `phone`.

## 11.5 Jika dosen meminta mengubah nama atau email pengguna

Pengubahan profil sendiri menggunakan endpoint:

```text
PUT /api/users/me
```

Bagian yang perlu diperiksa:
- `auth.js`
- `auth_routes.py`
- `auth_controller.py`

Alur:

```text
Pengguna mengirim data profil
        ↓
Frontend mengirim PUT /api/users/me
        ↓
auth_routes.py
        ↓
auth_controller.update_profile()
        ↓
Validasi data
        ↓
UPDATE users
        ↓
Database
```

Contoh konsep SQL:

```sql
UPDATE users
SET full_name = 'Nama Baru',
    email = 'baru@example.com'
WHERE id = 1;
```

Pada aplikasi sebenarnya, ID pengguna aktif diambil dari sesi login, bukan sembarang ID yang dimasukkan pengguna.

## 11.6 Jika dosen meminta mengubah role atau status akun

Pengelolaan akun oleh Organizer berbeda dengan pengguna yang mengubah profilnya sendiri.

Bagian yang diperiksa:
- `admin-panel.js`
- `auth_routes.py`
- `auth_controller.py`
- Pemeriksaan role di `security.py`

Backend harus memastikan hanya Organizer yang memiliki izin untuk melakukan perubahan tertentu.

---

# 12. BEDAH HALAMAN EVENT

## 12.1 Fungsi halaman Event

Halaman Event digunakan untuk menampilkan informasi acara dan membantu mahasiswa melakukan pendaftaran kepanitiaan.

Fitur yang berkaitan:
- Menampilkan daftar event.
- Menampilkan detail event.
- Menampilkan kategori event.
- Menampilkan divisi dan posisi.
- Menampilkan benefit.
- Menampilkan kuota.
- Menampilkan form pendaftaran.
- Mengirim pendaftaran ke backend.

File yang digunakan:

| File | Fungsi |
|---|---|
| `frontend/events.html` | Struktur halaman Event |
| `frontend/js/pages/events.js` | Logika daftar event, detail, dan form pendaftaran |
| `frontend/js/features/events-store.js` | Pengolahan dan penyesuaian data event |
| `backend/routes/events_routes.py` | API daftar dan detail event |
| `backend/controllers/events_controller.py` | Pengambilan dan pengolahan data event |
| `backend/routes/applications_routes.py` | API pendaftaran |
| `backend/controllers/applications_controller.py` | Proses pendaftaran dan status panitia |

## 12.2 Memahami fungsi penting events.js

Beberapa fungsi yang perlu dikenali:

| Fungsi | Kegunaan |
|---|---|
| `renderDivision()` | Menampilkan informasi divisi |
| `renderCard()` | Membuat kartu event |
| `render()` | Menampilkan daftar event |
| `load()` | Mengambil data event |
| `setOpen()` | Membuka atau menutup bagian tertentu |
| `currentDivision()` | Mengambil divisi yang sedang dipilih |
| `updatePreview()` | Memperbarui preview form |
| `fillRoleOptions()` | Mengisi pilihan posisi/role |
| `showFormError()` | Menampilkan pesan kesalahan form |
| `openModal()` | Membuka form modal |

## 12.3 Jika dosen meminta mengubah informasi event

Contoh:
- Mengubah judul event.
- Mengubah tanggal.
- Mengubah lokasi.
- Mengubah deskripsi.
- Mengubah benefit.

Pertama, tentukan sumber datanya.

Jika informasi tersebut hanya ingin diubah melalui dashboard Organizer, prosesnya menggunakan:
- `admin-panel.js`
- `submitEvent()`
- `events_routes.py`
- `events_controller.py`

Jika yang diubah adalah cara informasi ditampilkan di halaman Event, periksa:
- `events.js`
- `events-store.js`
- `events.html`

Jadi, mengubah isi data event berbeda dengan mengubah cara data event ditampilkan.

## 12.4 Jika dosen meminta mengubah urutan atau tampilan kartu event

Bagian yang diperiksa:
- `renderCard()`
- `render()`
- CSS halaman Event.

Contoh konsep:

```javascript
function renderCard(event) {
  return `
    <article class="event-card">
      <h3>${event.title}</h3>
      <p>${event.location}</p>
    </article>
  `;
}
```

Contoh tersebut hanya menggambarkan proses membuat kartu menggunakan JavaScript. Kode asli COLLEST memiliki struktur dan field sendiri.

Jika dosen meminta mengubah warna, ukuran, atau jarak kartu, biasanya yang diubah adalah CSS, bukan query database.

## 12.5 Jika dosen meminta menambahkan pilihan divisi atau posisi

Pada halaman Event, pilihan divisi dan posisi berhubungan dengan data event.

Fungsi yang perlu diperiksa:

```javascript
renderDivision()
currentDivision()
fillRoleOptions()
updatePreview()
```

Contoh alurnya:

```text
Pengguna membuka detail event
        ↓
Data divisi ditampilkan
        ↓
Pengguna memilih divisi
        ↓
Program membaca divisi terpilih
        ↓
fillRoleOptions()
        ↓
Pilihan posisi ditampilkan
        ↓
Preview pendaftaran diperbarui
```

Jika dosen meminta menambahkan pilihan posisi, jangan hanya menambahkan tulisan pada HTML. Pastikan data posisi pada event juga tersedia dan terhubung dengan pilihan divisi.

## 12.6 Jika dosen meminta mengubah kuota panitia

Kuota berkaitan dengan data posisi atau divisi pada event.

Bagian yang perlu diperiksa:
- Form pengelolaan event di `admin-panel.js`.
- `events_controller.py`.
- Struktur tabel pada `schema.sql`.
- Proses penerimaan pendaftaran di `applications_controller.py`.

Contoh konsep perubahan kuota:

```sql
UPDATE event_roles
SET quota = 20
WHERE id = 1;
```

Nama tabel dan kolom di atas merupakan ilustrasi. Periksa schema dan controller untuk mengetahui struktur yang sebenarnya.

Penting: Mengubah angka kuota pada tampilan saja tidak otomatis mengubah aturan penerimaan pendaftar. Backend juga harus menggunakan nilai kuota terbaru saat memproses status accepted.

## 12.7 Jika dosen meminta mengubah deadline pendaftaran

Deadline digunakan untuk menentukan apakah pendaftaran masih dapat dilakukan.

Bagian yang perlu diperiksa:
- Data event.
- `events-store.js`.
- `events.js`.
- Validasi pada backend.

Jika deadline diperpanjang, perubahan data dilakukan melalui pengelolaan event di Admin. Setelah itu, aturan pendaftaran harus membaca deadline yang terbaru.

Contoh logika sederhana:

```javascript
if (today > deadline) {
  // Pendaftaran sudah ditutup
}
```

Contoh tersebut hanya ilustrasi. Periksa implementasi sebenarnya sebelum mengubah aturan tanggal.

## 12.8 Jika dosen meminta mengubah proses pendaftaran panitia

Pendaftaran panitia menggunakan operasi CREATE.

Alur:

```text
Pengguna membuka detail event
        ↓
Memilih divisi dan posisi
        ↓
Mengisi alasan pendaftaran
        ↓
JavaScript memvalidasi form
        ↓
API POST /api/applications
        ↓
applications_routes.py
        ↓
applications_controller.py
        ↓
Validasi pendaftaran
        ↓
INSERT ke database
        ↓
Status awal pending
```

Backend menangani validasi dan aturan pendaftaran, termasuk pemeriksaan apakah pengguna sudah memiliki pendaftaran dan apakah posisi masih memenuhi aturan kuota.

Contoh konsep SQL:

```sql
INSERT INTO applications
(user_id, event_id, status)
VALUES (1, 1, 'pending');
```

Query tersebut hanya ilustrasi. Pendaftaran sebenarnya dapat memiliki field tambahan seperti kode pendaftaran, posisi, dan alasan.

## 12.9 Jika dosen meminta mengubah status pendaftaran dari halaman Event

Pengguna biasa dan Organizer memiliki hak akses berbeda.

Pengguna biasa dapat melihat pendaftarannya sendiri dan melakukan tindakan yang diizinkan sistem.

Organizer dapat meninjau pendaftaran dan mengubah status melalui halaman Admin.

Status pendaftaran:
- pending
- accepted
- rejected

Jangan menyamakan fitur pendaftaran pada halaman Event dengan fitur persetujuan pada halaman Admin.

---

# 13. RANGKUMAN: JIKA DOSEN MEMINTA MENGUBAH BAGIAN TERTENTU

| Permintaan dosen | File awal yang diperiksa | Proses lanjutan |
|---|---|---|
| Mengubah judul Home | `index.html` | CSS jika tampilan berubah |
| Mengubah tombol login | `index.html`, `home.js` | `auth.js` jika proses klik berubah |
| Mengubah validasi login | `home.js`, `auth.js` | `auth_controller.py` |
| Menambahkan input registrasi | `index.html`, `home.js` | `auth_controller.py`, `schema.sql` jika disimpan |
| Mengubah nama profil | `auth.js` | `auth_controller.py` |
| Menambah event | `admin-panel.js` | `events_routes.py`, `events_controller.py` |
| Mengubah tanggal event | `admin-panel.js` | `events_controller.py` |
| Mengubah kuota | `admin-panel.js` | `events_controller.py`, `applications_controller.py` |
| Mengubah status pendaftar | `admin-panel.js` | `applications_controller.py` |
| Mengubah harga vendor | `admin-panel.js` | `vendors_controller.py` |
| Mengubah statistik Admin | `admin-panel.js` | `admin_controller.py` |
| Mengubah tampilan kartu event | `events.js` | CSS halaman Event |
| Mengubah pilihan divisi | `events.js` | `events-store.js`, data event |
| Mengubah pilihan posisi | `events.js` | Data divisi/role |
| Mengubah deadline pendaftaran | Admin form | `events_controller.py`, validasi pendaftaran |
| Mengubah proses pendaftaran | `events.js` | `applications_routes.py`, `applications_controller.py` |

---

# 14. POLA BERPIKIR SAAT DIMINTA MENGUBAH CODINGAN

Ketika dosen meminta perubahan, jangan langsung mengubah kode secara acak. Gunakan langkah berikut:

**Langkah 1 — Tentukan perubahan yang diminta.**

Contoh: Dosen meminta harga paket vendor dinaikkan.

**Langkah 2 — Cari sumber data.**

Apakah harga berasal dari file JavaScript atau database?

**Langkah 3 — Cari fungsi yang mengelola data.**

Contoh: `submitVendor()` untuk pengiriman form vendor.

**Langkah 4 — Tentukan lapisan yang harus diubah.**

Apakah cukup frontend, perlu backend, atau juga perlu perubahan database?

**Langkah 5 — Periksa validasi.**

Pastikan data baru memenuhi aturan sistem.

**Langkah 6 — Periksa penyimpanan.**

Pastikan perubahan tidak hanya tampil di layar, tetapi tersimpan jika memang seharusnya permanen.

**Langkah 7 — Uji hasilnya.**

Periksa apakah perubahan berhasil, data tetap konsisten, dan fitur lain tidak terganggu.

## 15. PERTANYAAN TAMBAHAN DOSEN

**Q: Apa fungsi halaman Admin?**

A: Halaman Admin digunakan Organizer untuk mengelola event, vendor, pendaftaran, pesanan, kategori, statistik, dan activity log.

**Q: Apa fungsi `submitEvent()`?**

A: Fungsi tersebut mengambil data dari form event dan mengirimkannya ke backend untuk disimpan atau diperbarui.

**Q: Apa fungsi `loadEvents()`?**

A: Mengambil data event dari API agar dapat ditampilkan pada dashboard Admin.

**Q: Apa perbedaan `loadStats()` dan `loadEvents()`?**

A: `loadStats()` mengambil ringkasan statistik dashboard, sedangkan `loadEvents()` mengambil daftar data event.

**Q: Kalau harga vendor diubah, apakah cukup mengubah format Rupiah?**

A: Tidak. Format Rupiah hanya mengubah tampilan angka. Nilai harga aslinya harus diperbarui pada sumber data harga, baik file data maupun database sesuai implementasinya.

**Q: Apa fungsi halaman Home?**

A: Halaman Home merupakan halaman utama yang menangani tampilan awal serta proses login dan registrasi pengguna.

**Q: Apa fungsi `auth.js`?**

A: Mengelola fungsi autentikasi di frontend, seperti login, registrasi, logout, dan pengelolaan sesi pengguna.

**Q: Apa perbedaan `home.js` dan `auth.js`?**

A: `home.js` menangani interaksi form pada halaman utama, sedangkan `auth.js` menyediakan fungsi autentikasi yang digunakan untuk berkomunikasi dengan backend.

**Q: Mengapa password disimpan dalam bentuk hash?**

A: Untuk meningkatkan keamanan. Database tidak menyimpan password asli sebagai teks biasa.

**Q: Apa fungsi halaman Event?**

A: Menampilkan daftar dan detail event serta menyediakan fasilitas pendaftaran kepanitiaan.

**Q: Apa fungsi `renderCard()`?**

A: Membentuk tampilan kartu event berdasarkan data yang diterima.

**Q: Apa fungsi `fillRoleOptions()`?**

A: Mengisi pilihan posisi atau role berdasarkan divisi yang dipilih pengguna.

**Q: Apa fungsi `updatePreview()`?**

A: Memperbarui tampilan preview form sesuai pilihan dan data yang sedang dimasukkan pengguna.

**Q: Apa perbedaan halaman Event dan halaman Admin dalam mengelola pendaftaran?**

A: Halaman Event digunakan pengguna untuk mengirim pendaftaran, sedangkan halaman Admin digunakan Organizer untuk melihat, meninjau, dan mengubah status pendaftaran.

**Q: Kalau kuota diubah, apakah frontend saja cukup?**

A: Tidak. Backend juga harus menggunakan nilai kuota terbaru ketika memvalidasi penerimaan pendaftar.

**Q: Kalau ingin mengubah deadline event, bagian mana yang diperiksa?**

A: Form pengelolaan event di Admin, proses update event di backend, serta validasi pendaftaran yang menggunakan deadline tersebut.

**Q: Mengapa tidak semua perubahan harus menggunakan SQL?**

A: Karena sebagian perubahan hanya menyangkut tampilan atau logika frontend. SQL diperlukan ketika data perlu dibaca atau diubah pada database melalui backend.

**Q: Apa perbedaan POST, PUT, dan PATCH?**

A: POST biasanya digunakan untuk menambahkan data, PUT untuk memperbarui data secara lebih menyeluruh, sedangkan PATCH untuk memperbarui sebagian data.

---

**INGAT:** Kalau dosen meminta mengubah fitur, cari dulu sumber datanya, kemudian fungsi yang mengolah data, lalu ikuti alur frontend → API → route → controller → database. Tidak semua perubahan harus dilakukan di database, tetapi perubahan data permanen harus dipastikan tersimpan di sumber data yang benar.