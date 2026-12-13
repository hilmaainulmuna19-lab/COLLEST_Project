/**
 * COLLEST — katalog vendor dari database (lewat API Flask).
 *
 * VENDORS dimuat SEKALI saat file ini diimpor (top-level await) dan bentuknya sama dengan data dummy lama,
 * sehingga vendors.js bekerja seperti sebelumnya. Perbedaan penting:
 *   - id        = slug vendor (mis. "v-catering-01"), tetap sama seperti dulu agar keranjang lama tidak rusak
 *   - dbId      = id angka di database (dipakai saat mencatat pesanan)
 *   - prices[i] = paket; punya id (id paket di database) dan isOvertime
 */
import { api } from '../shared/api.js';

export let VENDOR_LOAD_ERROR = '';

function fromApi(v) {
  return {
    id: v.slug,
    dbId: v.id,
    name: v.name,
    category: v.category,
    owner: v.owner_name,
    address: v.address,
    area: v.areas.map((a) => a.name).join(', '),
    readyHours: v.ready_hours,
    pricingModel: v.pricing_model,
    prices: v.packages.map((p) => ({
      id: p.id, label: p.label, price: p.price, unit: p.unit, note: p.note || '', isOvertime: p.is_overtime
    })),
    specs: v.specs,
    terms: v.terms,
    defaultSpecs: v.default_specs || ''
  };
}

export async function fetchVendors() {
  return (await api.get('/vendors')).map(fromApi);
}

export const VENDORS = await fetchVendors().catch((e) => { VENDOR_LOAD_ERROR = e.message; return []; });
