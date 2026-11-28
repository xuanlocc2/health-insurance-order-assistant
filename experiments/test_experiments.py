"""Test không tốn tiền: kiến trúc gộp mẫu, cache mẫu, nối Excel. Chạy: python -m pytest experiments -q"""
import json

import pytest

from experiments import llm
from experiments.archs import ARCHS, k1x, k2, k3, k3m, k4

REQ = {"cau_hoi": [{"khoa": "a"}, {"khoa": "b"}], "phieu_kham": "x"}


def ve(kq, td=None, them=()):
    return {"khoa": "a", "ket_qua": kq, "trich_dan": td, "trich_them": list(them), "trich_lien_quan": []}


def mau(a, b=("chua_thay",), so=(), loi=None):
    ves = [ve(*a), {**ve(*b), "khoa": "b"}]
    return {"raw": None, "loi": loi, "v": {"ve": ves, "so_lieu": list(so), "loi": loi}}


def kq(res, k="a"):
    return next(x for x in res["ve"] if x["khoa"] == k)


S = [mau(("dat", "sốt 39")), mau(("chua_thay",)), mau(("dat", "ho", ["sốt 39"]))]


def test_phieu_dong_thuan_va_da_so_va_hop():
    assert kq(k3(S, REQ))["ket_qua"] == "chua_thay"          # một mẫu chua_thay → hạ
    assert kq(k3m(S, REQ))["ket_qua"] == "dat"               # 2/3
    r = kq(k4(S, REQ))
    assert r["ket_qua"] == "dat" and r["trich_dan"] == "sốt 39" and r["trich_them"] == ["ho"]  # hợp, không trùng


def test_gop_khong_them_dat_moi():
    S2 = [mau(("chua_thay",)) for _ in range(3)]
    for f in (k3, k3m, k4):
        assert all(x["ket_qua"] == "chua_thay" for x in f(S2, REQ)["ve"])


def test_mau_loi_la_chua_thay_va_loi_chi_bao_khi_tat_ca_loi():
    S2 = [mau(("dat", "sốt 39")), mau(("chua_thay",), loi="a1_loi_Timeout")]
    assert kq(k3(S2, REQ))["ket_qua"] == "chua_thay" and k3(S2, REQ)["loi"] is None
    assert k3([S2[1], S2[1]], REQ)["loi"] == "a1_loi_Timeout"


def test_so_lieu_mau_thuan_bo_trong():
    s = lambda v: {"truong": "t", "gia_tri": v, "trich_dan": "t"}  # noqa: E731
    assert k4([mau(("chua_thay",), so=[s(38.0)]), mau(("chua_thay",), so=[s(39.0)])], REQ)["so_lieu"] == []
    assert len(k4([mau(("chua_thay",), so=[s(38.0)]), mau(("chua_thay",), so=[s(38.0)])], REQ)["so_lieu"]) == 1
    assert k3([mau(("chua_thay",), so=[s(38.0)]), mau(("chua_thay",))], REQ)["so_lieu"] == []  # thiếu đồng thuận


def test_k2_giu_nguyen_tho_va_k1x_lap_theo_j():
    raw = {"ve": [{"khoa": "a", "ket_qua": "dat", "trich_dan": "bịa", "trich_them": [], "trich_lien_quan": []},
                  {"khoa": "zzz", "ket_qua": "dat"}], "so_lieu": []}
    r = k2([{"raw": raw, "loi": None, "v": mau(("chua_thay",))["v"]}], REQ)
    assert kq(r)["ket_qua"] == "dat" and kq(r, "b")["ket_qua"] == "chua_thay" and len(r["ve"]) == 2  # vế lạ bị bỏ
    assert kq(k1x(S, REQ, 1))["ket_qua"] == "chua_thay" and kq(k1x(S, REQ, 3))["ket_qua"] == "dat"


def test_bang_kien_truc():
    assert ARCHS["k3"][1] == "n" and ARCHS["k1"][1] == 1 and ARCHS["k1x"][2] == "n"


def test_cache_mau_chi_goi_mot_lan(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "DIR", tmp_path)
    llm._mem.clear()
    dem = []
    monkeypatch.setattr(llm, "_call", lambda r, req, i: dem.append(i) or {"raw": {"ve": [], "so_lieu": []}, "loi": None,
                                                                           "tok_vao": 1, "tok_ra": 1, "ms": 5})
    r = {"hash": "h1"}
    req = {"cau_hoi": [{"khoa": "a", "mo_ta": "m", "cau_hoi": "q"}], "so_lieu": [], "phieu_kham": "p"}
    assert llm.sample(r, req, 0)["cache"] is False
    assert llm.sample(r, req, 0)["cache"] is True and llm.sample(r, req, 1)["cache"] is False
    assert dem == [0, 1]
    monkeypatch.setattr(llm, "_call", lambda r, req, i: dem.append(("loi", i)) or {"raw": None, "loi": "a1_loi_X", "tok_vao": None,
                                                                                    "tok_ra": None, "ms": 1})
    llm.sample(r, req, 2)
    assert llm.sample(r, req, 2)["cache"] is True and dem[-1] == ("loi", 2) and len(dem) == 3  # cùng tiến trình: giữ cả mẫu lỗi
    llm._mem.clear()  # tiến trình mới: mẫu lỗi không nằm trên đĩa nên được gọi lại
    assert llm.sample(r, req, 2)["cache"] is False and len(dem) == 4


def test_recipe_thieu_model_thoat():
    with pytest.raises(SystemExit):
        llm.load_recipe("ollama-mau")


def test_them_dong_excel(tmp_path):
    pytest.importorskip("openpyxl")
    from openpyxl import load_workbook

    from experiments import ghi_xlsx as X
    j = tmp_path / "k3.json"
    j.write_text(json.dumps({"meta": {"thoi_gian": "2026-11-27 10:00", "recipe": "r", "model": "m", "arch": "k3", "n_mau": 3,
                                      "so_ca": 5, "phien_ban_rule": "abcdef0123456789"},
                             "chi_so": {"dong": {"qua_thuan_loi": 0, "ty_le_dung": 0.9},
                                        "ve": {"ai": {"dat_sai": 0, "bo_sot_dat": 2, "ty_le_dung": 0.8}},
                                        "ops": {"ty_le_loi": 0.0}, "on_dinh": {"ve": {"ty_le_lat": None}}}}), encoding="utf-8")
    x = tmp_path / "t.xlsx"
    X.tao(x)
    assert "E-001" in X.them_dong(j, x)
    assert X.them_dong(j, x).startswith("đã có")
    ws = load_workbook(x)[X.TN]
    assert ws.cell(3, 1).value == "E-001" and ws.cell(3, 7).value == "k3" and ws.cell(3, 12).value.startswith("=IF(AND(")


def test_model_env_lay_tu_moi_truong(tmp_path, monkeypatch):
    (tmp_path / "r.yaml").write_text("model_env: THU_MODEL_X\n", encoding="utf-8")
    monkeypatch.setenv("THU_MODEL_X", "m-trong-env")
    assert llm.load_recipe(str(tmp_path / "r.yaml"))["model"] == "m-trong-env"
    monkeypatch.delenv("THU_MODEL_X")
    with pytest.raises(SystemExit):
        llm.load_recipe(str(tmp_path / "r.yaml"))
