
/**
 * COLLEST — Beranda (index.html)
 * - Mengatur pencarian event dan vendor.
 * - Mengatur Login dan Register melalui API Backend.
 * - Mengatur menu akun dan logout.
 * - Mengatur fitur tampil/sembunyikan kata sandi.
 */

import '../shared/ui.js';

import { eventStore, escapeHtml } from '../features/events-store.js';

import {
  login,
  logout,
  register,
  getSession,
  initials,
  isOrganizer
} from '../shared/auth.js';

const $ = (id) => document.getElementById(id);


/* =========================================================
   1. TOAST / NOTIFIKASI
   ========================================================= */

let toastTimer;

function toast(msg) {
  const el = $('toast');

  el.textContent = msg;
  el.classList.add('is-show');

  clearTimeout(toastTimer);

  toastTimer = setTimeout(() => {
    el.classList.remove('is-show');
  }, 2400);
}


/* =========================================================
   2. MENU MOBILE
   ========================================================= */

const menuBtn = $('menuBtn');
const mobileMenu = $('mobileMenu');

menuBtn.addEventListener('click', () => {

  const open = mobileMenu.classList.toggle('is-open');

  menuBtn.setAttribute('aria-expanded', String(open));

});


/* =========================================================
   3. PENCARIAN EVENT DAN VENDOR
   ========================================================= */

const SUGGEST = {

  events: {
    ph: 'Event apa yang kamu cari?',
    hint: 'Contoh: Musik, Bazaar, Workshop, nama event, atau lokasi',

    list: async () => {

      let ev = [];

      try {
        ev = (await eventStore.list())
          .filter((e) => e.status === 'published');
      } catch {
        // Jika server tidak tersedia, saran dikosongkan.
      }

      return [
        ...new Set([
          ...ev.map((e) => e.title),
          ...ev.map((e) => e.category),
          ...ev.map((e) => e.organizer)
        ])
      ];
    }
  },

  vendors: {
    ph: 'Vendor jenis apa yang kamu butuhkan?',
    hint: 'Contoh: Catering, Sound System, Panggung, Fotografi, atau area seperti Depok',

    list: async () => [
      'Catering',
      'Konsumsi',
      'Sound System',
      'Lighting',
      'Panggung',
      'Tenda',
      'Fotografi',
      'Videografi',
      'Dokumentasi',
      'Drone',
      'Depok',
      'Jakarta',
      'Bogor',
      'Bekasi',
      'Tangerang Selatan'
    ]
  }

};


async function applySearchType() {

  const cfg = SUGGEST[$('searchType').value];

  $('searchInput').placeholder = cfg.ph;
  $('searchHint').textContent = cfg.hint;

  const items = await cfg.list();

  $('searchSuggest').innerHTML = items
    .map((v) => `<option value="${escapeHtml(v)}"></option>`)
    .join('');

}


$('searchType').addEventListener('change', applySearchType);


$('homeSearch').addEventListener('submit', (ev) => {

  ev.preventDefault();

  const q = $('searchInput').value.trim();

  const page = $('searchType').value === 'vendors'
    ? 'vendors.html'
    : 'events.html';

  location.href = q
    ? `${page}?q=${encodeURIComponent(q)}`
    : page;

});


applySearchType();


/* =========================================================
   4. SHOW / HIDE PASSWORD
   ========================================================= */

// Ikon mata terbuka.
const eyeOpen = `
  <svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/>
    <circle cx="12" cy="12" r="3"/>
  </svg>
`;

// Ikon mata dicoret.
const eyeClosed = `
  <svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="m3 3 18 18"/>
    <path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/>
    <path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7s-3.6 7-10 7c-1.2 0-2.3-.2-3.3-.6"/>
    <path d="M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7"/>
  </svg>
`;


/*
 * Ambil seluruh tombol mata dari HTML.
 * data-password-toggle berisi ID input yang dikendalikan.
 */
document.querySelectorAll('[data-password-toggle]').forEach((button) => {

  button.addEventListener('click', () => {

    const input = $(button.dataset.passwordToggle);

    if (!input) return;

    const isHidden = input.type === 'password';

    // Ubah tipe input.
    input.type = isHidden ? 'text' : 'password';

    // Ganti ikon mata.
    button.innerHTML = isHidden ? eyeClosed : eyeOpen;

    // Perbarui keterangan aksesibilitas.
    button.setAttribute(
      'aria-label',
      isHidden
        ? 'Sembunyikan kata sandi'
        : 'Tampilkan kata sandi'
    );

    button.setAttribute('aria-pressed', String(isHidden));

    // Fokus tetap pada input password.
    input.focus();

  });

});


/* =========================================================
   5. LOGIN DAN REGISTER
   ========================================================= */

const modal = $('loginModal');
const userMenu = $('userMenu');


/* ---------- Render data akun ---------- */

function renderUser() {

  const s = getSession();

  const btn = $('userBtn');

  btn.classList.toggle('is-user', !!s);

  $('userIcon').style.display = s ? 'none' : '';

  $('userInitials').hidden = !s;

  $('userInitials').textContent = s
    ? initials(s.name)
    : '';

  btn.setAttribute(
    'aria-label',
    s ? `Akun ${s.name}` : 'Masuk'
  );

  btn.title = s ? s.name : 'Masuk';
  btn.setAttribute(
    'aria-haspopup',
    s ? 'menu' : 'dialog'
  );
  $('heroBtn').hidden = !!s;

  $('heroHint').textContent = s
    ? `Halo, ${s.name.split(' ')[0]}!`
    : 'Belum punya akun? Daftar lewat tombol Login.';

  $('adminLink').hidden = !isOrganizer(s);

  if (s) {

    $('userMenuName').textContent = s.name;

    $('userMenuMeta').textContent =
      `NIM ${s.nim} · @${s.username}`;

  } else {

    userMenu.hidden = true;

  }

}


/* ---------- Ganti tampilan Login / Register ---------- */

function showAuthView(view) {

  const reg = view === 'register';

  $('loginForm').hidden = reg;

  $('switchToRegister').hidden = reg;

  $('registerForm').hidden = !reg;

  $('authNote').hidden = reg;

  $('loginTitle').textContent = reg
    ? 'Daftar akun Collest'
    : 'Masuk ke Collest';

  $('loginError').hidden = true;

  $('registerError').hidden = true;

  (reg ? $('regName') : $('loginUser')).focus();

}


/* ---------- Atur Kode Verifikasi Panitia ---------- */

function syncPanitiaCodeFields() {

  const loginRole =
    (document.querySelector('input[name="loginRole"]:checked') || {}).value;

  const regRole =
    (document.querySelector('input[name="regRole"]:checked') || {}).value;

  const loginIsOrg = loginRole === 'organizer';

  const regIsOrg = regRole === 'organizer';


  // Kolom kode Login.
  $('loginPanitiaCodeGroup').hidden = !loginIsOrg;

  $('loginPanitiaCode').required = loginIsOrg;

  if (!loginIsOrg) {
    $('loginPanitiaCode').value = '';
  }


  // Kolom kode Register.
  $('regPanitiaCodeGroup').hidden = !regIsOrg;

  $('regPanitiaCode').required = regIsOrg;

  if (!regIsOrg) {
    $('regPanitiaCode').value = '';
  }

}


/* Jalankan perubahan ketika role dipilih. */
document.querySelectorAll(
  'input[name="loginRole"], input[name="regRole"]'
).forEach((el) => {

  el.addEventListener('change', syncPanitiaCodeFields);

});


/* ---------- Buka modal ---------- */

function openLogin(view = 'login') {

  $('loginForm').reset();

  $('registerForm').reset();

  // Reset status tombol mata setelah form direset.
  document.querySelectorAll('[data-password-toggle]').forEach((button) => {

    const input = $(button.dataset.passwordToggle);

    if (!input) return;

    input.type = 'password';

    button.innerHTML = eyeOpen;

    button.setAttribute('aria-label', 'Tampilkan kata sandi');

    button.setAttribute('aria-pressed', 'false');

  });

  syncPanitiaCodeFields();

  userMenu.hidden = true;

  modal.showModal();

  showAuthView(view);

}


/* ---------- Tombol Login dan Register ---------- */

$('heroBtn').addEventListener('click', () => {

  if (!getSession()) {
    openLogin();
  }

});


$('showRegisterBtn').addEventListener('click', () => {

  syncPanitiaCodeFields();

  showAuthView('register');

});


$('showLoginBtn').addEventListener('click', () => {

  syncPanitiaCodeFields();

  showAuthView('login');

});


/* ---------- Menu akun ---------- */

$('userBtn').addEventListener('click', (ev) => {

  ev.stopPropagation();

  if (getSession()) {
    userMenu.hidden = !userMenu.hidden;
  } else {
    openLogin();
  }

});


document.addEventListener('click', (ev) => {

  if (
    !userMenu.hidden &&
    !userMenu.contains(ev.target)
  ) {
    userMenu.hidden = true;
  }

});


document.addEventListener('keydown', (ev) => {

  if (ev.key === 'Escape') {
    userMenu.hidden = true;
  }

});


/* ---------- Tutup modal ---------- */

$('closeLoginBtn').addEventListener('click', () => {

  modal.close();

});


modal.addEventListener('click', (ev) => {

  if (ev.target === modal) {
    modal.close();
  }

});


/* ---------- Pengamanan tombol submit ---------- */

async function withBusy(form, fn) {

  const btn = form.querySelector('button[type="submit"]');

  btn.disabled = true;

  try {

    await fn();

  } finally {

    btn.disabled = false;

  }

}


/* =========================================================
   6. PROSES LOGIN
   ========================================================= */

$('loginForm').addEventListener('submit', (ev) => {

  ev.preventDefault();

  $('loginError').hidden = true;

  withBusy($('loginForm'), async () => {

    const role =
      (document.querySelector('input[name="loginRole"]:checked') || {}).value;

    const r = await login(
      $('loginUser').value,
      $('loginPass').value,
      role,
      $('loginPanitiaCode').value
    );

    if (!r.ok) {

      $('loginError').textContent = r.error;

      $('loginError').hidden = false;

      return;

    }

    modal.close();

    if (r.user.role === 'organizer') {

      location.href = 'admin.html';

      return;

    }

    renderUser();

    toast(`Halo, ${r.user.name}! Kamu sudah masuk.`);

  });

});


/* =========================================================
   7. PROSES REGISTER
   ========================================================= */

$('registerForm').addEventListener('submit', (ev) => {

  ev.preventDefault();

  $('registerError').hidden = true;

  withBusy($('registerForm'), async () => {

    const role =
      (document.querySelector('input[name="regRole"]:checked') || {}).value || 'user';

    const r = await register({

      full_name: $('regName').value,

      nim: $('regNim').value,

      email: $('regEmail').value,

      username: $('regUser').value,

      password: $('regPass').value,

      role,

      panitia_code: role === 'organizer'
        ? $('regPanitiaCode').value.trim()
        : ''

    });


    if (!r.ok) {

      const all = Object.values(r.fields || {});

      $('registerError').textContent =
        all.length ? all.join(' ') : r.error;

      $('registerError').hidden = false;

      return;

    }


    modal.close();

    if (r.user.role === 'organizer') {

      location.href = 'admin.html';

      return;

    }

    renderUser();

    toast(`Akun dibuat. Selamat datang, ${r.user.name}!`);

  });

});


/* =========================================================
   8. LOGOUT
   ========================================================= */

$('logoutBtn').addEventListener('click', async () => {

  await logout();

  renderUser();

  toast('Kamu sudah keluar.');

});


/* =========================================================
   9. INISIALISASI
   ========================================================= */

renderUser();


/* Jika berasal dari halaman lain dengan parameter login=1. */
if (new URLSearchParams(location.search).get('login') === '1') {

  history.replaceState(null, '', location.pathname);

  if (!getSession()) {
    openLogin();
  }

}