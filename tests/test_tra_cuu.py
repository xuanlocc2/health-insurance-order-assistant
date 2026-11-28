"""Trang /van-ban (docs/13 mục 6.5): dữ liệu YAML, link từ dieu-kien.yaml, chữ rule khớp chữ văn bản, route."""
import re
from pathlib import Path

import pytest
import yaml

from src import app as app_mod
from src import van_ban
from src.rules import load_rules
from tests.test_app import client  # noqa: F401  (fixture đăng nhập sẵn)

ROOT = Path(__file__).resolve().parent.parent
DK = yaml.safe_load((ROOT / "data/rules/dieu-kien.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def vb():
    return van_ban.du_lieu()


def _muc(vb):
    return {m["id"]: m for d in vb["danh_muc"] for m in d["muc"]}


def gon(s):
    return re.sub(r"\s+", " ", s or "").strip()


def test_yaml_hop_le(vb):
    ids = [k["id"] for k in vb["than"]] + [m["id"] for d in vb["danh_muc"] for m in d["muc"]]
    assert len(ids) == len(set(ids))
    for d in vb["danh_muc"]:
        so = [m["stt"] for m in d["muc"]] + d["chua_chep"]
        assert sorted(so) == list(range(1, d["so_muc"] + 1)), d["id"]  # mỗi mục: có chữ, bãi bỏ, hoặc chưa chép
        for m in d["muc"]:
            assert m["id"] == f'{d["id"]}-{m["stt"]}'
            if "bai_bo" not in m:
                assert m["nguon"]["pdf"] in vb["van_ban"]["pdf"] and m["ten"]
                assert all(h["dieu_kien"] and h["ty_le"] for h in m["hang"]) if d["id"] == "dm1" else m["dieu_kien"]
    so_cc = sorted({int(x) for k in vb["than"] for p in k["doan"] for x in re.findall(r"\[\^(\d+)\]", p)})
    assert so_cc == [c["so"] for c in vb["chu_thich"]]
    assert "[?]" not in (ROOT / "data/tra-cuu/vbhn-17-2024.yaml").read_text(encoding="utf-8")


def test_muc_tra_cuu_tro_dung_muc(vb):
    muc = _muc(vb)
    co = [c for d in DK.values() for c in d.get("can_cu") or [] if "tt35" in str(c.get("van_ban", "")).lower().replace(" ", "").replace("/", "") or c.get("stt_tt35")]
    assert co and all(c.get("muc_tra_cuu") for c in co)  # căn cứ thuộc TT 35 nào cũng có link
    for c in co:
        m = muc[c["muc_tra_cuu"]]
        assert m["stt"] == c["stt_tt35"] and m["stt_tt39"] == c["stt"] and m["nguon"]["trang"] == c["trang"]


def test_nguyen_van_rule_nam_trong_van_ban(vb):
    """Chữ bác sĩ thấy là "nguyên văn" trong dieu-kien.yaml phải có nguyên chữ trong mục tương ứng (so chứa, sau khi gộp khoảng trắng).
    Điện tim chỉ trích một câu của mục 104, nên so chứa chứ không so bằng."""
    muc = _muc(vb)
    for ma, d in DK.items():
        for c in d.get("can_cu") or []:
            if not c.get("muc_tra_cuu"):
                continue
            m = muc[c["muc_tra_cuu"]]
            chu = gon(" ".join(h["dieu_kien"] + " " + h["ty_le"] for h in m["hang"]) if "hang" in m else m["dieu_kien"])
            # PCT: nguyen_van ghép hai cột, đánh dấu bằng "[Cột …]"
            phan = [p for p in re.split(r"\[Cột [^\]]*\]", d.get("nguyen_van") or "") if p.strip()]
            phan += [d["ty_le_nguyen_van"]] if d.get("ty_le_nguyen_van") else []
            assert phan, ma
            for p in phan:
                assert gon(p) in chu, (ma, p[:60])


def test_danh_muc_tra_link_tra_cuu(monkeypatch):
    monkeypatch.setitem(app_mod.state, "rules", load_rules(ROOT / "data/rules"))
    ds = {e["ma"]: e for e in app_mod.danh_muc()}
    assert ds["23.0228.1483"]["muc_tra_cuu"] == ["dm1-11"] and ds["23.0228.1483"]["bhyt"] == "dieu_kien"
    assert ds["23.0083.1523"]["muc_tra_cuu"] == ["dm2-84"]
    assert all(e["muc_tra_cuu"] == [] for e in ds.values() if e["bhyt"] != "dieu_kien")


def test_trang_van_ban(client):
    r = client.get("/van-ban")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
    for neo in ("dm1-11", "dm1-12", "dm2-84", "dm2-104", "dm2-109", "dm1-14", "dieu-4d", "dm3"):
        assert f'id="{neo}"' in r.text
    assert "<script" not in r.text  # trang tĩnh, chữ đã escape


def test_van_ban_can_dang_nhap(client):
    client.cookies.clear()
    r = client.get("/van-ban", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/dang-nhap"
