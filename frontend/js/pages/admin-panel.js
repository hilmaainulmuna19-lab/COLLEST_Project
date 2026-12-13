/**
 * COLLEST — Area Organizer (data dari database lewat API).
 * Semua perubahan dikirim ke server; server memeriksa ulang bahwa akun adalah organizer.
 */
import { api, ApiError, errorMessage } from '../shared/api.js';
import {
  eventStore, parseDivisions, divisionsToText, mergeDivisions, DEFAULT_DIVISIONS_TEXT,
  isEventOpen, formatDate, escapeHtml
} from '../features/events-store.js';

const $ = (id) => document.getElementById(id);
const esc = escapeHtml;
const rupiah = (n) => 'Rp' + Number(n).toLocaleString('id-ID');
const when = (s) => (s ? new Date(s).toLocaleString('id-ID', { dateStyle: 'short', timeStyle: 'short' }) : '-');

const state = { events: [], apps: [], vendors: [], orders: [], vcats: [], ecats: [], areas: [] };

/* ---------- pesan kecil (toast) & penanganan error ---------- */
let toastTimer;
function toast(msg, isError = false) {
  const t = $('adminToast');
  t.textContent = msg;
  t.classList.toggle('is-error', isError);
  t.classList.add('is-show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('is-show'), 3200);
}
function fail(e) {
  if (e instanceof ApiError && (e.status === 401 || e.status === 403)) { location.reload(); return; }
  toast(errorMessage(e), true);
}
async function run(fn) { try { return await fn(); } catch (e) { fail(e); } }

/* ---------- statistik ---------- */
async function loadStats() {
  const s = await api.get('/admin/stats');
  $('statOpenEvents').textContent = s.events.open;
  $('statClosedEvents').textContent = s.events.closed;
  $('statRegistrations').textContent = s.applications.total;
  $('statPending').textContent = s.applications.pending;
  $('statVendors').textContent = s.vendors.active;
  $('statOrders').textContent = s.vendor_orders.total;
  $('statOrdersSub').textContent = `Belum diproses: ${s.vendor_orders.sent}`;
}

/* ---------- 1. pendaftaran ---------- */
const APP_STATUS = { pending: 'Menunggu', accepted: 'Diterima', rejected: 'Ditolak' };
function statusSelect(map, current, cls) {
  return `<select class="status-select ${cls}" data-current="${current}">` +
    Object.entries(map).map(([v, l]) => `<option value="${v}"${v === current ? ' selected' : ''}>${l}</option>`).join('') + '</select>';
}
async function loadApps() {
  const params = {};
  if ($('regFilterEvent').value) params.event_id = $('regFilterEvent').value;
  if ($('regFilterStatus').value) params.status = $('regFilterStatus').value;
  if ($('regSearch').value.trim()) params.q = $('regSearch').value.trim();
  state.apps = await api.get('/admin/applications', params);
  $('adminRegistrationsBody').innerHTML = state.apps.length ? state.apps.map((r) => `
    <tr data-id="${r.id}">
      <td><code>${esc(r.code)}</code></td>
      <td>${esc(r.full_name)}<br><small>@${esc(r.username)}</small></td>
      <td>${esc(r.nim)}</td>
      <td>${esc(r.event_title)}</td>
      <td>${esc(r.division_name)}<br><small>${esc(r.role_name)}</small></td>
      <td class="reason-cell">${esc(r.reason)}</td>
      <td><small>${when(r.created_at)}</small></td>
      <td>${statusSelect(APP_STATUS, r.status, 'js-app-status')}</td>
      <td><button class="btn btn--danger btn--sm js-app-del" type="button">Hapus</button></td>
    </tr>`).join('')
    : '<tr><td colspan="9" style="text-align:center; padding:1.5rem; color:var(--color-text-muted);">Belum ada pendaftaran yang cocok.</td></tr>';
}

/* ---------- 2. event ---------- */
async function loadEvents() {
  state.events = await eventStore.list();
  $('adminEventsBody').innerHTML = state.events.length ? state.events.map((e) => {
    const open = isEventOpen(e);
    return `
    <tr data-id="${e.id}">
      <td><strong>${esc(e.title)}</strong><br><small>${e.totalApplications ?? 0} pendaftar</small></td>
      <td>${esc(e.categoryDisplay || e.category)}</td>
      <td>${esc(e.organizer)}<br><small>${esc(e.location)}</small></td>
      <td>${formatDate(e.startsAt)}<br><small>Deadline ${formatDate(e.deadline)}</small></td>
      <td><span class="badge ${open ? 'badge--success' : 'badge--neutral'}">${open ? 'Terbuka' : 'Ditutup'}</span></td>
      <td><div class="cell-actions">
        <button class="btn btn--secondary btn--sm js-ev-edit" type="button">Edit</button>
        <button class="btn btn--secondary btn--sm js-ev-toggle" type="button">${e.status === 'published' ? 'Tutup' : 'Buka'}</button>
        <button class="btn btn--danger btn--sm js-ev-del" type="button">Hapus</button>
      </div></td>
    </tr>`;
  }).join('') : '<tr><td colspan="6" style="text-align:center; padding:1.5rem;">Belum ada event.</td></tr>';
  const sel = $('regFilterEvent'), keep = sel.value;
  sel.innerHTML = '<option value="">Semua event</option>' + state.events.map((e) => `<option value="${e.id}">${esc(e.title)}</option>`).join('');
  sel.value = keep;
}

let editingEventId = null;
function openEventModal(ev) {
  editingEventId = ev ? ev.id : null;
  $('eventModalTitle').textContent = ev ? 'Edit Event' : 'Tambah Event Baru';
  $('addEventForm').reset();
  $('addEventError').style.display = 'none';
  $('newEventCategory').innerHTML = state.ecats.map((c) => `<option value="${esc(c.name)}">${esc(c.display_name)}</option>`).join('');
  if (ev) {
    $('newEventTitle').value = ev.title;
    $('newEventCategory').value = ev.category;
    $('newEventStatus').value = ev.status === 'closed' ? 'closed' : 'published';
    $('newEventOrganizer').value = ev.organizer;
    $('newEventLocation').value = ev.location;
    $('newEventStartsAt').value = ev.startsAt;
    $('newEventDeadline').value = ev.deadline;
    $('newEventStartTime').value = (ev.startTime || '').slice(0, 5);
    $('newEventEndTime').value = (ev.endTime || '').slice(0, 5);
    $('newEventDivisions').value = divisionsToText(ev.divisions);
    $('newEventDesc').value = ev.description;
  } else {
    $('newEventDivisions').value = DEFAULT_DIVISIONS_TEXT;
  }
  $('addEventModal').showModal();
}

async function submitEvent(e) {
  e.preventDefault();
  const err = $('addEventError');
  err.style.display = 'none';
  const parsed = parseDivisions($('newEventDivisions').value);
  if (!parsed.length) { err.textContent = 'Isi minimal satu divisi dengan satu bagian.'; err.style.display = 'block'; return; }
  const existing = editingEventId ? (state.events.find((x) => x.id === editingEventId) || {}).divisions : [];
  const data = {
    title: $('newEventTitle').value.trim(), category: $('newEventCategory').value,
    organizer: $('newEventOrganizer').value.trim(), location: $('newEventLocation').value.trim(),
    startsAt: $('newEventStartsAt').value, deadline: $('newEventDeadline').value,
    startTime: $('newEventStartTime').value, endTime: $('newEventEndTime').value,
    status: $('newEventStatus').value, description: $('newEventDesc').value.trim(),
    divisions: mergeDivisions(parsed, existing || [])
  };
  const btn = $('eventSubmitBtn'); btn.disabled = true;
  try {
    if (editingEventId) await eventStore.update(editingEventId, data); else await eventStore.add(data);
    $('addEventModal').close();
    toast(editingEventId ? 'Event diperbarui.' : 'Event ditambahkan.');
    await Promise.all([loadEvents(), loadStats(), loadApps(), loadLogs()]);
  } catch (ex) {
    if (ex instanceof ApiError && (ex.status === 401 || ex.status === 403)) return location.reload();
    const fields = ex.fields ? Object.values(ex.fields).join(' ') : '';
    err.textContent = errorMessage(ex) + (fields ? ' ' + fields : '');
    err.style.display = 'block';
  } finally { btn.disabled = false; }
}

/* ---------- 3. vendor ---------- */
async function loadVendors() {
  state.vendors = await api.get('/vendors', { include_inactive: 1 });
  $('adminVendorsBody').innerHTML = state.vendors.length ? state.vendors.map((v) => `
    <tr data-id="${v.id}">
      <td><strong>${esc(v.name)}</strong><br><small>${esc(v.owner_name)}</small></td>
      <td>${esc(v.category)}</td>
      <td><small>${v.areas.map((a) => esc(a.name)).join(', ')}</small></td>
      <td><small>${v.packages.length} paket<br>mulai ${rupiah(Math.min(...v.packages.filter((p) => !p.is_overtime).map((p) => p.price), Infinity) === Infinity ? 0 : Math.min(...v.packages.filter((p) => !p.is_overtime).map((p) => p.price)))}</small></td>
      <td><span class="badge ${v.is_active ? 'badge--success' : 'badge--neutral'}">${v.is_active ? 'Aktif' : 'Nonaktif'}</span></td>
      <td><div class="cell-actions">
        <button class="btn btn--secondary btn--sm js-v-edit" type="button">Edit</button>
        <button class="btn btn--secondary btn--sm js-v-toggle" type="button">${v.is_active ? 'Nonaktifkan' : 'Aktifkan'}</button>
        <button class="btn btn--danger btn--sm js-v-del" type="button">Hapus</button>
      </div></td>
    </tr>`).join('') : '<tr><td colspan="6" style="text-align:center; padding:1.5rem;">Belum ada vendor.</td></tr>';
}

const packagesToText = (pk) => pk.map((p) =>
  [p.label, p.price, p.unit, p.note || '', p.is_overtime ? 'overtime' : (p.is_available ? '' : 'nonaktif')]
    .join(' | ').replace(/( \| )+$/, '')).join('\n');

function textToPackages(text, existing) {
  const byLabel = new Map((existing || []).map((p) => [p.label.toLowerCase(), p.id]));
  return text.split('\n').map((l) => l.trim()).filter(Boolean).map((line) => {
    const [label = '', price = '', unit = '', note = '', flag = ''] = line.split('|').map((x) => x.trim());
    const f = flag.toLowerCase();
    return {
      id: byLabel.get(label.toLowerCase()), label, price: price.replace(/[^\d]/g, ''), unit, note: note || null,
      is_overtime: f === 'overtime', is_available: f !== 'nonaktif'
    };
  });
}

let editingVendorId = null;
function openVendorModal(v) {
  editingVendorId = v ? v.id : null;
  $('vendorModalTitle').textContent = v ? 'Edit Vendor' : 'Tambah Vendor';
  $('vendorForm').reset();
  $('vendorError').style.display = 'none';
  $('vCategory').innerHTML = state.vcats.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join('');
  const chosen = new Set(v ? v.areas.map((a) => a.id) : []);
  $('vAreas').innerHTML = state.areas.map((a) =>
    `<label><input type="checkbox" value="${a.id}"${chosen.has(a.id) ? ' checked' : ''}> ${esc(a.name)}</label>`).join('');
  if (v) {
    $('vName').value = v.name; $('vCategory').value = v.category_id; $('vOwner').value = v.owner_name;
    $('vPricing').value = v.pricing_model; $('vAddress').value = v.address; $('vReady').value = v.ready_hours;
    $('vPackages').value = packagesToText(v.packages); $('vSpecs').value = (v.specs || []).join('\n');
    $('vTerms').value = v.terms; $('vDefaultSpecs').value = v.default_specs || ''; $('vActive').checked = !!v.is_active;
  }
  $('vendorModal').showModal();
}

async function submitVendor(e) {
  e.preventDefault();
  const err = $('vendorError'); err.style.display = 'none';
  const existing = editingVendorId ? (state.vendors.find((x) => x.id === editingVendorId) || {}).packages : [];
  const body = {
    name: $('vName').value.trim(), category_id: $('vCategory').value, owner_name: $('vOwner').value.trim(),
    pricing_model: $('vPricing').value.trim(), address: $('vAddress').value.trim(), ready_hours: $('vReady').value.trim(),
    area_ids: [...$('vAreas').querySelectorAll('input:checked')].map((i) => Number(i.value)),
    packages: textToPackages($('vPackages').value, existing),
    specs: $('vSpecs').value.split('\n').map((s) => s.trim()).filter(Boolean),
    terms: $('vTerms').value.trim(), default_specs: $('vDefaultSpecs').value.trim() || null,
    is_active: $('vActive').checked
  };
  const btn = $('vendorSubmitBtn'); btn.disabled = true;
  try {
    if (editingVendorId) await api.put(`/vendors/${editingVendorId}`, body); else await api.post('/vendors', body);
    $('vendorModal').close();
    toast(editingVendorId ? 'Vendor diperbarui.' : 'Vendor ditambahkan.');
    await Promise.all([loadVendors(), loadStats(), loadVcats(), loadLogs()]);
  } catch (ex) {
    if (ex instanceof ApiError && (ex.status === 401 || ex.status === 403)) return location.reload();
    const fields = ex.fields ? Object.values(ex.fields).join(' ') : '';
    err.textContent = errorMessage(ex) + (fields ? ' ' + fields : '');
    err.style.display = 'block';
  } finally { btn.disabled = false; }
}

/* ---------- 4. pesanan vendor ---------- */
const ORDER_STATUS = { sent: 'Terkirim', contacted: 'Dihubungi', confirmed: 'Dikonfirmasi', cancelled: 'Dibatalkan' };
async function loadOrders() {
  const st = $('orderFilterStatus').value;
  state.orders = await api.get('/admin/vendor-orders', st ? { status: st } : undefined);
  $('adminOrdersBody').innerHTML = state.orders.length ? state.orders.map((o) => `
    <tr data-id="${o.id}">
      <td><code>${esc(o.code)}</code><br><small>${when(o.sent_at)}</small></td>
      <td>${esc(o.user_name)}<br><small>${esc(o.user_nim)}</small></td>
      <td>${esc(o.event_title || o.event_name || '-')}<br><small>${esc(o.event_location || '')} ${o.event_date ? '· ' + formatDate(o.event_date) : ''}</small></td>
      <td><small>${(o.items || []).map((i) => `${esc(i.vendor_name)} — ${esc(i.package_label)}`).join('<br>')}</small></td>
      <td>${statusSelect(ORDER_STATUS, o.status, 'js-order-status')}</td>
      <td><button class="btn btn--secondary btn--sm js-order-note" type="button">Catatan</button>
          <button class="btn btn--danger btn--sm js-order-del" type="button">Hapus</button>
          ${o.admin_notes ? `<br><small class="muted-sm">${esc(o.admin_notes)}</small>` : ''}</td>
    </tr>`).join('')
    : '<tr><td colspan="6" style="text-align:center; padding:1.5rem; color:var(--color-text-muted);">Belum ada pesanan vendor.</td></tr>';
}

/* ---------- 5. kategori vendor ---------- */
async function loadVcats() {
  const [cats, vendors] = await Promise.all([api.get('/vendor-categories'), api.get('/vendors', { include_inactive: 1 })]);
  state.vcats = cats;
  const count = (id) => vendors.filter((v) => v.category_id === id).length;
  $('adminVcatsBody').innerHTML = cats.map((c) => `
    <tr data-id="${c.id}">
      <td><strong>${esc(c.name)}</strong></td><td>${esc(c.hint || '-')}</td><td>${count(c.id)}</td>
      <td><div class="cell-actions">
        <button class="btn btn--secondary btn--sm js-vc-edit" type="button">Ubah</button>
        <button class="btn btn--danger btn--sm js-vc-del" type="button">Hapus</button>
      </div></td>
    </tr>`).join('');
}

/* ---------- 6. log ---------- */
async function loadLogs() {
  const logs = await api.get('/admin/activity-logs', { limit: 15 });
  $('adminLogsBody').innerHTML = logs.length ? logs.map((l) => `
    <tr><td><small>${when(l.created_at)}</small></td><td>${esc(l.username || '-')}</td>
    <td><code>${esc(l.action)}</code></td><td>${esc(l.description || '')}</td></tr>`).join('')
    : '<tr><td colspan="4" style="text-align:center; padding:1.5rem;">Belum ada aktivitas.</td></tr>';
}

/* ---------- aksi klik ---------- */
const rowId = (el) => Number(el.closest('tr').dataset.id);

document.addEventListener('change', (e) => {
  const t = e.target;
  if (t.classList.contains('js-app-status')) {
    t.disabled = true;
    run(async () => {
      await api.patch(`/admin/applications/${rowId(t)}`, { status: t.value });
      toast('Status pendaftaran diperbarui.');
    }).then(() => Promise.all([loadApps(), loadEvents(), loadStats(), loadLogs()]).catch(fail));
  } else if (t.classList.contains('js-order-status')) {
    t.disabled = true;
    run(async () => {
      await api.patch(`/admin/vendor-orders/${rowId(t)}`, { status: t.value });
      toast('Status pesanan diperbarui.');
    }).then(() => Promise.all([loadOrders(), loadStats(), loadLogs()]).catch(fail));
  }
});

document.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  const c = b.classList;
  if (c.contains('js-app-del')) {
    if (!confirm('Hapus pendaftaran ini?')) return;
    run(async () => { await api.del(`/admin/applications/${rowId(b)}`); toast('Pendaftaran dihapus.');
      await Promise.all([loadApps(), loadEvents(), loadStats(), loadLogs()]); });
  } else if (c.contains('js-ev-edit')) {
    openEventModal(state.events.find((x) => x.id === rowId(b)));
  } else if (c.contains('js-ev-toggle')) {
    const ev = state.events.find((x) => x.id === rowId(b));
    run(async () => { await eventStore.setStatus(ev.id, ev.status === 'published' ? 'closed' : 'published');
      toast('Status event diperbarui.'); await Promise.all([loadEvents(), loadStats(), loadLogs()]); });
  } else if (c.contains('js-ev-del')) {
    const ev = state.events.find((x) => x.id === rowId(b));
    if (!confirm(`Hapus event "${ev.title}"? Event yang sudah punya pendaftar tidak bisa dihapus (tutup saja).`)) return;
    run(async () => { await eventStore.remove(ev.id); toast('Event dihapus.');
      await Promise.all([loadEvents(), loadStats(), loadLogs()]); });
  } else if (c.contains('js-v-edit')) {
    openVendorModal(state.vendors.find((x) => x.id === rowId(b)));
  } else if (c.contains('js-v-toggle')) {
    const v = state.vendors.find((x) => x.id === rowId(b));
    run(async () => { await api.patch(`/vendors/${v.id}/active`, { is_active: !v.is_active });
      toast('Status vendor diperbarui.'); await Promise.all([loadVendors(), loadStats(), loadLogs()]); });
  } else if (c.contains('js-v-del')) {
    const v = state.vendors.find((x) => x.id === rowId(b));
    if (!confirm(`Hapus vendor "${v.name}"? Vendor yang pernah dipesan tidak bisa dihapus (nonaktifkan saja).`)) return;
    run(async () => { await api.del(`/vendors/${v.id}`); toast('Vendor dihapus.');
      await Promise.all([loadVendors(), loadStats(), loadVcats(), loadLogs()]); });
  } else if (c.contains('js-order-note')) {
    const o = state.orders.find((x) => x.id === rowId(b));
    const note = prompt('Catatan untuk pesanan ' + o.code, o.admin_notes || '');
    if (note === null) return;
    run(async () => { await api.patch(`/admin/vendor-orders/${o.id}`, { admin_notes: note.trim() || null });
      toast('Catatan disimpan.'); await loadOrders(); });
  } else if (c.contains('js-order-del')) {
    if (!confirm('Hapus pesanan ini?')) return;
    run(async () => { await api.del(`/admin/vendor-orders/${rowId(b)}`); toast('Pesanan dihapus.');
      await Promise.all([loadOrders(), loadStats(), loadLogs()]); });
  } else if (c.contains('js-vc-edit')) {
    const cat = state.vcats.find((x) => x.id === rowId(b));
    const name = prompt('Nama kategori', cat.name);
    if (name === null) return;
    const hint = prompt('Keterangan singkat (boleh kosong)', cat.hint || '');
    if (hint === null) return;
    run(async () => { await api.put(`/vendor-categories/${cat.id}`, { name: name.trim(), hint: hint.trim() || null });
      toast('Kategori diperbarui.'); await Promise.all([loadVcats(), loadVendors(), loadLogs()]); });
  } else if (c.contains('js-vc-del')) {
    const cat = state.vcats.find((x) => x.id === rowId(b));
    if (!confirm(`Hapus kategori "${cat.name}"?`)) return;
    run(async () => { await api.del(`/vendor-categories/${cat.id}`); toast('Kategori dihapus.');
      await Promise.all([loadVcats(), loadLogs()]); });
  }
});

$('openAddEventModalBtn').addEventListener('click', () => openEventModal(null));
$('closeAddEventModalBtn').addEventListener('click', () => $('addEventModal').close());
$('addEventForm').addEventListener('submit', submitEvent);
$('openVendorModalBtn').addEventListener('click', () => openVendorModal(null));
$('closeVendorModalBtn').addEventListener('click', () => $('vendorModal').close());
$('vendorForm').addEventListener('submit', submitVendor);
$('refreshLogsBtn').addEventListener('click', () => run(loadLogs));
$('regFilterEvent').addEventListener('change', () => run(loadApps));
$('regFilterStatus').addEventListener('change', () => run(loadApps));
$('orderFilterStatus').addEventListener('change', () => run(loadOrders));
let searchTimer;
$('regSearch').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(() => run(loadApps), 300); });

$('vcatForm').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = $('vcatName').value.trim();
  if (!name) return toast('Nama kategori wajib diisi.', true);
  run(async () => {
    await api.post('/vendor-categories', { name, hint: $('vcatHint').value.trim() || null });
    $('vcatForm').reset(); toast('Kategori ditambahkan.');
    await Promise.all([loadVcats(), loadLogs()]);
  });
});

/* ---------- mulai ---------- */
await run(async () => {
  [state.ecats, state.areas] = await Promise.all([eventStore.categories(), api.get('/service-areas')]);
  await Promise.all([loadStats(), loadEvents(), loadVendors(), loadVcats(), loadOrders(), loadLogs()]);
  await loadApps();
});
