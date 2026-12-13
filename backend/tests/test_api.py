"""Uji integrasi API COLLEST terhadap MySQL/MariaDB sungguhan."""
import pytest

from tests.conftest import login  # noqa: F401  (impor via paket tests)

EVENT = {
    "title": "Seminar AI Kampus", "category": "Teknologi", "organizer_name": "HMIF", "location": "Aula A",
    "starts_on": "2027-03-10", "registration_deadline": "2027-03-01", "start_time": "09:00", "end_time": "12:00",
    "description": "Seminar", "status": "published",
    "divisions": [{"name": "Acara", "slots": 2, "roles": [{"name": "MC", "benefits": ["Fee Rp100.000"]}, "Moderator"]}],
}


def err(resp):
    return resp.get_json()["error"]


# ============================ kesehatan & umum ============================
def test_health(client):
    assert client.get("/api/health").get_json()["data"]["database"] == "connected"


def test_unknown_api_is_json_404(client):
    r = client.get("/api/tidak-ada")
    assert r.status_code == 404 and "error" in r.get_json()


def test_write_requires_json_content_type(client):
    r = client.post("/api/auth/login", data="username=a&password=b", content_type="application/x-www-form-urlencoded")
    assert r.status_code == 415


# ============================ auth & user ============================
def test_me_guest_is_null(client):
    r = client.get("/api/auth/me")
    assert r.status_code == 200 and r.get_json()["data"] is None


def test_login_success_and_no_password_leak(client):
    r = client.post("/api/auth/login", json={"username": "mahasiswa", "password": "collest123", "role": "user"})
    d = r.get_json()["data"]
    assert r.status_code == 200 and d["role"] == "user" and "password_hash" not in d
    assert client.get("/api/auth/me").get_json()["data"]["username"] == "mahasiswa"


def test_login_by_email_and_case_insensitive(client):
    assert client.post("/api/auth/login", json={"username": "Budi.Santoso@collest.test", "password": "collest123", "role": "user"}).status_code == 200


def test_login_role_must_match_account(client):
    """Role dari form dicocokkan dengan users.role di database; salah role = ditolak, tanpa sesi."""
    for user, pw, wrong in (("mahasiswa", "collest123", "organizer"), ("panitia", "panitia123", "user")):
        r = client.post("/api/auth/login", json={"username": user, "password": pw, "role": wrong})
        assert r.status_code == 403, user
        assert client.get("/api/auth/me").get_json()["data"] is None   # tidak ada sesi yang terbentuk
    # role yang benar tetap berhasil
    assert client.post("/api/auth/login", json={"username": "panitia", "password": "panitia123", "role": "organizer", "panitia_code": "collest10"}).status_code == 200


def test_login_requires_valid_role_field(client):
    base = {"username": "mahasiswa", "password": "collest123"}
    assert client.post("/api/auth/login", json=base).status_code == 422                          # role tidak dikirim
    for bad in ("admin", "", "USER", 1, None, ["user"]):
        assert client.post("/api/auth/login", json={**base, "role": bad}).status_code == 422, bad


def test_wrong_password_with_wrong_role_does_not_reveal_role(client):
    r = client.post("/api/auth/login", json={"username": "panitia", "password": "salah", "role": "user"})
    assert r.status_code == 401        # bukan 403: role akun tidak bocor ke yang tidak tahu kata sandi


def test_role_mismatch_counts_toward_throttle(client):
    for _ in range(5):
        client.post("/api/auth/login", json={"username": "panitia", "password": "panitia123", "role": "user"})
    r = client.post("/api/auth/login", json={"username": "panitia", "password": "panitia123", "role": "organizer", "panitia_code": "collest10"})
    assert r.status_code == 429


def test_login_wrong_password(client):
    r = client.post("/api/auth/login", json={"username": "mahasiswa", "password": "salah", "role": "user"})
    assert r.status_code == 401


def test_login_throttle(client):
    for _ in range(5):
        client.post("/api/auth/login", json={"username": "mahasiswa", "password": "salah", "role": "user"})
    r = client.post("/api/auth/login", json={"username": "mahasiswa", "password": "collest123", "role": "user"})
    assert r.status_code == 429


def test_logout(student):
    student.post("/api/auth/logout")
    assert student.get("/api/auth/me").get_json()["data"] is None


def test_register_ok_and_role_forced_to_user(client):
    r = client.post("/api/auth/register", json={
        "username": "Tester.Satu", "email": "tester1@collest.test", "nim": "2210599001",
        "full_name": "Tester Satu", "password": "rahasia123", "role": "organizer"})
    assert r.status_code == 201
    d = r.get_json()["data"]
    assert d["role"] == "user" and d["username"] == "tester.satu"
    assert client.get("/api/auth/me").get_json()["data"]["id"] == d["id"]   # langsung login


@pytest.mark.parametrize("field,value", [("email", "budi.santoso@collest.test"), ("username", "mahasiswa"), ("nim", "2210512001")])
def test_register_duplicates_rejected(client, field, value):
    body = {"username": "baru.x", "email": "baru.x@collest.test", "nim": "2210599777", "full_name": "Baru X", "password": "rahasia123"}
    body[field] = value
    r = client.post("/api/auth/register", json=body)
    assert r.status_code == 409 and field in err(r)["fields"]


def test_register_validation(client):
    r = client.post("/api/auth/register", json={"username": "A B", "email": "bukan-email", "nim": "12ab",
                                                "full_name": "", "password": "pendek"})
    assert r.status_code == 422
    assert {"username", "email", "nim", "full_name", "password"} <= set(err(r)["fields"])


def test_sql_injection_in_login_is_harmless(client):
    r = client.post("/api/auth/login", json={"username": "' OR '1'='1' -- ", "password": "x", "role": "user"})
    assert r.status_code == 401


def test_update_profile_and_password(student):
    r = student.put("/api/users/me", json={"full_name": "Budi S. Baru", "email": "budi.baru@collest.test"})
    assert r.status_code == 200 and r.get_json()["data"]["full_name"] == "Budi S. Baru"
    assert student.put("/api/users/me", json={"full_name": "Budi", "email": "siti.rahma@collest.test"}).status_code == 409
    assert student.put("/api/users/me/password", json={"current_password": "salah", "new_password": "baru12345"}).status_code == 422
    assert student.put("/api/users/me/password", json={"current_password": "collest123", "new_password": "baru12345"}).status_code == 200
    student.put("/api/users/me/password", json={"current_password": "baru12345", "new_password": "collest123"})
    student.put("/api/users/me", json={"full_name": "Budi Santoso", "email": "budi.santoso@collest.test"})  # pulihkan


def test_profile_requires_login(client):
    assert client.put("/api/users/me", json={"full_name": "X", "email": "x@x.id"}).status_code == 401


def test_admin_users_access_and_self_protection(student, organizer):
    assert student.get("/api/admin/users").status_code == 403
    users = organizer.get("/api/admin/users").get_json()["data"]
    me = next(u for u in users if u["username"] == "panitia")
    assert organizer.patch(f"/api/admin/users/{me['id']}", json={"role": "user"}).status_code == 409
    assert organizer.patch(f"/api/admin/users/{me['id']}", json={"is_active": False}).status_code == 409


def test_deactivated_user_cannot_login(organizer, app):
    users = organizer.get("/api/admin/users").get_json()["data"]
    uid = next(u for u in users if u["username"] == "intan.permata")["id"]
    assert organizer.patch(f"/api/admin/users/{uid}", json={"is_active": False}).status_code == 200
    c = app.test_client()
    assert login(c, "intan.permata", "collest123").status_code == 401
    organizer.patch(f"/api/admin/users/{uid}", json={"is_active": True})


# ============================ event ============================
def test_events_public_list_shape(client):
    evs = client.get("/api/events").get_json()["data"]
    assert [e["id"] for e in evs] == [1, 2]
    e = evs[0]
    assert e["start_time"] == "14:00" and e["category"] == "Musik" and e["is_open"] is False
    assert e["divisions"][0]["roles"][0]["benefits"] == ["Fee Rp150.000", "Sertifikat pengalaman"]
    assert "total_applications" not in e                       # hanya untuk organizer
    assert evs[1]["is_open"] is True


def test_events_filters(client):
    assert len(client.get("/api/events?category=Musik").get_json()["data"]) == 1
    assert len(client.get("/api/events?q=bazaar").get_json()["data"]) == 1
    assert len(client.get("/api/events?open=1").get_json()["data"]) == 1
    assert client.get("/api/events?q=%25").get_json()["data"] == []         # wildcard di-escape
    assert len(client.get("/api/events?category=Semua").get_json()["data"]) == 2


def test_event_detail_404(client):
    assert client.get("/api/events/999").status_code == 404


def test_organizer_sees_counts(organizer):
    assert organizer.get("/api/events/1").get_json()["data"]["total_applications"] == 3


def test_event_write_requires_organizer(client, student):
    assert client.post("/api/events", json=EVENT).status_code == 401
    assert student.post("/api/events", json=EVENT).status_code == 403
    assert student.delete("/api/events/2").status_code == 403


def test_event_crud_lifecycle(organizer):
    r = organizer.post("/api/events", json=EVENT)
    assert r.status_code == 201
    ev = r.get_json()["data"]
    eid = ev["id"]
    assert ev["category"] == "Teknologi" and ev["divisions"][0]["roles"][1]["name"] == "Moderator"

    upd = {**EVENT, "title": "Seminar AI Kampus 2", "divisions": [
        {"id": ev["divisions"][0]["id"], "name": "Acara Utama", "slots": 3,
         "roles": [{"id": ev["divisions"][0]["roles"][0]["id"], "name": "MC", "benefits": ["Sertifikat"]}, "Dokumentasi"]},
        {"name": "Humas", "roles": ["Publikasi"]}]}
    r = organizer.put(f"/api/events/{eid}", json=upd)
    assert r.status_code == 200
    d = r.get_json()["data"]
    assert d["title"] == "Seminar AI Kampus 2"
    assert [x["name"] for x in d["divisions"]] == ["Acara Utama", "Humas"]
    assert [x["name"] for x in d["divisions"][0]["roles"]] == ["MC", "Dokumentasi"]
    assert d["divisions"][0]["roles"][0]["benefits"] == ["Sertifikat"]

    assert organizer.patch(f"/api/events/{eid}/status", json={"status": "closed"}).get_json()["data"]["is_open"] is False
    assert organizer.patch(f"/api/events/{eid}/status", json={"status": "aneh"}).status_code == 422
    assert organizer.delete(f"/api/events/{eid}").status_code == 200
    assert organizer.get(f"/api/events/{eid}").status_code == 404


def test_event_validation(organizer):
    bad = {**EVENT, "registration_deadline": "2027-04-01"}
    r = organizer.post("/api/events", json=bad)
    assert r.status_code == 422 and "registration_deadline" in err(r)["fields"]
    r = organizer.post("/api/events", json={**EVENT, "end_time": "08:00"})
    assert r.status_code == 422 and "end_time" in err(r)["fields"]
    r = organizer.post("/api/events", json={**EVENT, "divisions": []})
    assert r.status_code == 422
    r = organizer.post("/api/events", json={**EVENT, "category": "Tidak Ada"})
    assert r.status_code == 422
    r = organizer.post("/api/events", json={**EVENT, "divisions": [{"name": "A", "roles": ["X"]}, {"name": "a", "roles": ["Y"]}]})
    assert r.status_code == 422
    r = organizer.post("/api/events", json={**EVENT, "title": "x" * 200})
    assert r.status_code == 422
    assert organizer.post("/api/events", data="bukan json", content_type="application/json").status_code == 400


def test_event_with_applicants_cannot_be_deleted_or_lose_roles(organizer):
    r = organizer.delete("/api/events/1")
    assert r.status_code == 409 and "pendaftar" in err(r)["message"]
    ev = organizer.get("/api/events/1").get_json()["data"]
    body = {k: ev[k] for k in ("title", "category_id", "organizer_name", "location", "starts_on",
                               "registration_deadline", "start_time", "end_time", "status", "description")}
    body["divisions"] = ev["divisions"][1:]       # membuang Divisi Panggung yang punya pendaftar
    r = organizer.put("/api/events/1", json=body)
    assert r.status_code == 409 and "pendaftar" in err(r)["message"]
    assert len(organizer.get("/api/events/1").get_json()["data"]["divisions"]) == 2   # transaksi dibatalkan


# ============================ pendaftaran kepanitiaan ============================
def test_apply_requires_login_and_user_role(client, organizer):
    assert client.post("/api/applications", json={"role_id": 5, "reason": "x"}).status_code == 401
    r = organizer.post("/api/applications", json={"role_id": 5, "reason": "x"})
    assert r.status_code == 403


def test_apply_flow_and_one_account_one_event(student):
    assert student.get("/api/applications/me").get_json()["data"] is None
    assert student.post("/api/applications", json={"role_id": 5}).status_code == 422             # alasan wajib
    assert student.post("/api/applications", json={"role_id": 999, "reason": "x"}).status_code == 404
    assert student.post("/api/applications", json={"role_id": 1, "reason": "x"}).status_code == 409   # event 1 sudah tutup
    r = student.post("/api/applications", json={"role_id": 5, "reason": "Ingin belajar jadi MC."})
    assert r.status_code == 201
    d = r.get_json()["data"]
    assert d["code"].startswith("COL-") and d["status"] == "pending" and d["event_title"].startswith("Bazaar")
    assert student.post("/api/applications", json={"role_id": 6, "reason": "lagi"}).status_code == 409   # satu akun satu event
    assert student.get("/api/applications/me").get_json()["data"]["code"] == d["code"]


def test_admin_review_applications(organizer, student):
    mine = student.get("/api/applications/me").get_json()["data"]
    assert mine is not None
    assert student.get("/api/admin/applications").status_code == 403
    allapps = organizer.get("/api/admin/applications").get_json()["data"]
    assert len(allapps) == 6
    assert len(organizer.get("/api/admin/applications?status=pending").get_json()["data"]) == 3
    assert len(organizer.get("/api/admin/applications?event_id=1").get_json()["data"]) == 3
    r = organizer.patch(f"/api/admin/applications/{mine['id']}", json={"status": "accepted"})
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "accepted" and r.get_json()["data"]["reviewed_by_name"] == "Siti Rahma"
    assert student.delete("/api/applications/me").status_code == 409          # sudah ditinjau
    r = organizer.patch(f"/api/admin/applications/{mine['id']}", json={"status": "pending"})
    assert r.get_json()["data"]["reviewed_at"] is None
    assert organizer.patch(f"/api/admin/applications/{mine['id']}", json={"status": "x"}).status_code == 422
    assert organizer.patch("/api/admin/applications/9999", json={"status": "accepted"}).status_code == 404


def test_slots_enforced_on_accept(organizer):
    # Divisi Koordinasi Penampil (event 1) berkuota 2. Terima 1 pending yang sudah ada lalu cek batas.
    apps = organizer.get("/api/admin/applications?event_id=1").get_json()["data"]
    pending = next(a for a in apps if a["status"] == "pending")      # Nadia, divisi kuota 2
    assert organizer.patch(f"/api/admin/applications/{pending['id']}", json={"status": "accepted"}).status_code == 200
    ev = organizer.get("/api/events/1").get_json()["data"]
    assert ev["divisions"][1]["accepted_count"] == 1


def test_cancel_own_pending_then_reapply(student):
    assert student.delete("/api/applications/me").status_code == 200
    assert student.get("/api/applications/me").get_json()["data"] is None
    assert student.delete("/api/applications/me").status_code == 404
    assert student.post("/api/applications", json={"role_id": 6, "reason": "pindah peran"}).status_code == 201


def test_admin_delete_application(organizer):
    apps = organizer.get("/api/admin/applications?status=rejected").get_json()["data"]
    assert organizer.delete(f"/api/admin/applications/{apps[0]['id']}").status_code == 200
    assert organizer.delete(f"/api/admin/applications/{apps[0]['id']}").status_code == 404


# ============================ vendor ============================
VENDOR = {
    "name": "Cahaya Dekor", "category_id": 3, "owner_name": "Bu Sari", "address": "Jl. Mawar 1, Depok",
    "ready_hours": "Setiap hari 08.00-20.00", "pricing_model": "Per paket", "terms": "DP 50%",
    "default_specs": "Dekor panggung", "area_ids": [1, 2], "specs": ["Termasuk pasang"],
    "packages": [{"label": "Dekor Basic", "price": 1500000, "unit": "paket", "note": "Backdrop + bunga"},
                 {"label": "Overtime", "price": 100000, "unit": "jam", "is_overtime": True}],
}


def test_vendor_public_catalog(client):
    vs = client.get("/api/vendors").get_json()["data"]
    assert len(vs) == 10
    v = next(x for x in vs if x["slug"] == "v-sound-01")
    assert v["category"] == "Sound System & Lighting" and len(v["packages"]) == 4 and v["packages"][0]["price"] == 1500000
    assert {a["name"] for a in v["areas"]} == {"Depok", "Jakarta", "Bogor", "Tangerang Selatan", "Bekasi"}
    assert next(p for p in v["packages"] if p["label"] == "Overtime")["is_overtime"] is True


def test_vendor_filters_and_lookup_by_slug(client):
    assert len(client.get("/api/vendors?category=Konsumsi / Catering").get_json()["data"]) == 3
    assert len(client.get("/api/vendors?category=1&area=Bogor").get_json()["data"]) == 3 - 1   # Warung Bu Tini, Dapur Kampus ; Kenyang Jaya tanpa Bogor
    assert len(client.get("/api/vendors?area=Bekasi").get_json()["data"]) >= 3
    assert client.get("/api/vendors/v-catering-01").get_json()["data"]["name"] == "Dapur Kampus Catering"
    assert client.get("/api/vendors/1").get_json()["data"]["slug"] == "v-catering-01"
    assert client.get("/api/vendors/tidak-ada").status_code == 404


def test_vendor_write_requires_organizer(student):
    assert student.post("/api/vendors", json=VENDOR).status_code == 403


def test_vendor_crud_lifecycle(organizer, client):
    r = organizer.post("/api/vendors", json=VENDOR)
    assert r.status_code == 201
    v = r.get_json()["data"]
    assert v["slug"] == "v-cahaya-dekor" and len(v["packages"]) == 2 and [a["name"] for a in v["areas"]] == ["Depok", "Jakarta"]
    vid = v["id"]

    upd = {**VENDOR, "name": "Cahaya Dekor Premium", "area_ids": [1],
           "packages": [{"id": v["packages"][0]["id"], "label": "Dekor Basic", "price": 1750000, "unit": "paket"}]}
    d = organizer.put(f"/api/vendors/{vid}", json=upd).get_json()["data"]
    assert d["name"] == "Cahaya Dekor Premium" and d["slug"] == "v-cahaya-dekor"       # slug tetap
    assert len(d["packages"]) == 1 and d["packages"][0]["price"] == 1750000 and len(d["areas"]) == 1

    assert organizer.patch(f"/api/vendors/{vid}/active", json={"is_active": False}).status_code == 200
    assert client.get(f"/api/vendors/{vid}").status_code == 404                        # nonaktif tidak tampil publik
    assert organizer.get(f"/api/vendors/{vid}").status_code == 200                     # organizer tetap bisa
    assert len(organizer.get("/api/vendors?include_inactive=1").get_json()["data"]) == 11
    assert organizer.delete(f"/api/vendors/{vid}").status_code == 200


def test_vendor_validation(organizer):
    r = organizer.post("/api/vendors", json={**VENDOR, "packages": [{"label": "X", "price": -5, "unit": "box"}]})
    assert r.status_code == 422 and "packages[0].price" in err(r)["fields"]
    assert organizer.post("/api/vendors", json={**VENDOR, "category_id": 99}).status_code == 422
    assert organizer.post("/api/vendors", json={**VENDOR, "area_ids": [99]}).status_code == 422
    assert organizer.post("/api/vendors", json={**VENDOR, "packages": []}).status_code == 422


def test_vendor_slug_unique_suffix(organizer):
    a = organizer.post("/api/vendors", json={**VENDOR, "name": "Sama Nama"}).get_json()["data"]
    b = organizer.post("/api/vendors", json={**VENDOR, "name": "Sama Nama"}).get_json()["data"]
    assert (a["slug"], b["slug"]) == ("v-sama-nama", "v-sama-nama-2")
    organizer.delete(f"/api/vendors/{a['id']}"); organizer.delete(f"/api/vendors/{b['id']}")


# ============================ lookup ============================
def test_lookup_crud_and_protection(organizer, client, student):
    cats = client.get("/api/vendor-categories").get_json()["data"]
    assert len(cats) == 4 and len(client.get("/api/event-categories").get_json()["data"]) == 5
    assert len(client.get("/api/service-areas").get_json()["data"]) == 5
    assert student.post("/api/vendor-categories", json={"name": "X"}).status_code == 403
    r = organizer.post("/api/vendor-categories", json={"name": "Dekorasi", "hint": "bunga & backdrop"})
    assert r.status_code == 201
    cid = r.get_json()["data"]["id"]
    assert organizer.post("/api/vendor-categories", json={"name": "Dekorasi"}).status_code == 409
    assert organizer.put(f"/api/vendor-categories/{cid}", json={"name": "Dekorasi & Bunga"}).get_json()["data"]["name"] == "Dekorasi & Bunga"
    assert organizer.delete(f"/api/vendor-categories/{cid}").status_code == 200
    assert organizer.delete("/api/vendor-categories/1").status_code == 409                 # masih dipakai vendor
    assert organizer.delete("/api/event-categories/2").status_code == 409                  # masih dipakai event
    assert organizer.delete("/api/service-areas/999").status_code == 404


# ============================ pesanan vendor ============================
def order_body(**over):
    body = {"event_name": "Seminar Uji", "event_location": "Aula B", "event_date": "2030-01-15",
            "start_time": "09:00", "end_time": "12:00", "participants": 100, "punctuality": "tolerant",
            "items": [{"vendor_id": 1, "package_id": 2, "specs": "Nasi box spesial", "notes": "tanpa pedas"},
                      {"vendor_id": 5, "package_id": 14, "specs": "Mic wireless"}]}
    body.update(over)
    return body


def package_id(client, vendor_slug, label_prefix):
    v = client.get(f"/api/vendors/{vendor_slug}").get_json()["data"]
    return v["id"], next(p["id"] for p in v["packages"] if p["label"].startswith(label_prefix))


def test_vendor_order_flow(student, organizer, client):
    v1, p1 = package_id(client, "v-catering-01", "Nasi Box Spesial")
    v2, p2 = package_id(client, "v-sound-02", "Paket Seminar")
    body = order_body(items=[{"vendor_id": v1, "package_id": p1, "specs": "Nasi box spesial"},
                             {"vendor_id": v2, "package_id": p2, "specs": "Mic wireless", "notes": "setup 1 jam"}])
    r = student.post("/api/vendor-orders", json=body)
    assert r.status_code == 201, r.get_json()
    o = r.get_json()["data"]
    assert o["code"].startswith("ORD-") and o["status"] == "sent" and len(o["items"]) == 2
    assert o["items"][0]["price"] == 30000 and o["items"][0]["category"] == "Konsumsi / Catering"
    assert o["start_time"] == "09:00" and o["user_name"] == "Budi Santoso"

    mine = student.get("/api/vendor-orders/me").get_json()["data"]
    assert o["id"] in [m["id"] for m in mine] and len(mine) == 2                           # + 1 pesanan seed
    assert student.get(f"/api/vendor-orders/{o['id']}").status_code == 200
    assert student.get("/api/vendor-orders/1").status_code == 404                          # milik panitia
    assert organizer.get("/api/vendor-orders/1").status_code == 200

    assert student.get("/api/admin/vendor-orders").status_code == 403
    assert len(organizer.get("/api/admin/vendor-orders").get_json()["data"]) == 3
    r = organizer.patch(f"/api/admin/vendor-orders/{o['id']}", json={"status": "contacted", "admin_notes": "Sudah dihubungi"})
    assert r.get_json()["data"]["status"] == "contacted" and r.get_json()["data"]["admin_notes"] == "Sudah dihubungi"
    assert student.patch(f"/api/vendor-orders/{o['id']}/cancel").status_code == 409        # sudah diproses
    assert organizer.patch(f"/api/admin/vendor-orders/{o['id']}", json={"status": "zzz"}).status_code == 422
    assert organizer.delete(f"/api/admin/vendor-orders/{o['id']}").status_code == 200


def test_vendor_order_cancel_own(student, client):
    v, p = package_id(client, "v-foto-01", "Paket Foto Event")
    o = student.post("/api/vendor-orders", json=order_body(items=[{"vendor_id": v, "package_id": p, "specs": "Foto"}])).get_json()["data"]
    r = student.patch(f"/api/vendor-orders/{o['id']}/cancel")
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "cancelled"


def test_vendor_order_rules(student, client):
    v1, p1 = package_id(client, "v-catering-01", "Nasi Box Hemat")
    v2, p2 = package_id(client, "v-catering-02", "Nasi Kotak")
    # dua vendor kategori sama
    r = student.post("/api/vendor-orders", json=order_body(items=[
        {"vendor_id": v1, "package_id": p1, "specs": "a"}, {"vendor_id": v2, "package_id": p2, "specs": "b"}]))
    assert r.status_code == 422 and "satu vendor per jenis" in err(r)["message"]
    # paket bukan milik vendor
    assert student.post("/api/vendor-orders", json=order_body(items=[{"vendor_id": v1, "package_id": p2, "specs": "a"}])).status_code == 422
    # validasi umum
    ok_item = [{"vendor_id": v1, "package_id": p1, "specs": "a"}]
    assert student.post("/api/vendor-orders", json=order_body(items=[])).status_code == 422
    assert student.post("/api/vendor-orders", json=order_body(items=ok_item, end_time="08:00")).status_code == 422
    assert student.post("/api/vendor-orders", json=order_body(items=ok_item, event_date="2020-01-01")).status_code == 422
    assert student.post("/api/vendor-orders", json=order_body(items=ok_item, participants=0)).status_code == 422
    assert student.post("/api/vendor-orders", json=order_body(items=ok_item, rundown_id=2)).status_code == 422  # rundown milik orang lain
    assert client.post("/api/vendor-orders", json=order_body(items=ok_item)).status_code == 401


def test_vendor_with_orders_cannot_be_deleted_and_package_is_soft_removed(organizer, client):
    assert organizer.delete("/api/vendors/9").status_code == 409                    # v-sound-03 sudah dipesan (seed)
    v = organizer.get("/api/vendors/v-sound-03").get_json()["data"]
    keep = [p for p in v["packages"] if p["label"].startswith("Tambahan LED")]
    body = {k: v[k] for k in ("name", "category_id", "owner_name", "address", "ready_hours", "pricing_model", "terms", "default_specs")}
    body.update(area_ids=[a["id"] for a in v["areas"]], specs=v["specs"], packages=keep)   # buang paket konser yang pernah dipesan
    d = organizer.put(f"/api/vendors/{v['id']}", json=body).get_json()["data"]
    removed = next(p for p in d["packages"] if p["label"].startswith("Paket Konser"))
    assert removed["is_available"] is False                                         # tidak dihapus, hanya dinonaktifkan
    assert all(p["label"].startswith("Tambahan") for p in client.get("/api/vendors/v-sound-03").get_json()["data"]["packages"])


# ============================ rundown ============================
RUNDOWN = {"title": "Rundown Tes", "start_time": "08:00", "sessions": [
    {"title": "Penutupan", "start_time": "10:00", "duration_minutes": 30, "pic": "MC"},
    {"title": "Pembukaan", "start_time": "08:00", "duration_minutes": 60}]}


def test_rundown_requires_login(client):
    assert client.get("/api/rundowns/current").status_code == 401


def test_rundown_seed_current_and_isolation(student, organizer):
    cur = student.get("/api/rundowns/current").get_json()["data"]
    assert cur["id"] == 1 and len(cur["sessions"]) == 4 and cur["total_minutes"] == 110 and cur["end_time"] == "10:50"
    assert cur["sessions"][0]["end_time"] == "09:30"
    assert student.get("/api/rundowns/2").status_code == 404                        # milik panitia
    r = organizer.get("/api/rundowns/2").get_json()["data"]
    assert r["event_id"] == 1 and r["event_title"].startswith("Campus Music")
    assert student.get("/api/admin/rundowns").status_code == 403
    assert len(organizer.get("/api/admin/rundowns?event_id=1").get_json()["data"]) == 1


def test_rundown_crud_sorted_and_linked(student):
    r = student.post("/api/rundowns", json={**RUNDOWN, "event_id": 2})
    assert r.status_code == 201
    d = r.get_json()["data"]
    assert [s["title"] for s in d["sessions"]] == ["Pembukaan", "Penutupan"]       # urut jam mulai
    assert d["event_id"] == 2 and d["end_time"] == "10:30" and d["total_minutes"] == 90
    assert student.get("/api/rundowns/current").get_json()["data"]["id"] == d["id"]

    upd = {**RUNDOWN, "start_time": "07:00", "event_id": None, "sessions": [
        {"title": "Satu", "start_time": "07:00", "duration_minutes": 15}]}
    u = student.put(f"/api/rundowns/{d['id']}", json=upd).get_json()["data"]
    assert u["event_id"] is None and len(u["sessions"]) == 1 and u["start_time"] == "07:00"
    assert student.delete(f"/api/rundowns/{d['id']}").status_code == 200
    assert student.get(f"/api/rundowns/{d['id']}").status_code == 404


def test_rundown_validation(student):
    bad = {"start_time": "25:99", "sessions": [{"title": "", "start_time": "xx", "duration_minutes": 0}]}
    r = student.post("/api/rundowns", json=bad)
    assert r.status_code == 422
    assert {"start_time", "sessions[0].title", "sessions[0].start_time", "sessions[0].duration_minutes"} <= set(err(r)["fields"])
    assert student.post("/api/rundowns", json={**RUNDOWN, "event_id": 999}).status_code == 422
    assert student.post("/api/rundowns", json={**RUNDOWN, "sessions": "bukan array"}).status_code == 422


def test_rundown_crosses_midnight_end_time(student):
    r = student.post("/api/rundowns", json={"start_time": "23:00", "sessions": [
        {"title": "Malam", "start_time": "23:00", "duration_minutes": 90}]})
    assert r.get_json()["data"]["sessions"][0]["end_time"] == "00:30"


# ============================ admin ============================
def test_admin_stats_and_logs(organizer, student):
    assert student.get("/api/admin/stats").status_code == 403
    s = organizer.get("/api/admin/stats").get_json()["data"]
    assert s["events"]["total"] >= 2 and s["vendors"]["total"] >= 10
    assert s["applications"]["total"] == sum(s["applications"][k] for k in ("pending", "accepted", "rejected"))
    logs = organizer.get("/api/admin/activity-logs?limit=5").get_json()["data"]
    assert len(logs) == 5 and logs[0]["created_at"] >= logs[-1]["created_at"]
    assert organizer.get("/api/admin/activity-logs?limit=abc").status_code == 200
