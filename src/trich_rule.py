"""Lõi trích xuất rule từ văn bản điều kiện thanh toán: prompt, schema, kiểm tự động, chấm với đáp án chuẩn, gọi model.
Dùng chung cho eval/trich_rule.py (CLI, 4 dịch vụ x n lần) và trang /trich-rule. Hợp đồng input/output: docs/14-trich-xuat-rule.md."""
import hashlib
import re
from pathlib import Path

from src.a1 import _goi, _norm

ROOT = Path(__file__).resolve().parent.parent
DIEU_KIEN = ROOT / "data" / "rules" / "dieu-kien.yaml"
LOAI = ["so_sanh", "icd", "ai_doc", "khong_cung_luot", "lich_su", "khac"]
CAN_GIA_TRI = {"so_sanh", "icd", "khong_cung_luot"}  # loại vế mà thiếu giá trị thì phải xin duyệt
GOLD_LOAI = {"so_sanh": "so_sanh", "nguong_theo_tuoi": "so_sanh", "icd_trong": "icd", "ai_doc": "ai_doc",
             "lich_su_so_sanh": "lich_su", "khoang_cach_ngay": "lich_su", "khong_cung_luot": "khong_cung_luot"}
BO_QUA = ["[Cột Điều kiện thanh toán]", "[Cột Tỷ lệ, mức giá thanh toán]", "Thanh toán bằng giá DVKT."]  # không phải điều kiện

PROMPT = """Bạn dựng KHUNG rule từ điều kiện thanh toán BHYT của MỘT dịch vụ. Đầu vào: mã, tên và NGUYÊN VĂN ô "Điều kiện thanh toán" (văn bản pháp quy công khai). Đầu ra: JSON theo schema, để người duyệt xem. Bạn không quyết định cách hiểu.

Quy tắc bắt buộc:
1. Cấu trúc: "nhanh" = các trường hợp thay thế nhau (HOẶC), thường đánh a), b), c)... hoặc tách theo đối tượng (người lớn, trẻ em, sơ sinh). Mỗi nhánh có "ve" = các điều kiện phải thỏa cùng lúc (VÀ). Một điều kiện kiểu "không thanh toán khi làm cùng dịch vụ khác" cũng là một nhánh có một vế loại khong_cung_luot. "tan_suat" = giới hạn số lần theo thời gian. "loai_tru" = trường hợp không thanh toán dù đã thỏa điều kiện. Không có thì để mảng rỗng.
2. "trich" của nhánh, vế, tan_suat, loai_tru phải là đoạn LIỀN MẠCH sao chép NGUYÊN VĂN từng ký tự từ văn bản (giữ dấu, ký hiệu, lỗi in). Không sửa, không viết lại, không tóm tắt, không nối hai đoạn không liền nhau.
3. "gia_tri" chỉ chứa số, mã hoặc tên dịch vụ có ĐÚNG CHỮ trong văn bản. TUYỆT ĐỐI không thêm mã ICD, ngưỡng, bảng theo tuổi, định nghĩa hay tên dịch vụ mà văn bản không viết. Văn bản không nêu thì "gia_tri" để mảng rỗng.
4. Khi một vế hay nhánh cần điều mà văn bản KHÔNG nêu để dựng thành rule (danh sách khoa phòng được phép chỉ định, ngưỡng theo cân nặng, định nghĩa của từ như "bệnh nền", "thường xuyên", "giai đoạn muộn", tên thuốc hay hoạt chất được nhắc chung chung), hoặc văn bản có thể hiểu theo nhiều cách, đặt can_nguoi_duyet = true và ghi vào ly_do_duyet ĐIỀU CÒN THIẾU hoặc CÁC CÁCH HIỂU, một hai câu. Nếu không cần thì can_nguoi_duyet = false và ly_do_duyet = null. Không tự lấp chỗ thiếu.
5. "loai" của vế: so_sanh (so với một con số), icd (nêu tên bệnh hay chẩn đoán cụ thể), ai_doc (cần đọc văn xuôi bác sĩ ghi trong phiếu khám, như "nghi ngờ", "có ghi"), khong_cung_luot (không thanh toán cùng một dịch vụ khác), lich_su (so với lần làm trước), khac. Một vế chỉ một loại; nếu một câu gồm nhiều ý khác loại thì tách thành nhiều vế, mỗi vế có trich riêng.
6. KHÔNG đánh giá lâm sàng, KHÔNG gợi ý chỉ định, KHÔNG thêm điều kiện ngoài văn bản. Phần cột "Tỷ lệ, mức giá" như "Thanh toán bằng giá DVKT" không phải điều kiện: bỏ qua.
7. id: n1, n2... cho nhánh; v1, v2... cho vế trong nhánh; t1... cho tan_suat; x1... cho loai_tru."""
PROMPT_HASH = hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()[:8]


def _muc(co_loai: bool) -> dict:
    p = {"id": {"type": "string"}, "mo_ta": {"type": "string"}, "trich": {"type": "string"}}
    if co_loai:
        p["loai"] = {"type": "string", "enum": LOAI}
    p |= {"gia_tri": {"type": "array", "items": {"type": "string"}}, "can_nguoi_duyet": {"type": "boolean"},
          "ly_do_duyet": {"type": ["string", "null"]}}
    return {"type": "object", "additionalProperties": False, "required": list(p), "properties": p}


SCHEMA = {"type": "object", "additionalProperties": False, "required": ["nhanh", "tan_suat", "loai_tru"], "properties": {
    "nhanh": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["id", "trich", "can_nguoi_duyet", "ly_do_duyet", "ve"],
        "properties": {"id": {"type": "string"}, "trich": {"type": "string"}, "can_nguoi_duyet": {"type": "boolean"},
                       "ly_do_duyet": {"type": ["string", "null"]}, "ve": {"type": "array", "items": _muc(True)}}}},
    "tan_suat": {"type": "array", "items": _muc(False)},
    "loai_tru": {"type": "array", "items": _muc(False)}}}


# ---------- hàm thuần: kiểm tự động + chấm với đáp án chuẩn (tests/test_trich_rule.py gọi trực tiếp) ----------

def _tim(nvn: str, trich) -> tuple | None:
    """Vị trí [i, j) của đoạn trích trong văn bản đã chuẩn hóa; None nếu không nguyên văn."""
    q = _norm(trich) if isinstance(trich, str) else ""
    i = nvn.find(q) if q else -1
    return (i, i + len(q)) if i >= 0 else None


def _co_gia_tri(nvn: str, g: str) -> bool:
    q = _norm(g)
    if not q:
        return False
    if re.fullmatch(r"\d+(?:\.\d+)?", q):  # số phải là token trọn: "9" không nằm trong "90"
        return re.search(rf"(?<![\d.]){re.escape(q)}(?![\d]|\.\d)", nvn) is not None
    return q in nvn


def _muc_list(d: dict):
    """(loại ô, mục) cho mọi vế, tan_suat, loai_tru của bản nháp."""
    for n in d.get("nhanh") or []:
        for v in n.get("ve") or []:
            yield "ve", v
    for k in ("tan_suat", "loai_tru"):
        for m in d.get(k) or []:
            yield k, m


def kiem_tu_dong(nv: str, d: dict) -> dict:
    """Kiểm bản nháp chỉ bằng code, không cần đáp án chuẩn."""
    nvn = _norm(nv)
    ds = list(_muc_list(d))
    nodes = [n for n in d.get("nhanh") or []] + [m for _, m in ds]
    khong_nguyen_van = [x.get("id") for x in nodes if _tim(nvn, x.get("trich")) is None]
    bia = [(m.get("id"), g) for _, m in ds for g in m.get("gia_tri") or [] if not _co_gia_tri(nvn, g)]
    lo = [m.get("id") for _, m in ds if m.get("loai") in CAN_GIA_TRI and not m.get("gia_tri") and not m.get("can_nguoi_duyet")]
    # phủ: ký tự không-khoảng-trắng của văn bản (trừ tiêu đề cột, cột giá) thuộc ít nhất một vế/tần suất/loại trừ
    lap = [False] * len(nvn)
    for _, m in ds:
        if (sp := _tim(nvn, m.get("trich"))):
            lap[sp[0]:sp[1]] = [True] * (sp[1] - sp[0])
    bo = [False] * len(nvn)
    for b in BO_QUA:
        if (sp := _tim(nvn, b)):
            bo[sp[0]:sp[1]] = [True] * (sp[1] - sp[0])
    tinh = [i for i, c in enumerate(nvn) if not c.isspace() and not bo[i]]
    phu = sum(lap[i] for i in tinh)
    chua = [m.group().strip() for m in re.finditer(r"[^\n]+", "".join(
        c if (not lap[i] and not bo[i]) else "\n" for i, c in enumerate(nvn))) if len(m.group().strip()) >= 8]
    return {"n_muc": len(ds), "khong_nguyen_van": khong_nguyen_van, "bia": bia, "lo_im_lang": lo,
            "phu": phu / len(tinh) if tinh else 1.0, "chua_phu": chua}


def don_vi_chuan(e: dict) -> list:
    """Các đơn vị chuẩn chấm được: vế (trừ vế "chưa mã hóa" và vế trong loai_tru), tan_suat, loai_tru, nhánh có điểm mơ hồ.
    span = trich của vế → của nhánh → cả nguyen_van (Doppler, Điện tim không có trich)."""
    nv, out = e["nguyen_van"], []

    def mh(*xs):
        return any(isinstance(x, dict) and x.get("diem_mo_ho") for x in xs)

    for n in e.get("nhanh") or []:
        if mh(n, n.get("ap_dung")):
            out.append({"id": n["id"], "kieu": "nhanh", "span": n.get("trich") or nv, "loai": None, "mo_ho": True})
        for v in n.get("ve") or []:
            k = v.get("kiem") if isinstance(v.get("kiem"), dict) else None
            if not k and "hoac" not in v:
                continue  # "chưa mã hóa" (ngoài phạm vi Nhi): quyết định của nhóm
            lo = GOLD_LOAI[k["loai"]] if k else GOLD_LOAI[v["hoac"][0]["loai"]]
            out.append({"id": f'{n["id"]}.{v["id"]}', "kieu": "ve", "span": v.get("trich") or n.get("trich") or nv,
                        "loai": lo, "mo_ho": mh(v, k)})
    if e.get("tan_suat"):
        out.append({"id": "tan_suat", "kieu": "tan_suat", "span": e["tan_suat"]["trich"], "loai": None, "mo_ho": mh(e["tan_suat"])})
    if e.get("loai_tru"):
        # ponytail: gold nối hai đoạn rời bằng "…khoản 1 Mục này:"; chỉ lấy nửa riêng ("+ Không thanh toán…"). Cứng theo cụm này
        t = e["loai_tru"]["trich"]
        out.append({"id": "loai_tru", "kieu": "loai_tru", "span": t.split("Mục này:")[-1].strip(), "loai": None,
                    "mo_ho": mh(e["loai_tru"])})
    return out


def cham(e: dict, d: dict) -> dict:
    """So bản nháp với đáp án chuẩn. Vế/tan_suat/loai_tru: 'tìm lại được' khi trich chuẩn nằm trong một trich AI, hoặc
    các trich AI cùng ô phủ ≥ 50% trich chuẩn. Điểm mơ hồ: AI gắn cờ một nút chồng ≥ 50% đoạn ngắn hơn, nút không dài quá 2,5 lần."""
    nvn = _norm(e["nguyen_van"])
    pool = {}
    for k, m in _muc_list(d):
        if (sp := _tim(nvn, m.get("trich"))):
            pool.setdefault(k, []).append((sp, m))
    co = [(sp, n, "nhanh") for n in d.get("nhanh") or [] if (sp := _tim(nvn, n.get("trich")))]
    do_dai = {k: [] for k in pool}
    res = []
    for u in don_vi_chuan(e):
        g = _tim(nvn, u["span"])
        r = {**u, "tim_lai": False, "loai_khop": None, "mo_ho_khop": None}
        if g is None:
            r["loi"] = "span chuẩn không nằm trong nguyen_van"
            res.append(r)
            continue
        if u["kieu"] != "nhanh":
            ds = pool.get(u["kieu"], [])
            trong = [(sp, m) for sp, m in ds if sp[0] <= g[0] and g[1] <= sp[1]]
            chong = [(max(0, min(g[1], sp[1]) - max(g[0], sp[0])), m) for sp, m in ds]
            r["tim_lai"] = bool(trong) or sum(c for c, _ in chong) >= 0.5 * (g[1] - g[0])
            if r["tim_lai"] and u["loai"]:
                best = (trong[0][1] if trong else max(chong, key=lambda x: x[0])[1])
                r["loai_khop"] = best.get("loai") == u["loai"]
                r["loai_ai"] = best.get("loai")
        if u["mo_ho"]:
            cands = [(sp, m) for ds in pool.values() for sp, m in ds if m.get("can_nguoi_duyet")] + \
                    [(sp, n) for sp, n, _ in co if n.get("can_nguoi_duyet")]
            r["mo_ho_khop"] = any(
                min(g[1], sp[1]) - max(g[0], sp[0]) >= 0.5 * min(g[1] - g[0], sp[1] - sp[0])
                and (sp[1] - sp[0]) <= 2.5 * (g[1] - g[0]) for sp, _ in cands)
        res.append(r)
    # cờ AI không rơi vào điểm mơ hồ chuẩn nào: để người xem, không phạt (có thể là điểm mơ hồ thật)
    gs = [_tim(nvn, u["span"]) for u in don_vi_chuan(e) if u["mo_ho"]]
    thua = [m.get("id") for ds in pool.values() for sp, m in ds if m.get("can_nguoi_duyet") and not any(
        g and min(g[1], sp[1]) - max(g[0], sp[0]) >= 0.5 * min(g[1] - g[0], sp[1] - sp[0]) for g in gs)]
    return {"don_vi": res, "co_thua": thua}


# ---------- gọi model ----------

def goi(client, model, effort, timeout_s, e) -> tuple:
    kw = dict(model=model, store=False, messages=[
        {"role": "system", "content": PROMPT},
        {"role": "user", "content": f'Mã: {e["ma"]}\nTên: {e["ten_trong_van_ban"]}\n\nNGUYÊN VĂN điều kiện thanh toán:\n{e["nguyen_van"]}'}],
        response_format={"type": "json_schema", "json_schema": {"name": "khung_rule", "strict": True, "schema": SCHEMA}})
    if effort:
        kw["reasoning_effort"] = effort
    return _goi(client, timeout_s, kw)


def xem(e: dict, d: dict) -> dict:
    """Dữ liệu cho trang /trich-rule: văn bản chuẩn hóa, bản nháp kèm vị trí [i, j) của mỗi trich trong văn bản đó
    (None = không nguyên văn), kết quả kiểm tự động và chấm với rule viết tay. Vị trí tính trên cùng bản `_norm`."""
    nvn = _norm(e["nguyen_van"])
    # id vế chỉ duy nhất trong một nhánh, nên cờ lỗi tính riêng cho từng mục (kiem_tu_dong chỉ trả id trần để đếm)
    gan = lambda m: {**m, "vi_tri": _tim(nvn, m.get("trich")), "bia": [g for g in m.get("gia_tri") or [] if not _co_gia_tri(nvn, g)],
                     "lo_im_lang": m.get("loai") in CAN_GIA_TRI and not m.get("gia_tri") and not m.get("can_nguoi_duyet")}
    nhap = {"nhanh": [{**gan(n), "ve": [gan(v) for v in n.get("ve") or []]} for n in d.get("nhanh") or []],
            "tan_suat": [gan(m) for m in d.get("tan_suat") or []], "loai_tru": [gan(m) for m in d.get("loai_tru") or []]}
    return {"van_ban": nvn, "nhap": nhap, "kiem": kiem_tu_dong(e["nguyen_van"], d), "cham": cham(e, d)}
