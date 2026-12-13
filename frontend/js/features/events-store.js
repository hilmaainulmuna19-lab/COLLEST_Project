/**
 * COLLEST — data event & kepanitiaan dari database (lewat API Flask).
 *
 * File ini adalah "penerjemah": API memakai nama kolom database (snake_case, mis. starts_on),
 * sedangkan halaman memakai bentuk lama (startsAt, organizer, deadline, divisions[].roles[]).
 * Dengan begini kode halaman hampir tidak berubah.
 */
import { api } from '../shared/api.js';

export const DEFAULT_DIVISIONS_TEXT = 'Acara: MC, Pengatur Rundown';

export function normalizeRole(r) {
  return typeof r === 'string' ? { name: r, benefits: [] } : { id: r.id, name: r.name, benefits: r.benefits || [] };
}

const dot = (t) => (t ? t.replace(':', '.') : '');
const timeLabel = (s, e) => (s ? (e ? `${dot(s)} - ${dot(e)} WIB` : `${dot(s)} WIB`) : '');

/** Bentuk API -> bentuk yang dipakai halaman. */
export function fromApiEvent(e) {
  return {
    id: e.id,
    title: e.title,
    category: e.category,
    categoryDisplay: e.category_display,
    organizer: e.organizer_name,
    location: e.location,
    startsAt: e.starts_on,
    startTime: e.start_time,
    endTime: e.end_time,
    time: timeLabel(e.start_time, e.end_time),
    deadline: e.registration_deadline,
    status: e.status,
    isOpen: e.is_open,
    description: e.description || '',
    totalApplications: e.total_applications,
    divisions: (e.divisions || []).map((d) => ({
      id: d.id, name: d.name, slots: d.slots, description: d.description || '', acceptedCount: d.accepted_count,
      roles: d.roles.map((r) => ({ id: r.id, name: r.name, benefits: r.benefits }))
    }))
  };
}

/** Bentuk halaman -> bentuk yang diterima API. */
function toApiEvent(ev) {
  return {
    title: ev.title, category: ev.category, organizer_name: ev.organizer, location: ev.location,
    starts_on: ev.startsAt, registration_deadline: ev.deadline,
    start_time: ev.startTime || null, end_time: ev.endTime || null,
    status: ev.status, description: ev.description || null,
    divisions: ev.divisions.map((d) => ({
      id: d.id, name: d.name, description: d.description || null, slots: d.slots || null,
      roles: d.roles.map((r) => { const n = normalizeRole(r); return { id: n.id, name: n.name, benefits: n.benefits }; })
    }))
  };
}

/**
 * Satu divisi per baris. Format:
 *   Divisi [kuota]: Bagian1 | Benefit1; Benefit2, Bagian2 | Benefit
 * [kuota] boleh dihilangkan. Contoh: "Panggung [4]: MC | Fee Rp150.000, Pengatur Rundown"
 */
export function parseDivisions(text) {
  return String(text || '').split('\n').map((l) => l.trim()).filter(Boolean).map((line) => {
    const idx = line.indexOf(':');
    let name = (idx === -1 ? line : line.slice(0, idx)).trim();
    const rolesPart = idx === -1 ? '' : line.slice(idx + 1);
    let slots = null;
    const m = /^(.*?)\s*\[\s*(\d+)\s*\]$/.exec(name);
    if (m) { name = m[1].trim(); slots = Number(m[2]) || null; }
    let roles = rolesPart.split(',').map((p) => p.trim()).filter(Boolean).map((p) => {
      const [roleName, benefitPart = ''] = p.split('|');
      return { name: roleName.trim(), benefits: benefitPart.split(';').map((x) => x.trim()).filter(Boolean) };
    }).filter((r) => r.name);
    if (!roles.length) roles = [{ name: 'MC', benefits: [] }, { name: 'Pengatur Rundown', benefits: [] }];
    return { name, description: '', slots, roles };
  }).filter((d) => d.name);
}

/** Kebalikan parseDivisions: dipakai untuk mengisi kotak teks saat mengedit event. */
export function divisionsToText(divisions) {
  return divisions.map((d) => {
    const roles = d.roles.map(normalizeRole).map((r) => (r.benefits.length ? `${r.name} | ${r.benefits.join('; ')}` : r.name)).join(', ');
    return `${d.name}${d.slots ? ` [${d.slots}]` : ''}: ${roles}`;
  }).join('\n');
}

/**
 * Saat mengedit: pertahankan id, deskripsi, dan kuota divisi/peran lama yang namanya sama,
 * supaya pendaftar yang sudah ada tidak terputus dan teks deskripsi tidak hilang.
 */
export function mergeDivisions(parsed, existing) {
  const byName = new Map(existing.map((d) => [d.name.toLowerCase(), d]));
  return parsed.map((d) => {
    const old = byName.get(d.name.toLowerCase());
    if (!old) return d;
    const oldRoles = new Map(old.roles.map((r) => [r.name.toLowerCase(), r]));
    return {
      ...d, id: old.id, description: old.description || '', slots: d.slots ?? old.slots ?? null,
      roles: d.roles.map((r) => ({ ...r, id: (oldRoles.get(r.name.toLowerCase()) || {}).id }))
    };
  });
}

/** Event terbuka = status published DAN deadline belum lewat (dihitung server pada is_open). */
export function isEventOpen(ev, today = new Date()) {
  if (typeof ev.isOpen === 'boolean') return ev.isOpen;
  if (ev.status !== 'published') return false;
  const end = new Date(ev.deadline + 'T23:59:59');
  return !Number.isNaN(end.getTime()) && end >= today;
}

export const eventStore = {
  async list(params) { return (await api.get('/events', params)).map(fromApiEvent); },
  async get(id) { return fromApiEvent(await api.get(`/events/${id}`)); },
  async add(ev) { return fromApiEvent(await api.post('/events', toApiEvent(ev))); },
  async update(id, ev) { return fromApiEvent(await api.put(`/events/${id}`, toApiEvent(ev))); },
  async setStatus(id, status) { return fromApiEvent(await api.patch(`/events/${id}/status`, { status })); },
  async remove(id) { await api.del(`/events/${id}`); },
  categories() { return api.get('/event-categories'); }
};

const MONTHS_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
const MONTHS_LONG = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
const DAYS = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];

function parseIso(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || '');
  return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
}
export function formatDate(iso) {
  const d = parseIso(iso);
  return d ? `${d.getDate()} ${MONTHS_SHORT[d.getMonth()]} ${d.getFullYear()}` : (iso || '-');
}
export function formatDateLong(iso) {
  const d = parseIso(iso);
  return d ? `${DAYS[d.getDay()]}, ${d.getDate()} ${MONTHS_LONG[d.getMonth()]} ${d.getFullYear()}` : (iso || '-');
}
export function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
