"""Kiểm hàm thuần của src/trich_rule.py bằng bản nháp dựng tay, không gọi OpenAI."""
import copy
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
from src import trich_rule as t

DK = yaml.safe_load((ROOT / "data/rules/dieu-kien.yaml").read_text(encoding="utf-8"))
DOPPLER = {**DK["18.0052.0004"], "ma": "18.0052.0004"}
TOT = {"nhanh": [{"id": "n1", "trich": DOPPLER["nguyen_van"], "can_nguoi_duyet": False, "ly_do_duyet": None, "ve": [{
    "id": "v1", "mo_ta": "không cùng siêu âm tim cản âm", "trich": DOPPLER["nguyen_van"].rstrip("."),
    "loai": "khong_cung_luot", "gia_tri": ["Siêu âm tim có cản âm"], "can_nguoi_duyet": True,
    "ly_do_duyet": "Không nói cùng một thời điểm là cùng lượt hay cùng giờ."}]}], "tan_suat": [], "loai_tru": []}


def test_ban_nhap_tot_khong_loi_va_khop_chuan():
    k = t.kiem_tu_dong(DOPPLER["nguyen_van"], TOT)
    assert not k["khong_nguyen_van"] and not k["bia"] and not k["lo_im_lang"] and k["phu"] > 0.95
    c = t.cham(DOPPLER, TOT)["don_vi"][0]
    assert c["tim_lai"] and c["loai_khop"] and c["mo_ho_khop"]


def test_bat_duoc_ba_loi_va_bo_sot():
    d = copy.deepcopy(TOT)
    v = d["nhanh"][0]["ve"][0]
    v["trich"] = "Không thanh toán khi làm cùng siêu âm tim cản âm"  # viết lại, không nguyên văn
    v["gia_tri"] = ["02.0115.0005"]                                   # mã không có trong văn bản
    v["can_nguoi_duyet"] = False
    k = t.kiem_tu_dong(DOPPLER["nguyen_van"], d)
    assert k["khong_nguyen_van"] == ["v1"]
    assert k["bia"] == [("v1", "02.0115.0005")]
    d["nhanh"][0]["ve"][0]["gia_tri"] = []
    assert t.kiem_tu_dong(DOPPLER["nguyen_van"], d)["lo_im_lang"] == ["v1"]
    assert not t.cham(DOPPLER, d)["don_vi"][0]["mo_ho_khop"]


def test_so_la_token_tron():
    assert t._co_gia_tri("nhịp tim > 90 lần", "90") and not t._co_gia_tri("nhịp tim > 90 lần", "9")
    assert t._co_gia_tri(t._norm("≥ 38,3°C"), "38.3") and t._co_gia_tri(t._norm("≥ 38,3°C"), "38,3")  # phẩy = chấm


def test_moi_span_chuan_nam_trong_van_ban():
    for ma, e in DK.items():
        nvn = t._norm(e["nguyen_van"])
        for u in t.don_vi_chuan(e):
            assert t._tim(nvn, u["span"]), (ma, u["id"])
