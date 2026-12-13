/**
 * Konfigurasi COLLEST.
 * API_BASE: alamat API backend Flask. Dibiarkan "/api" karena Flask juga menyajikan halaman ini (satu alamat).
 *   Jika halaman dibuka dari server lain (mis. Live Server di port 5500), isi alamat penuh,
 *   mis. window.COLLEST_API_BASE = "http://localhost:5000/api" sebelum script halaman dimuat.
 * ADMIN_WA: nomor WhatsApp admin terpusat untuk pemesanan vendor.
 * STORAGE_KEYS: cache lokal di browser (hanya cadangan/draf; data utama ada di database).
 */
export const API_BASE = (typeof window !== 'undefined' && window.COLLEST_API_BASE) || '/api';
export const ADMIN_WA = '081234567890';

export const STORAGE_KEYS = {
  rundown: 'collest:v1:rundown',       // cache rundown (tamu: satu-satunya penyimpanan; user login: salinan dari server)
  rundownId: 'collest:v1:rundownId',   // id rundown di server
  rundownDirty: 'collest:v1:rundownDirty', // 1 = ada perubahan lokal yang belum terkirim ke server
  cart: 'collest:v1:vendorCart'        // draf keranjang vendor (belum dikirim)
};
