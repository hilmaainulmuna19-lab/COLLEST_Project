/**
 * COLLEST — Beranda (index.html)
 * - Judul, tagline, deskripsi, dan tombol Login.
 * - Masuk / daftar akun lewat API (server + database).
 * - Pencarian event / vendor (mengarah ke events.html?q= atau vendors.html?q=).
 * - Penjelasan Collest (statis di index.html).
 * - Latar tile dibuat otomatis oleh js/shared/ui.js (body.has-tiles), sama seperti halaman lain.
 */
import '../shared/ui.js';
import { eventStore, escapeHtml } from '../features/events-store.js';
import { login, logout, register, getSession, initials, isOrganizer } from '../shared/auth.js';

const $ = (id) => document.getElementById(id);

/* ---------- Toast ---------- */
let toastTimer;
function toast(msg) {
  const el = $('toast');
  el.textContent = msg;
  el.classList.add('is-show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('is-show'), 2400);
}

/* ---------- Menu mobile ---------- */
const menuBtn = $('menuBtn'), mobileMenu = $('mobileMenu');
menuBtn.addEventListener('click', () => {
  const open = mobileMenu.classList.toggle('is-open');
  menuBtn.setAttribute('aria-expanded', String(open));
});

/* ---------- Pencarian: event atau vendor ---------- */
const SUGGEST = {
  events: { ph: 'Event apa yang kamu cari?', hint: 'Contoh: Musik, Bazaar, Workshop, nama event, atau lokasi', list: async () => {
    let ev = [];
    try { ev = (await eventStore.list()).filter((e) => e.status === 'published'); } catch { /* server mati: tanpa saran */ }
    return [...new Set([...ev.map((e) => e.title), ...ev.map((e) => e.category), ...ev.map((e) => e.organizer)])];
  } },
  vendors: { ph: 'Vendor jenis apa yang kamu butuhkan?', hint: 'Contoh: Catering, Sound System, Panggung, Fotografi, atau area seperti Depok', list: async () =>
    ['Catering', 'Konsumsi', 'Sound System', 'Lighting', 'Panggung', 'Tenda', 'Fotografi', 'Videografi', 'Dokumentasi', 'Drone', 'Depok', 'Jakarta', 'Bogor', 'Bekasi', 'Tangerang Selatan'] }
};
async function applySearchType() {
  const cfg = SUGGEST[$('searchType').value];
  $('searchInput').placeholder = cfg.ph;
  $('searchHint').textContent = cfg.hint;
  const items = await cfg.list();
  $('searchSuggest').innerHTML = items.map((v) => `<option value="${escapeHtml(v)}"></option>`).join('');
}
$('searchType').addEventListener('change', applySearchType);
$('homeSearch').addEventListener('submit', (ev) => {
  ev.preventDefault();
  const q = $('searchInput').value.trim();
  const page = $('searchType').value === 'vendors' ? 'vendors.html' : 'events.html';
  location.href = q ? `${page}?q=${encodeURIComponent(q)}` : page;
});
applySearchType();

/* ---------- Masuk / daftar (akun di database; role dicocokkan di server) ---------- */
const modal = $('loginModal'), userMenu = $('userMenu');

function renderUser() {
  const s = getSession();
  const btn = $('userBtn');
  btn.classList.toggle('is-user', !!s);
  $('userIcon').style.display = s ? 'none' : '';
  $('userInitials').hidden = !s;
  $('userInitials').textContent = s ? initials(s.name) : '';
  btn.setAttribute('aria-label', s ? `Akun ${s.name}` : 'Masuk');
  btn.title = s ? s.name : 'Masuk';
  btn.setAttribute('aria-haspopup', s ? 'menu' : 'dialog');

  // Setelah login, tombol Login hilang. Fitur sudah tersedia di navbar.
  $('heroBtn').hidden = !!s;
  $('heroHint').textContent = s
    ? `Halo, ${s.name.split(' ')[0]}!`
    : 'Belum punya akun? Daftar lewat tombol Login.';

  $('adminLink').hidden = !isOrganizer(s);
  if (s) { $('userMenuName').textContent = s.name; $('userMenuMeta').textContent = `NIM ${s.nim} · @${s.username}`; }
  else userMenu.hidden = true;
}

/* Satu dialog, dua tampilan: Masuk dan Daftar */
function showAuthView(view) {
  const reg = view === 'register';
  $('loginForm').hidden = reg;
  $('switchToRegister').hidden = reg;
  $('registerForm').hidden = !reg;
  $('authNote').hidden = reg;
  $('loginTitle').textContent = reg ? 'Daftar akun Collest' : 'Masuk ke Collest';
  $('loginError').hidden = true;
  $('registerError').hidden = true;
  (reg ? $('regName') : $('loginUser')).focus();
}

/* Tampilkan/sembunyikan kolom Kode Khusus Panitia (2FA) sesuai radio role yang dipilih */
function syncPanitiaCodeFields() {
  const loginRole = (document.querySelector('input[name="loginRole"]:checked') || {}).value;
  const regRole = (document.querySelector('input[name="regRole"]:checked') || {}).value;
  const loginIsOrg = loginRole === 'organizer';
  const regIsOrg = regRole === 'organizer';

  $('loginPanitiaCodeGroup').hidden = !loginIsOrg;
  $('loginPanitiaCode').required = loginIsOrg;
  if (!loginIsOrg) $('loginPanitiaCode').value = '';

  $('regPanitiaCodeGroup').hidden = !regIsOrg;
  $('regPanitiaCode').required = regIsOrg;
  if (!regIsOrg) $('regPanitiaCode').value = '';
}

document.querySelectorAll('input[name="loginRole"], input[name="regRole"]').forEach((el) => {
  el.addEventListener('change', syncPanitiaCodeFields);
});

function openLogin(view = 'login') {
  $('loginForm').reset();   // reset juga mengembalikan pilihan role ke Mahasiswa
  $('registerForm').reset();
  syncPanitiaCodeFields();
  userMenu.hidden = true;
  modal.showModal();
  showAuthView(view);
}

$('heroBtn').addEventListener('click', () => {
  if (!getSession()) openLogin();
});
$('showRegisterBtn').addEventListener('click', () => { syncPanitiaCodeFields(); showAuthView('register'); });
$('showLoginBtn').addEventListener('click', () => { syncPanitiaCodeFields(); showAuthView('login'); });

$('userBtn').addEventListener('click', (ev) => {
  ev.stopPropagation();
  if (getSession()) userMenu.hidden = !userMenu.hidden; else openLogin();
});
document.addEventListener('click', (ev) => { if (!userMenu.hidden && !userMenu.contains(ev.target)) userMenu.hidden = true; });
document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') userMenu.hidden = true; });

$('closeLoginBtn').addEventListener('click', () => modal.close());
modal.addEventListener('click', (ev) => { if (ev.target === modal) modal.close(); });

/** Matikan tombol submit selama permintaan ke server berjalan (cegah klik ganda). */
async function withBusy(form, fn) {
  const btn = form.querySelector('button[type="submit"]');
  btn.disabled = true;
  try { await fn(); } finally { btn.disabled = false; }
}

$('loginForm').addEventListener('submit', (ev) => {
  ev.preventDefault();
  $('loginError').hidden = true;
  withBusy($('loginForm'), async () => {
    const role = (document.querySelector('input[name="loginRole"]:checked') || {}).value;
    const r = await login($('loginUser').value, $('loginPass').value, role, $('loginPanitiaCode').value);
    if (!r.ok) { $('loginError').textContent = r.error; $('loginError').hidden = false; return; }
    modal.close();
    if (r.user.role === 'organizer') { location.href = 'admin.html'; return; }
    renderUser();
    toast(`Halo, ${r.user.name}! Kamu sudah masuk.`);
  });
});

$('registerForm').addEventListener('submit', (ev) => {
  ev.preventDefault();
  $('registerError').hidden = true;
  withBusy($('registerForm'), async () => {
    const role = (document.querySelector('input[name="regRole"]:checked') || {}).value || 'user';
    const r = await register({
      full_name: $('regName').value,
      nim: $('regNim').value,
      email: $('regEmail').value,
      username: $('regUser').value,
      password: $('regPass').value,
      role,
      panitia_code: role === 'organizer' ? $('regPanitiaCode').value.trim() : ''
    });
    if (!r.ok) {
      const all = Object.values(r.fields || {});
      $('registerError').textContent = all.length ? all.join(' ') : r.error;
      $('registerError').hidden = false;
      return;
    }
    modal.close();
    if (r.user.role === 'organizer') { location.href = 'admin.html'; return; }
    renderUser();
    toast(`Akun dibuat. Selamat datang, ${r.user.name}!`);
  });
});

$('logoutBtn').addEventListener('click', async () => { await logout(); renderUser(); toast('Kamu sudah keluar.'); });

renderUser();

// Dari halaman lain: index.html?login=1 membuka dialog login
if (new URLSearchParams(location.search).get('login') === '1') {
  history.replaceState(null, '', location.pathname);
  if (!getSession()) openLogin();
}
