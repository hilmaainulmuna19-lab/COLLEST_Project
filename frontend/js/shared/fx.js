
/**
 * COLLEST — Lapisan animasi.
 *
 * GSAP + ScrollTrigger : animasi judul ketika masuk layar.
 * Motion               : efek hover pada card.
 * Lenis                : smooth scroll.
 * Page Transition      : fade saat berpindah halaman.
 *
 * Catatan:
 * - Card langsung terlihat ketika halaman dibuka.
 * - Tidak ada animasi card masuk yang menyebabkan konten terlambat.
 * - Jika library gagal dimuat, halaman tetap bisa digunakan.
 */

// ============================================================
// 1. PENGATURAN DASAR
// ============================================================

const root = document.documentElement;

const { gsap, ScrollTrigger, Lenis, Motion } = window;

const reduceMotion = window.matchMedia(
  '(prefers-reduced-motion: reduce)'
).matches;

// Selektor judul yang akan dianimasikan.
const TITLE_SEL =
  '.hero__title, .page-title, .about__title, .finder__title, [data-split]';

// Selektor card yang memiliki efek hover.
const HOVER_SEL = '.card, .ev-card, .fr-card';

// Menghapus class yang menyembunyikan judul sementara.
const releaseHold = () => {
  root.classList.remove('fx-hold');
};


// ============================================================
// 2. LENIS — SMOOTH SCROLL
// ============================================================

let lenis = null;

if (!reduceMotion && Lenis && gsap && ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);

  lenis = new Lenis({
    duration: 1.05,
    easing: (t) => Math.min(
      1,
      1.001 - Math.pow(2, -10 * t)
    ),
    smoothWheel: true,
    wheelMultiplier: 1,
    anchors: true,
    allowNestedScroll: true
  });

  // Sinkronisasi Lenis dengan ScrollTrigger.
  lenis.on('scroll', ScrollTrigger.update);

  // GSAP menjadi pengatur requestAnimationFrame.
  gsap.ticker.add((time) => {
    lenis.raf(time * 1000);
  });

  gsap.ticker.lagSmoothing(0);

  // Menghentikan scroll halaman belakang ketika dialog terbuka.
  const syncDialogs = () => {
    if (document.querySelector('dialog[open]')) {
      lenis.stop();
    } else {
      lenis.start();
    }
  };

  // Jalankan sekali saat halaman dimulai.
  syncDialogs();

  // Pantau perubahan atribut open pada dialog.
  new MutationObserver(syncDialogs).observe(document.body, {
    attributes: true,
    subtree: true,
    attributeFilter: ['open']
  });

} else if (gsap && ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
}


// ============================================================
// 3. JUDUL — ANIMASI PER KATA
// ============================================================

function splitWords(element) {
  const words = [];

  const walk = (node) => {
    [...node.childNodes].forEach((child) => {

      // Jika berupa elemen HTML, proses anaknya.
      if (child.nodeType === 1) {
        if (!child.matches('br')) {
          walk(child);
        }
        return;
      }

      // Lewati selain teks.
      if (child.nodeType !== 3) return;

      const fragment = document.createDocumentFragment();

      child.nodeValue.split(/(\s+)/).forEach((part, index) => {
        if (!part) return;

        // Pertahankan spasi.
        if (/^\s+$/.test(part)) {
          fragment.append(' ');
          return;
        }

        // Gabungkan tanda baca dengan kata sebelumnya jika perlu.
        const previous = child.previousSibling;

        if (
          index === 0 &&
          previous &&
          previous.nodeType === 1
        ) {
          const lastWord = [
            ...previous.querySelectorAll('.fx-word')
          ].pop();

          if (lastWord) {
            lastWord.append(part);
            return;
          }
        }

        // Buat elemen untuk setiap kata.
        const span = document.createElement('span');

        span.className = 'fx-word';
        span.setAttribute('aria-hidden', 'true');
        span.textContent = part;

        fragment.append(span);
        words.push(span);
      });

      child.replaceWith(fragment);
    });
  };

  const label = element.textContent
    .replace(/\s+/g, ' ')
    .trim();

  walk(element);

  // Membantu pembaca layar membaca judul secara utuh.
  element.setAttribute('aria-label', label);

  return words;
}


function setupTitles() {

  // Jika animasi tidak diperlukan, tampilkan judul langsung.
  if (reduceMotion || !gsap || !ScrollTrigger) {
    releaseHold();
    return;
  }

  document.querySelectorAll(TITLE_SEL).forEach((element) => {

    // Hindari memproses judul yang sama dua kali.
    if (element.dataset.fxSplit) return;

    element.dataset.fxSplit = '1';

    const words = splitWords(element);

    if (!words.length) return;

    gsap.set(words, {
      opacity: 0,
      y: '0.55em'
    });

    ScrollTrigger.create({
      trigger: element,
      start: 'top 88%',
      once: true,

      onEnter: () => {
        gsap.to(words, {
          opacity: 1,
          y: 0,
          duration: 0.75,
          ease: 'power3.out',
          stagger: 0.075,

          onComplete: () => {
            gsap.set(words, {
              clearProps: 'opacity,transform,will-change'
            });
          }
        });
      }
    });
  });

  releaseHold();
}


// ============================================================
// 4. CARD — EFEK HOVER SAJA
// ============================================================

const EASE_OUT = [0.22, 1, 0.36, 1];

// Mencatat card yang sudah dipasangi hover.
const hoveredCards = new WeakSet();


function setupCardHover(element) {

  if (!Motion || !Motion.hover || !Motion.animate) return;

  // Jangan pasang event berulang pada card yang sama.
  if (hoveredCards.has(element)) return;

  hoveredCards.add(element);

  // Efek hanya aktif pada perangkat yang mendukung hover.
  Motion.hover(element, () => {

    // Ketika kursor diarahkan ke card.
    Motion.animate(
      element,
      {
        y: -6,
        scale: 1.012
      },
      {
        duration: 0.25,
        ease: EASE_OUT
      }
    );

    // Ketika kursor meninggalkan card.
    return () => {
      Motion.animate(
        element,
        {
          y: 0,
          scale: 1
        },
        {
          duration: 0.3,
          ease: EASE_OUT
        }
      );
    };
  });
}


// Memeriksa card yang ada di halaman.
function scanCards(node) {

  if (!node || node.nodeType !== 1) return;

  // Jika elemen yang ditambahkan merupakan card.
  if (node.matches(HOVER_SEL)) {
    setupCardHover(node);
  }

  // Jika di dalam elemen terdapat card.
  node.querySelectorAll(HOVER_SEL).forEach((element) => {
    setupCardHover(element);
  });
}


function setupCards() {

  if (
    reduceMotion ||
    !Motion ||
    !Motion.hover ||
    !Motion.animate
  ) {
    return;
  }

  root.classList.add('fx-motion');

  // Pasang efek hover pada card yang sudah ada.
  scanCards(document.body);

  // Card baru dari hasil pencarian juga bisa mendapat efek hover.
  new MutationObserver((mutations) => {

    mutations.forEach((mutation) => {

      mutation.addedNodes.forEach((node) => {
        scanCards(node);
      });

    });

  }).observe(document.body, {
    childList: true,
    subtree: true
  });
}


// ============================================================
// 5. SCROLLTRIGGER — REFRESH POSISI
// ============================================================

let refreshTimer = null;


function refreshSoon() {

  if (!ScrollTrigger) return;

  clearTimeout(refreshTimer);

  refreshTimer = setTimeout(() => {
    ScrollTrigger.refresh();
  }, 250);
}


// ============================================================
// 6. PAGE TRANSITION — PINDAH HALAMAN
// ============================================================

function setupPageTransitions() {

  if (reduceMotion) return;

  // Menandai bahwa animasi halaman sudah siap.
  root.classList.add('fx-page-ready');

  // Membersihkan status fade-out saat halaman dibuka kembali
  // melalui tombol Back atau Forward browser.
  window.addEventListener('pageshow', () => {
    root.classList.remove('fx-page-leave');
  });

  document.addEventListener('click', (event) => {

    const link = event.target.closest('a[href]');

    if (!link) return;

    // Jangan mengganggu klik yang sudah ditangani script lain.
    if (event.defaultPrevented) return;

    // Hanya klik kiri biasa.
    if (event.button !== 0) return;

    // Jangan mengganggu tab baru, download, dan shortcut browser.
    if (
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      (link.target && link.target !== '_self') ||
      link.hasAttribute('download') ||
      link.hasAttribute('data-no-transition')
    ) {
      return;
    }

    let destination;

    try {
      destination = new URL(link.href, window.location.href);
    } catch {
      return;
    }

    // Hanya untuk perpindahan halaman dalam COLLEST.
    if (destination.origin !== window.location.origin) return;

    if (
      destination.protocol !== 'http:' &&
      destination.protocol !== 'https:'
    ) {
      return;
    }

    // Jangan animasikan perpindahan anchor di halaman yang sama.
    if (
      destination.pathname === window.location.pathname &&
      destination.search === window.location.search
    ) {
      return;
    }

    // Cegah perpindahan instan agar fade-out sempat berjalan.
    event.preventDefault();

    root.classList.add('fx-page-leave');

    // Pindah halaman setelah animasi keluar selesai.
    window.setTimeout(() => {
      window.location.assign(destination.href);
    }, 160);

  });
}


// ============================================================
// 7. MEMULAI SEMUA ANIMASI
// ============================================================

function start() {

  try {
    setupPageTransitions();
  } catch (error) {
    console.warn('COLLEST fx (page transition):', error);
  }

  try {
    setupTitles();
  } catch (error) {
    releaseHold();
    console.warn('COLLEST fx (judul):', error);
  }

  try {
    setupCards();
  } catch (error) {
    console.warn('COLLEST fx (card):', error);
  }

  // Perbarui posisi animasi setelah halaman selesai dimuat.
  window.addEventListener('load', refreshSoon);

  // Perbarui posisi setelah font selesai dimuat.
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(refreshSoon);
  }
}


// Jalankan setelah HTML selesai dibaca browser.
if (document.readyState === 'loading') {

  document.addEventListener('DOMContentLoaded', start, {
    once: true
  });

} else {

  start();

}


// Ekspor Lenis jika diperlukan file JavaScript lain.
export { lenis };