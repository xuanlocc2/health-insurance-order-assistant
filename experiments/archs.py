"""Kiến trúc A1 = hàm thuần trên các MẪU đã verify của cùng một yêu cầu. Không gọi model, không sửa src/.

Mẫu: {"raw": JSON model hoặc None, "loi": mã lỗi gọi hoặc None, "v": kết quả a1.verify}.
Hàm trả kết quả cùng dạng a1.verify ({"ve", "so_lieu", "loi"}) nên engine dùng được nguyên.

Bất biến an toàn: gộp mẫu chỉ dùng trích dẫn ĐÃ qua verify của từng mẫu, không bao giờ thêm trích dẫn mới.
Kiến trúc cần gọi thêm model (critic K5/K6, hai bước K8, tầng K7) KHÔNG nằm ở đây, xem matrix.md.
"""
from src.a1 import _chua, _fail, gop_mau


def _loi(S):
    """Chỉ báo lỗi khi MỌI mẫu lỗi gọi; một mẫu hỏng đã tự thành chua_thay nên bỏ phiếu vẫn an toàn."""
    return S[0]["v"]["loi"] if all(s["v"]["loi"] for s in S) else None


def k1(S, req, j=0):
    """Một mẫu + verify (mốc)."""
    return S[0]["v"]


def k1x(S, req, j=0):
    """Như K1 nhưng lần lặp j dùng mẫu j: đo độ lật giữa các lần chạy (chạy với lan = n)."""
    return S[j % len(S)]["v"]


def k2(S, req, j=0):
    """Một mẫu, KHÔNG verify (chỉ để đo đóng góp của verify). Dữ liệu thô của model, chỉ chuẩn hóa dạng."""
    raw = S[0]["raw"]
    if not isinstance(raw, dict):
        return S[0]["v"]
    khoa = [c["khoa"] for c in req["cau_hoi"]]
    ve = {}
    for it in raw.get("ve") or []:
        if isinstance(it, dict) and it.get("khoa") in khoa and it["khoa"] not in ve:
            kq = it.get("ket_qua") if it.get("ket_qua") in ("dat", "chua_thay") else "chua_thay"
            ve[it["khoa"]] = {"khoa": it["khoa"], "ket_qua": kq, "trich_dan": it.get("trich_dan"),
                              "trich_them": list(it.get("trich_them") or []),
                              "trich_lien_quan": list(it.get("trich_lien_quan") or [])}
    so = [s for s in raw.get("so_lieu") or [] if isinstance(s, dict) and isinstance(s.get("truong"), str)
          and isinstance(s.get("gia_tri"), (int, float))]
    return {"ve": [ve.get(k) or _chua(k) for k in khoa], "so_lieu": so, "loi": None}


def _gop(S, req, toi_thieu):
    """Như src.a1.gop_mau (k3 đang chạy thật dùng chung hàm này); loi theo quy ước thử nghiệm (_loi)."""
    return {**gop_mau([s["v"] for s in S], [c["khoa"] for c in req["cau_hoi"]], toi_thieu), "loi": _loi(S)}


def k3(S, req, j=0):
    """Bỏ phiếu đồng thuận: dat chỉ khi MỌI mẫu dat."""
    return _gop(S, req, len(S))


def k3m(S, req, j=0):
    """Bỏ phiếu đa số."""
    return _gop(S, req, len(S) // 2 + 1)


def k4(S, req, j=0):
    """Hợp: dat nếu BẤT KỲ mẫu nào dat (tăng recall; có thể tăng 'đạt sai', phải theo dõi)."""
    return _gop(S, req, 1)


# tên → (hàm, số mẫu cần: 1 hoặc "n" của recipe, lan: số lần lặp engine mỗi ca)
ARCHS = {"k1": (k1, 1, 1), "k1x": (k1x, "n", "n"), "k2": (k2, 1, 1),
         "k3": (k3, "n", 1), "k3m": (k3m, "n", 1), "k4": (k4, "n", 1)}


def mau_that_bai(req, loi):
    """Mẫu cho lần gọi lỗi."""
    return {"raw": None, "loi": loi, "v": _fail(req, loi)}
