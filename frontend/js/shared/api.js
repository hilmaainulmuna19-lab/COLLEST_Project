/**
 * COLLEST — klien HTTP untuk API backend (Flask).
 * Semua halaman memanggil server lewat file ini. Sesi login memakai cookie (dikirim otomatis).
 *
 *   const events = await api.get('/events', { q: 'musik' });
 *   await api.post('/applications', { role_id: 5, reason: '...' });
 *
 * Bila gagal, dilempar ApiError dengan .status, .message (bahasa Indonesia, siap ditampilkan),
 * dan .fields (pesan per kolom untuk error validasi).
 */
import { API_BASE } from './config.js';

export class ApiError extends Error {
  constructor(status, message, fields = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.fields = fields;
  }
}

function withQuery(path, params) {
  if (!params) return path;
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') qs.set(k, v); });
  const s = qs.toString();
  return s ? `${path}?${s}` : path;
}

async function request(method, path, body) {
  const init = { method, credentials: 'include', headers: {} };
  if (body !== undefined) {
    init.headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(API_BASE + path, init);
  } catch {
    throw new ApiError(0, 'Tidak dapat terhubung ke server COLLEST. Pastikan server (python app.py) dan MySQL (XAMPP) sedang berjalan.');
  }
  let payload = null;
  try { payload = await res.json(); } catch { /* bukan JSON */ }
  if (!res.ok) {
    const err = payload && payload.error;
    throw new ApiError(res.status, (err && err.message) || `Terjadi kesalahan pada server (${res.status}).`, (err && err.fields) || {});
  }
  return payload ? payload.data : null;
}

export const api = {
  get: (path, params) => request('GET', withQuery(path, params)),
  post: (path, body = {}) => request('POST', path, body),
  put: (path, body = {}) => request('PUT', path, body),
  patch: (path, body = {}) => request('PATCH', path, body),
  del: (path) => request('DELETE', path)
};

/** Pesan error yang aman ditampilkan ke pengguna. */
export const errorMessage = (e) => (e instanceof ApiError ? e.message : 'Terjadi kesalahan tak terduga.');
