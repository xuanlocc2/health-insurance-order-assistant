"""Chọn tài khoản (không mật khẩu), tách dữ liệu theo tài khoản và giới hạn lượt gọi AI."""
import pytest
from fastapi.testclient import TestClient

from src import app as app_mod
from src import auth, luu_tru

LUOT = {"luot_kham": "LK-T", "benh_nhan": {"tuoi_thang": 24}, "icd": [], "sinh_hieu": {}, "phieu_kham": "Ho",
        "chi_dinh": [{"ma": None, "ten": "CRP"}]}
CA = {"ten": "Ca giả", "benh_nhan": {"tuoi_thang": 24}, "chi_dinh": [], "phieu_kham": ""}


def khach():
    return TestClient(app_mod.app, base_url="http://127.0.0.1", follow_redirects=False)


def chon(tk="bs01", c=None):
    c = c or khach()
    c.dn = c.post("/chon-tai-khoan", json={"tai_khoan": tk})
    return c


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setitem(app_mod.state, "kho", luu_tru.KhoFile(tmp_path / "ca.yaml", tmp_path / "log.jsonl"))
    monkeypatch.setitem(app_mod.state, "check", lambda luot, rules, a1: {"dong": []})
    monkeypatch.setitem(app_mod.state, "rules", type("R", (), {"phien_ban_rule": "fake"})())
    monkeypatch.setitem(app_mod.state, "a1_mode", "off")
    monkeypatch.setitem(app_mod.state, "a1", None)
    monkeypatch.setitem(app_mod.state, "lq", None)


def test_khach_vao_thang_app_khong_can_dang_nhap():
    c = khach()
    assert c.get("/").status_code == 200
    assert c.get("/toi").json() == {"tai_khoan": auth.KHACH}
    assert c.get("/cases").status_code == 200


def test_khach_trung_tai_khoan_tam_cua_kho():
    assert auth.KHACH == luu_tru.TAI_KHOAN_TAM


def test_khong_con_trang_dang_nhap():
    assert khach().get("/dang-nhap").status_code == 404
    assert khach().post("/dang-nhap", json={}).status_code in (404, 405)


@pytest.mark.parametrize("tk", ["bs01", "bs02", "bs03", "bs04", "bs05"])
def test_chon_bac_si_duoc(tk):
    c = chon(tk)
    assert c.dn.status_code == 200 and c.dn.json() == {"tai_khoan": tk}
    cookie = c.dn.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie and "max-age=172800" in cookie  # 2 ngày
    assert c.get("/toi").json() == {"tai_khoan": tk}


@pytest.mark.parametrize("tk", ["bs99", "", None, 1, "admin", ["bs01"]])
def test_chon_tai_khoan_khong_hop_le_bi_tu_choi(tk):
    c = chon(tk)
    assert c.dn.status_code == 422 and "set-cookie" not in c.dn.headers
    assert c.get("/toi").json() == {"tai_khoan": auth.KHACH}


def test_chon_khach_xoa_lua_chon():
    c = chon("bs02")
    assert c.get("/toi").json() == {"tai_khoan": "bs02"}
    chon(auth.KHACH, c)
    assert c.get("/toi").json() == {"tai_khoan": auth.KHACH}


@pytest.mark.parametrize("gia_tri", ["rac", "bs99", "BS01", "bs01.9999999999.abc", ""])
def test_cookie_gia_thanh_khach(gia_tri):
    k = khach()
    k.cookies.set(auth.COOKIE, gia_tri)
    assert k.get("/toi").json() == {"tai_khoan": auth.KHACH}


def test_cookie_chi_secure_khi_chay_https():
    r = khach().post("/chon-tai-khoan", json={"tai_khoan": "bs01"}, headers={"x-forwarded-proto": "https"})
    assert "secure" in r.headers["set-cookie"].lower()
    assert "secure" not in chon().dn.headers["set-cookie"].lower()


def test_bs05_chon_duoc_nhung_khong_co_lich_do():
    c = chon("bs05")
    assert c.get("/toi").json() == {"tai_khoan": "bs05"} and app_mod.do_luong.lich("bs05") == []


def test_khach_khong_co_lich_do():
    """Người ngoài mở link không vào được buổi đo của bs01–bs04, nên không ghi lẫn vào số đo."""
    assert app_mod.do_luong.lich(auth.KHACH) == []


def test_host_la_van_bi_chan():
    assert khach().get("/cases", headers={"host": "evil.example"}).status_code == 400


def test_ca_tu_tao_rieng_tung_tai_khoan_ca_mau_dung_chung():
    a, b = chon("bs01"), chon("bs02")
    assert a.put("/cases/TU-A1", json=CA).status_code == 200
    ids = lambda c: {x["id"] for x in c.get("/cases").json()}
    assert "TU-A1" in ids(a) and "TU-A1" not in ids(b)
    assert "DEMO-01" in ids(a) and "DEMO-01" in ids(b)
    assert b.delete("/cases/TU-A1").status_code == 404  # không xóa được ca của người khác
    assert "TU-A1" in ids(a)


def test_log_xac_nhan_ghi_dung_tai_khoan():
    c = chon("bs04")
    dong = {"thu_tu": 1, "ma": "m", "ten": "d", "trang_thai": "Cần xem lại", "o_bhyt_goi_y": None, "bac_si_chon": "tich",
            "checklist": [], "can_cu": [], "phien_ban_rule": "v"}
    body = {"luot_kham": "LK-T", "dau_vao": {k: None for k in app_mod.DAU_VAO}, "dong": [dong]}
    assert c.post("/confirm", json=body).status_code == 200
    kho = app_mod.state["kho"]
    assert len(kho.doc_xac_nhan("bs04")) == 1 and kho.doc_xac_nhan("bs01") == [] and kho.doc_xac_nhan(auth.KHACH) == []


def test_gioi_han_luot_ai_moi_ngay(monkeypatch):
    monkeypatch.setattr(app_mod, "GIOI_HAN_AI_NGAY", 2)
    monkeypatch.setattr(app_mod, "_hom_nay", lambda: "2026-11-23")
    a = chon("bs01")
    assert [a.post("/check", json=LUOT).status_code for _ in range(2)] == [200, 200]
    r = a.post("/check", json=LUOT)
    assert r.status_code == 429 and "2 lượt" in r.json()["detail"]
    assert a.post("/check", json={**LUOT, "doc_ai": False}).status_code == 200  # chạy lại quy tắc không tốn lượt AI
    assert chon("bs02").post("/check", json=LUOT).status_code == 200            # tài khoản khác không bị ảnh hưởng
    monkeypatch.setattr(app_mod, "_hom_nay", lambda: "2026-11-24")
    assert a.post("/check", json=LUOT).status_code == 200                       # sang ngày mới được tính lại


def test_khach_cung_bi_gioi_han_luot_ai(monkeypatch):
    """Không còn mật khẩu chặn người ngoài, nên giới hạn lượt AI là lớp bảo vệ khóa OpenAI."""
    monkeypatch.setattr(app_mod, "GIOI_HAN_AI_NGAY", 1)
    monkeypatch.setattr(app_mod, "_hom_nay", lambda: "2026-11-23")
    k = khach()
    assert k.post("/check", json=LUOT).status_code == 200
    assert k.post("/check", json=LUOT).status_code == 429


def test_body_sai_khong_tinh_luot(monkeypatch):
    monkeypatch.setattr(app_mod, "GIOI_HAN_AI_NGAY", 1)
    a = chon()
    assert a.post("/check", json={}).status_code == 422
    assert a.post("/check", json=LUOT).status_code == 200


def test_ngay_tinh_theo_gio_viet_nam(monkeypatch):
    class GioGia(app_mod.datetime):
        @classmethod
        def now(cls, tz=None):
            return app_mod.datetime(2026, 11, 22, 18, 0, tzinfo=app_mod.timezone.utc).astimezone(tz)
    monkeypatch.setattr(app_mod, "datetime", GioGia)
    assert app_mod._hom_nay() == "2026-11-23"  # 18h UTC là 1h sáng hôm sau ở Việt Nam
