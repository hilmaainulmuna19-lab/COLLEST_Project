
/**
 * COLLEST — UI bersama.
 * Mengatur tile dekoratif pada bagian atas halaman.
 * Memuat animasi dan fitur akun yang digunakan bersama.
 */

import './fx.js';
import './account.js';

/* =========================================
   1. MEMBUAT TILE DEKORATIF
   ========================================= */

export function buildTiles(box) {
  // Hentikan fungsi jika elemen tujuan tidak ditemukan.
  if (!box) return;

  const width = window.innerWidth;

  // Jumlah kolom menyesuaikan ukuran layar.
  const cols = width < 560 ? 8 : width < 900 ? 11 : 15;
  const rows = 4;

  box.style.setProperty('--cols', cols);

  // Warna tile dari biru, abu-abu, hingga oranye.
  const ramp = (t) => {
    if (t < 0.42) {
      return ['#3b82f6', '#6aa0ff', '#a9c6ff', '#dbe7ff'];
    }

    if (t < 0.72) {
      return ['#1d4ed8', '#AEBBCF', '#8e9ab3', '#d5dbe8'];
    }

    return ['#f97316', '#ff9a3d', '#ffc08a', '#ffe0c2'];
  };

  // Angka awal agar pola tile tetap konsisten.
  let seed = 7;

  const random = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };

  let html = '';

  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      const position = col / (cols - 1);
      const palette = ramp(position);

      // Beberapa posisi dikosongkan agar pola tidak terlalu padat.
      const empty = random() < 0.2 + row * 0.12;

      if (empty) {
        html += '<div class="tile"></div>';
        continue;
      }

      const colorIndex = Math.min(
        3,
        Math.floor(random() * 4 + row * 0.35)
      );

      const color = palette[colorIndex];
      const opacity = (0.55 + random() * 0.45).toFixed(2);

      // Sebagian tile diberi aksen bintang.
      const isStar = random() < 0.09;

      const starColor = position > 0.7
        ? '#f97316'
        : '#3b82f6';

      const className = isStar
        ? 'tile tile--star'
        : 'tile';

      const starStyle = isStar
        ? `;--s:${starColor}`
        : '';

      html += `
        <div
          class="${className}"
          style="
            --t:linear-gradient(135deg, ${color}, ${palette[3]});
            --o:${opacity}${starStyle};
          "
        ></div>
      `;
    }
  }

  // Memasang seluruh tile sekaligus.
  box.innerHTML = html;
}

/* =========================================
   2. MEMANTAU PERUBAHAN UKURAN LAYAR
   ========================================= */

export function watchResize(box) {
  if (!box) return;

  let lastWidth = window.innerWidth;

  window.addEventListener('resize', () => {
    const currentWidth = window.innerWidth;

    // Bangun ulang tile hanya jika perubahan lebar cukup besar.
    if (Math.abs(currentWidth - lastWidth) > 80) {
      lastWidth = currentWidth;
      buildTiles(box);
    }
  });
}

/* =========================================
   3. MEMASANG TILE OTOMATIS
   ========================================= */

// Hanya berjalan pada halaman yang menggunakan class has-tiles.
if (
  document.body.classList.contains('has-tiles') &&
  !document.getElementById('heroTiles')
) {
  const box = document.createElement('div');

  box.className = 'hero__tiles hero__tiles--page';
  box.id = 'heroTiles';

  // Tile hanya dekorasi, bukan elemen interaktif.
  box.setAttribute('aria-hidden', 'true');

  document.body.prepend(box);

  buildTiles(box);
  watchResize(box);
}
