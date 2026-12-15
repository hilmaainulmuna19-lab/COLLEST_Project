
/**
 * COLLEST — Tombol akun pada header halaman dalam.
 *
 * Belum login:
 * Menampilkan tombol menuju halaman login.
 *
 * Sudah login:
 * Menampilkan inisial pengguna dan menu akun.
 */

import {
  getSession,
  sessionReady,
  logout,
  initials,
  isOrganizer
} from './auth.js';

/* =========================================
   1. MENGAMBIL ELEMEN HEADER
   ========================================= */

const inner = document.querySelector('.header__inner');
const burger = document.getElementById('mobileMenuBtn');

/* =========================================
   2. MEMBUAT TOMBOL AKUN
   ========================================= */

if (inner && burger && !inner.querySelector('.acct')) {
  const tools = document.createElement('div');
  tools.className = 'header__tools';

  const acct = document.createElement('div');
  acct.className = 'acct';

  // Tempatkan tombol akun dan menu navigasi dalam satu wadah.
  inner.insertBefore(tools, burger);
  tools.append(acct, burger);

  /* Ikon akun dalam bentuk SVG. */
  const userIcon = `
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <circle cx="12" cy="8" r="4"></circle>
      <path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"></path>
    </svg>
  `;

  /* Mengamankan teks sebelum dimasukkan ke HTML. */
  const esc = (value) => {
    return String(value ?? '').replace(/[&<>"']/g, (char) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    })[char]);
  };

  /* =========================================
     3. MENAMPILKAN TAMPILAN AKUN
     ========================================= */

  function render() {
    const session = getSession();

    // Kondisi pengguna belum login.
    if (!session) {
      acct.innerHTML = `
        <a
          class="acct__btn"
          href="index.html?login=1"
          aria-label="Masuk"
          title="Masuk"
        >
          ${userIcon}
        </a>
      `;

      return;
    }

    // Kondisi pengguna sudah login.
    const name = esc(session.name);
    const nim = esc(session.nim);
    const userInitials = esc(initials(session.name));

    const organizerButton = isOrganizer(session)
      ? `
        <a
          class="btn btn--primary btn--sm"
          href="admin.html"
          style="margin-bottom:.5rem;"
        >
          Area Organizer
        </a>
      `
      : '';

    acct.innerHTML = `
      <button
        class="acct__btn is-user"
        type="button"
        aria-haspopup="menu"
        aria-expanded="false"
        aria-label="Akun ${name}"
        title="${name}"
      >
        ${userInitials}
      </button>

      <div class="acct__menu" hidden>
        <div class="acct__name">${name}</div>
        <div class="acct__meta">NIM ${nim}</div>

        ${organizerButton}

        <button
          class="btn btn--secondary btn--sm"
          type="button"
          data-logout
        >
          Keluar
        </button>
      </div>
    `;
  }

  /* =========================================
     4. MEMBUKA DAN MENUTUP MENU AKUN
     ========================================= */

  acct.addEventListener('click', async (event) => {
    const logoutButton = event.target.closest('[data-logout]');

    // Jika tombol keluar diklik.
    if (logoutButton) {
      logoutButton.disabled = true;

      try {
        await logout();
        render();

        if (document.body.dataset.requiresLogin) {
          location.href = 'index.html';
        }
      } catch (error) {
        console.error('Gagal keluar:', error);
        logoutButton.disabled = false;
      }

      return;
    }

    // Jika tombol akun diklik.
    const accountButton = event.target.closest('.acct__btn.is-user');
    const menu = acct.querySelector('.acct__menu');

    if (accountButton && menu) {
      menu.hidden = !menu.hidden;

      accountButton.setAttribute(
        'aria-expanded',
        String(!menu.hidden)
      );
    }
  });

  /* =========================================
     5. MENUTUP MENU SAAT KLIK DI LUAR
     ========================================= */

  document.addEventListener('click', (event) => {
    const menu = acct.querySelector('.acct__menu');
    const button = acct.querySelector('.acct__btn.is-user');

    if (menu && !menu.hidden && !acct.contains(event.target)) {
      menu.hidden = true;
      button?.setAttribute('aria-expanded', 'false');
    }
  });

    /* =========================================
     6. TAMPILKAN AKUN SAAT HALAMAN DIMUAT
     ========================================= */

  sessionReady
    .then(() => {
      render();
    })
    .catch((error) => {
      console.error('Gagal memuat sesi akun:', error);
      render();
    });
} 