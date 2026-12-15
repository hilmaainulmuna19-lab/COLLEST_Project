/**
 * ============================================================================
 * COLLEST — Modul Autentikasi Frontend (`frontend/js/shared/auth.js`)
 * ============================================================================
 * Tugas file ini adalah menjadi jembatan antara form di HTML dengan API Backend:
 * - `refreshSession()` : memanggil `GET /api/auth/me` untuk mengecek cookie sesi aktif.
 * - `login(...)`       : mengirim `POST /api/auth/login` berisi { username, password, role, panitia_code }.
 * - `register(...)`    : mengirim `POST /api/auth/register` berisi { full_name, nim, email, username, password, role, panitia_code }.
 * - `logout()`         : mengirim `POST /api/auth/logout` dan membersihkan cache localStorage.
 * ============================================================================
 */
import { api, ApiError } from './api.js';
import { STORAGE_KEYS } from './config.js';


let current = null;

function toSession(u) {
  return u
    ? {
        id: u.id,
        username: u.username,
        name: u.full_name,
        nim: u.nim,
        email: u.email,
        role: u.role
      }
    : null;
}

export async function refreshSession() {
  try {
    current = toSession(await api.get('/auth/me'));
  } catch {
    current = null;
  }

  return current;
}

// Pengecekan sesi berjalan tanpa memblokir pemuatan modul.
export const sessionReady = refreshSession();

export const getSession = () => current;


/** role: "user" (Mahasiswa) atau "organizer" (Panitia). Jika organizer, wajib sertakan panitiaCode (2FA). */
export async function login(username, password, role, panitiaCode = '') {
  try {
    current = toSession(await api.post('/auth/login', {
      username: String(username || '').trim(),
      password: String(password || ''),
      role: String(role || ''),
      panitia_code: String(panitiaCode || '').trim()
    }));
    return { ok: true, user: current };
  } catch (e) {
    return { ok: false, error: e.message };
  }
}

/** Registrasi akun baru ("user" atau "organizer" dengan panitia_code 2FA). */
export async function register(data) {
  try {
    current = toSession(await api.post('/auth/register', data));
    return { ok: true, user: current };
  } catch (e) {
    return { ok: false, error: e.message, fields: e instanceof ApiError ? e.fields : {} };
  }
}

export async function logout() {
  try { await api.post('/auth/logout'); } catch { /* sesi tetap dianggap berakhir di sisi klien */ }
  current = null;
  try { Object.values(STORAGE_KEYS).forEach((k) => localStorage.removeItem(k)); } catch { /* abaikan */ }
}

/** Hanya akun panitia (role organizer) yang boleh membuka Area Organizer. Server tetap memeriksa ulang di setiap API. */
export const isOrganizer = (s = current) => !!s && s.role === 'organizer';

export const initials = (name) =>
  String(name || '?').trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase();
