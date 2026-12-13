/**
 * COLLEST — lapisan animasi (dimuat lewat js/shared/ui.js di setiap halaman publik).
 *
 *   GSAP + ScrollTrigger : judul muncul kata demi kata saat di-scroll
 *   Motion               : card masuk bertahap + hover (translateY & scale)
 *   Lenis                : smooth scroll, disinkronkan dengan ScrollTrigger
 *
 * Library dimuat sebagai script biasa dari /vendor (lihat tag <script> di tiap HTML) dan dibaca
 * dari objek global window. Bila ada yang gagal dimuat atau pengguna memilih "kurangi gerakan"
 * (prefers-reduced-motion), bagian terkait dilewati dan halaman tetap berfungsi normal.
 */
const root = document.documentElement;
const { gsap, ScrollTrigger, Lenis, Motion } = window;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Selektor elemen. Judul diberi animasi per kata; "ENTER" masuk bertahap; "HOVER" terangkat saat disorot. */
const TITLE_SEL = '.hero__title, .page-title, .about__title, .finder__title, [data-split]';
const ENTER_SEL = '.card, .ev-card, .fr-card, .about__list li, .about__body > p, .filter-box, .table-responsive, .finder__panel, .order__panel';
const HOVER_SEL = '.card, .ev-card, .fr-card';

const releaseHold = () => root.classList.remove('fx-hold');

/* ---------------------------------------------------------------------------
   1) Lenis + sinkronisasi dengan GSAP ScrollTrigger
   Satu-satunya requestAnimationFrame untuk scroll adalah ticker GSAP; Lenis tidak punya loop sendiri.
   --------------------------------------------------------------------------- */
let lenis = null;
if (!reduceMotion && Lenis && gsap && ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
  lenis = new Lenis({
    duration: 1.05,                                              // cukup halus, tidak terasa lambat
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),    // easeOutExpo
    smoothWheel: true,
    wheelMultiplier: 1,
    anchors: true,                                               // tautan #anchor ikut mulus
    allowNestedScroll: true                                      // area yang bisa di-scroll sendiri (tabel, dialog) tetap normal
    // syncTouch dibiarkan false: di layar sentuh memakai scroll native supaya terasa responsif
  });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));            // GSAP detik -> Lenis milidetik
  gsap.ticker.lagSmoothing(0);                                   // cegah lompatan setelah tab tidak aktif

  // Saat dialog (login, pendaftaran, dsb.) terbuka, halaman di belakangnya tidak ikut ter-scroll
  const syncDialogs = () => {
    if (document.querySelector('dialog[open]')) lenis.stop(); else lenis.start();
  };
  new MutationObserver(syncDialogs).observe(document.body, { attributes: true, subtree: true, attributeFilter: ['open'] });
} else if (gsap && ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
}

/* ---------------------------------------------------------------------------
   2) Judul: muncul kata demi kata (opacity + y), dipicu ScrollTrigger
   --------------------------------------------------------------------------- */
/** Pecah teks heading menjadi <span class="fx-word"> per kata; elemen anak seperti <em> tetap utuh. */
function splitWords(el) {
  const words = [];
  const walk = (node) => {
    [...node.childNodes].forEach((ch) => {
      if (ch.nodeType === 1) { if (!ch.matches('br')) walk(ch); return; }
      if (ch.nodeType !== 3) return;
      const frag = document.createDocumentFragment();
      ch.nodeValue.split(/(\s+)/).forEach((part, i) => {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.append(' '); return; }
        // Tanda baca yang menempel pada kata di elemen sebelumnya (mis. "<em>Collest</em>?") digabung, agar tidak terpisah baris
        const prev = ch.previousSibling;
        if (i === 0 && prev && prev.nodeType === 1) {
          const last = [...prev.querySelectorAll('.fx-word')].pop();
          if (last) { last.append(part); return; }
        }
        const span = document.createElement('span');
        span.className = 'fx-word';
        span.setAttribute('aria-hidden', 'true');   // pembaca layar memakai aria-label di heading
        span.textContent = part;
        frag.append(span);
        words.push(span);
      });
      ch.replaceWith(frag);
    });
  };
  const label = el.textContent.replace(/\s+/g, ' ').trim();
  walk(el);
  el.setAttribute('aria-label', label);
  return words;
}

function setupTitles() {
  if (reduceMotion || !gsap || !ScrollTrigger) { releaseHold(); return; }
  document.querySelectorAll(TITLE_SEL).forEach((el) => {
    if (el.dataset.fxSplit) return;
    el.dataset.fxSplit = '1';
    const words = splitWords(el);
    if (!words.length) return;
    gsap.set(words, { opacity: 0, y: '0.55em' });          // satuan em: ikut ukuran huruf di semua layar
    ScrollTrigger.create({
      trigger: el,
      start: 'top 88%',                                     // mulai ketika judul masuk 12% dari bawah layar
      once: true,
      onEnter: () => gsap.to(words, {
        opacity: 1, y: 0, duration: 0.75, ease: 'power3.out', stagger: 0.075,
        onComplete: () => gsap.set(words, { clearProps: 'opacity,transform,will-change' })
      })
    });
  });
  releaseHold();
}

/* ---------------------------------------------------------------------------
   3) Card: masuk bertahap + hover (Motion)
   --------------------------------------------------------------------------- */
const EASE_OUT = [0.22, 1, 0.36, 1];
const prepared = new WeakSet();
const hovered = new WeakSet();
let queue = [];
let flushScheduled = false;

function flushQueue() {
  flushScheduled = false;
  const batch = queue.filter((el) => el.isConnected);
  queue = [];
  batch.forEach((el, i) => {
    // Stagger hanya untuk 8 card pertama dalam satu gelombang, sisanya menyusul tanpa jeda tambahan
    const anim = Motion.animate(el, { opacity: [0, 1], y: [26, 0] }, { duration: 0.55, delay: Math.min(i, 8) * 0.07, ease: EASE_OUT });
    const done = () => { el.classList.remove('fx-pre'); el.style.opacity = ''; el.style.transform = ''; };
    Promise.resolve(anim.finished || anim).then(done, done);
  });
}

function enqueue(el) {
  queue.push(el);
  if (!flushScheduled) { flushScheduled = true; requestAnimationFrame(flushQueue); }
}

function prepEnter(el) {
  if (prepared.has(el)) return;
  prepared.add(el);
  el.classList.add('fx-pre');
  const stop = Motion.inView(el, () => { stop(); enqueue(el); }, { amount: 0.1, margin: '0px 0px -6% 0px' });
}

function prepHover(el) {
  if (hovered.has(el)) return;
  hovered.add(el);
  // Motion.hover hanya aktif untuk perangkat dengan pointer hover (mouse/trackpad); layar sentuh tidak terpengaruh
  Motion.hover(el, () => {
    Motion.animate(el, { y: -6, scale: 1.012 }, { duration: 0.25, ease: EASE_OUT });
    return () => { Motion.animate(el, { y: 0, scale: 1 }, { duration: 0.3, ease: EASE_OUT }); };
  });
}

function scan(node) {
  if (!node || node.nodeType !== 1) return;
  const each = (sel, fn) => {
    if (node.matches(sel)) fn(node);
    node.querySelectorAll(sel).forEach(fn);
  };
  each(ENTER_SEL, prepEnter);
  each(HOVER_SEL, prepHover);
}

/* ScrollTrigger menghitung posisi dari tata letak; hitung ulang (ditunda) setelah isi halaman berubah */
let refreshTimer;
const refreshSoon = () => {
  if (!ScrollTrigger) return;
  clearTimeout(refreshTimer);
  refreshTimer = setTimeout(() => ScrollTrigger.refresh(), 250);
};

function setupCards() {
  if (reduceMotion || !Motion || !Motion.animate || !Motion.inView || !Motion.hover) return;
  root.classList.add('fx-motion');
  scan(document.body);
  // Card yang dibuat JavaScript (hasil pencarian, vendor, event) otomatis ikut dianimasikan
  new MutationObserver((muts) => {
    muts.forEach((m) => m.addedNodes.forEach(scan));
    refreshSoon();
  }).observe(document.body, { childList: true, subtree: true });
}

/* ---------------------------------------------------------------------------
   Mulai
   --------------------------------------------------------------------------- */
function start() {
  try { setupTitles(); } catch (e) { releaseHold(); console.warn('COLLEST fx (judul):', e); }
  try { setupCards(); } catch (e) { console.warn('COLLEST fx (card):', e); }
  window.addEventListener('load', refreshSoon);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refreshSoon);
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
else start();

export { lenis };
