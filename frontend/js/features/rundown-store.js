/**
 * COLLEST — penyimpanan rundown bersama (halaman Buat Rundown menulis, halaman Vendor membaca).
 *
 * Cara kerja penyimpanan:
 *   - Tamu (belum login)  : hanya di browser (localStorage), seperti sebelumnya.
 *   - Akun yang login     : localStorage dipakai sebagai salinan kerja yang cepat, dan setiap perubahan
 *                           otomatis dikirim ke database lewat API (tabel rundowns + rundown_sessions).
 *                           Saat halaman dibuka, rundown terbaru milik akun diambil dari server.
 *
 * Aturan jadwal (tidak berubah):
 * - Setiap sesi punya jam mulai sendiri (startTime "HH:mm"). Urutan rundown = urutan jam mulai.
 * - Saat jam sesi diubah / sesi ditambah / sesi dihapus, sesi SETELAHNYA ikut bergeser
 *   agar menyambung tepat di jam selesai sesi sebelumnya.
 * - Jam mulai acara (startTime) dipakai sebagai jam default dan sebagai jam mulai acara di form vendor.
 *   Mengubahnya menggeser semua sesi dengan selisih yang sama.
 *
 * Format: { startTime: "HH:mm", eventId: number|null, sessions: [{ id, title, durationMinutes, pic, startTime }] }
 */
import { api } from '../shared/api.js';
import { getSession } from '../shared/auth.js';
import { STORAGE_KEYS } from '../shared/config.js';

export const RUNDOWN_KEY = STORAGE_KEYS.rundown;
export const DEFAULT_START = '09:00';

export const toMin = (t) => {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(t || ''));
  return m ? Number(m[1]) * 60 + Number(m[2]) : null;
};
export const fromMin = (n) => {
  const x = ((n % 1440) + 1440) % 1440;
  return String(Math.floor(x / 60)).padStart(2, '0') + ':' + String(x % 60).padStart(2, '0');
};

let seq = 0;
export const newId = () => `s${Date.now().toString(36)}${(seq++).toString(36)}`;

const endOf = (s) => toMin(s.startTime) + Number(s.durationMinutes);

/** Merapikan data: memberi id, memastikan jam valid, dan menyambungkan sesi tanpa jam. */
export function normalizeRundown(raw) {
  const startTime = toMin(raw.startTime) !== null ? raw.startTime : DEFAULT_START;
  let cursor = toMin(startTime);
  const sessions = (raw.sessions || []).map((s) => {
    const dur = Math.max(1, Math.round(Number(s.durationMinutes) || 0));
    const own = toMin(s.startTime);
    const base = own !== null ? own : cursor;
    cursor = base + dur;
    return {
      id: s.id || newId(),
      title: String(s.title || ''),
      durationMinutes: dur,
      pic: String(s.pic || ''),
      startTime: fromMin(base)
    };
  });
  return { startTime, eventId: raw.eventId ? Number(raw.eventId) : null, sessions };
}

/** Mengembalikan rundown tersimpan di browser, atau null jika belum pernah disimpan. */
export function loadRundown() {
  try {
    const raw = JSON.parse(localStorage.getItem(RUNDOWN_KEY) || 'null');
    if (raw && typeof raw === 'object' && Array.isArray(raw.sessions)) return normalizeRundown(raw);
  } catch { /* localStorage diblokir atau data rusak */ }
  return null;
}

export function saveRundown(data) {
  try { localStorage.setItem(RUNDOWN_KEY, JSON.stringify(normalizeRundown(data))); } catch { /* abaikan */ }
  queuePush();
}

/** Sambung sesi dari indeks `from` (setiap sesi mulai tepat saat sesi sebelumnya selesai). */
function chainFrom(list, from) {
  for (let k = Math.max(1, from); k < list.length; k++) {
    list[k] = { ...list[k], startTime: fromMin(endOf(list[k - 1])) };
  }
  return list;
}

/** Urutkan menurut jam mulai, lalu geser sesi setelah `id` agar menyambung. */
export function placeSession(sessions, id) {
  const list = [...sessions].sort((a, b) => toMin(a.startTime) - toMin(b.startTime));
  const i = list.findIndex((s) => s.id === id);
  return i < 0 ? list : chainFrom(list, i + 1);
}

/** Hapus sesi; sesi setelahnya naik menyambung ke sesi sebelumnya. */
export function removeSession(sessions, id) {
  const idx = sessions.findIndex((s) => s.id === id);
  if (idx < 0) return sessions;
  const list = sessions.filter((s) => s.id !== id);
  if (idx === 0 && list.length) {
    // Sesi pertama dihapus: sesi berikutnya mengambil jam sesi yang dihapus
    list[0] = { ...list[0], startTime: sessions[0].startTime };
    return chainFrom(list, 1);
  }
  return chainFrom(list, idx);
}

/** Ubah jam mulai acara dan geser semua sesi dengan selisih yang sama. */
export function withEventStart(data, newStart) {
  const delta = toMin(newStart) - toMin(data.startTime);
  if (toMin(newStart) === null || Number.isNaN(delta)) return data;
  return {
    ...data,
    startTime: newStart,
    sessions: data.sessions.map((s) => ({ ...s, startTime: fromMin(toMin(s.startTime) + delta) }))
  };
}

/** Ubah jam mulai acara pada rundown tersimpan (dipakai form vendor). */
export function setEventStart(newStart) {
  const cur = loadRundown() || { startTime: DEFAULT_START, eventId: null, sessions: [] };
  saveRundown(withEventStart(cur, newStart));
}

/* ===================== Sinkronisasi dengan server ===================== */

const ls = {
  get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* abaikan */ } },
  del: (k) => { try { localStorage.removeItem(k); } catch { /* abaikan */ } }
};

export const getRundownId = () => {
  const id = Number(ls.get(STORAGE_KEYS.rundownId));
  return Number.isInteger(id) && id > 0 ? id : null;
};

function emitStatus(state, message = '') {
  window.dispatchEvent(new CustomEvent('collest:rundown-sync', { detail: { state, message } }));
}

function applyRemote(r) {
  const data = normalizeRundown({
    startTime: r.start_time,
    eventId: r.event_id,
    sessions: r.sessions.map((s) => ({
      id: String(s.id), title: s.title, durationMinutes: s.duration_minutes, pic: s.pic || '', startTime: s.start_time
    }))
  });
  ls.set(RUNDOWN_KEY, JSON.stringify(data));
  ls.set(STORAGE_KEYS.rundownId, String(r.id));
  ls.del(STORAGE_KEYS.rundownDirty);
}

function toApiBody(data) {
  return {
    title: 'Rundown Acara',
    start_time: data.startTime,
    event_id: data.eventId || null,
    sessions: data.sessions.map((s) => ({
      title: s.title, start_time: s.startTime, duration_minutes: s.durationMinutes, pic: s.pic || null
    }))
  };
}

async function pushNow(data = loadRundown()) {
  if (!data || !getSession()) return;
  const body = toApiBody(data);
  const id = getRundownId();
  let saved;
  try {
    saved = id ? await api.put(`/rundowns/${id}`, body) : await api.post('/rundowns', body);
  } catch (e) {
    if (id && e.status === 404) {          // rundown di server sudah tidak ada: buat baru
      ls.del(STORAGE_KEYS.rundownId);
      saved = await api.post('/rundowns', body);
    } else { throw e; }
  }
  ls.set(STORAGE_KEYS.rundownId, String(saved.id));
  ls.del(STORAGE_KEYS.rundownDirty);
}

let timer = null;
let chain = Promise.resolve();

/** Kirim ke server sebentar setelah perubahan terakhir (menggabungkan banyak ketikan jadi satu permintaan). */
function queuePush() {
  if (!getSession()) { emitStatus('local'); return; }
  ls.set(STORAGE_KEYS.rundownDirty, '1');
  emitStatus('saving');
  clearTimeout(timer);
  timer = setTimeout(() => {
    chain = chain.then(() => pushNow()).then(
      () => emitStatus('saved'),
      (e) => emitStatus('error', e.message)
    );
  }, 600);
}

/**
 * Dipanggil sekali saat halaman Rundown / Vendor dibuka.
 *  - Ada perubahan lokal yang belum terkirim  -> kirim dulu ke server.
 *  - Server punya rundown                      -> pakai versi server.
 *  - Server belum punya, tapi ada yang lokal   -> unggah (mis. disusun saat belum login).
 */
export async function syncRundownFromServer() {
  if (!getSession()) { emitStatus('local'); return; }
  try {
    const local = loadRundown();
    if (ls.get(STORAGE_KEYS.rundownDirty) === '1' && local) {
      await pushNow(local);
    } else {
      const remote = await api.get('/rundowns/current');
      if (remote) applyRemote(remote);
      else if (local && local.sessions.length) await pushNow(local);
    }
    emitStatus('saved');
  } catch (e) {
    emitStatus('error', e.message);
  }
}
