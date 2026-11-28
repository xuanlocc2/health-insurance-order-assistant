"""Dựng data/tra-cuu/vbhn-17-2024.yaml từ bản chép phần thân (than/A đã đối chiếu với than/B) và mục phụ lục TT 39 (tt39.json).
Dùng (ở thư mục repo, venv): python -X utf8 data/tra-cuu/chep/dung_yaml.py
tt39.json do tach_tt39.py sinh từ PDF phụ lục TT 39 (cần PyMuPDF): python tach_tt39.py <pdf> > tt39.json
So hai lượt chép: python data/tra-cuu/chep/so_ab.py data/tra-cuu/chep 1 2 3 ..."""
import hashlib, json, re, sys, unicodedata
from pathlib import Path
import yaml

VB = Path(__file__).resolve().parent
REPO = VB.parents[2]
DIR = "data/van-ban/01-dvkt-va-co-so-phap-ly/"
PDF = {
    "vbhn17": {"ten": "Văn bản hợp nhất 17/VBHN-BYT (31/12/2024)",
               "url": "https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/01/17-vbhn-byt.pdf",
               "file": DIR + "2024_VBHN-17-2024-BYT_hop-nhat-TT35-2016-DVKT-BHYT.pdf"},
    "tt39_pl": {"ten": "Phụ lục Thông tư 39/2024/TT-BYT (Danh mục 1, 2)",
                "url": "https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/11/39-byt-kem.pdf",
                "file": DIR + "2024_TT-39-2024-TT-BYT_phu-luc-danh-muc-1-2_dieu-kien-thanh-toan.pdf"},
}
for v in PDF.values():
    v["sha256"] = hashlib.sha256((REPO / v["file"]).read_bytes()).hexdigest()

# chỗ A và B chép khác nhau, đã xem ảnh 500–1200 dpi để chốt (28/11/2026)
SUA = {3: [("Bộ Y [?] sửa đổi", "Bộ Y tể sửa đổi")],   # ảnh in dấu hỏi (lỗi in của bản gốc), B và OCR ghi "tế"
       15: [("gây tê[?] (trừ", "gây tê (trừ")],         # vệt dưới dòng là đuôi dấu "(", không phải dấu phẩy
       19: [("năm 2024[?]", "năm 2024")]}                # dòng ngày ký, nằm trong khối xác thực bị bỏ bên dưới


def trang(n):
    t = unicodedata.normalize("NFC", (VB / "than/A" / f"trang-{n:02d}.txt").read_text(encoding="utf-8"))
    for a, b in SUA.get(n, []):
        assert t.count(a) == 1, (n, a)
        t = t.replace(a, b)
    assert "[?]" not in t, n
    th, cc = t.split("[THÂN]")[1].split("[CHÚ THÍCH]")
    dong = lambda s: [re.sub(r"[ \t]+", " ", x).strip() for x in s.strip().splitlines() if x.strip()]
    return dong(th), dong(cc)


def noi(ds, n, dong):
    """Dòng đầu trang bắt đầu bằng chữ thường = đoạn của trang trước chạy sang: nối bằng dấu cách."""
    for i, x in enumerate(dong):
        if i == 0 and ds and x[:1].islower():
            ds[-1]["chu"] += " " + x
            if n not in ds[-1]["trang"]:
                ds[-1]["trang"].append(n)
        else:
            ds.append({"chu": x, "trang": [n]})


than, cc = [], []
for n in range(1, 20):
    th, c = trang(n)
    if n == 19:  # bỏ khối xác thực, nơi nhận, chữ ký: không phải nội dung quy định
        th = th[:th.index("BỘ Y TẾ")]
    noi(than, n, th)
    noi(cc, n, c)

# chú thích: dòng "N chữ…" mở chú thích N nếu N là số kế tiếp; các dòng khác thuộc chú thích đang mở
chu_thich = []
for d in cc:
    m = re.match(r"(\d+) (\S.*)", d["chu"])
    if m and int(m.group(1)) == len(chu_thich) + 1:
        chu_thich.append({"so": int(m.group(1)), "trang": d["trang"][:], "doan": [m.group(2)]})
    else:
        chu_thich[-1]["doan"].append(d["chu"])
        chu_thich[-1]["trang"] += [p for p in d["trang"] if p not in chu_thich[-1]["trang"]]
ref = sorted({int(x) for d in than for x in re.findall(r"\[\^(\d+)\]", d["chu"])})
assert ref == [c["so"] for c in chu_thich] == list(range(1, 16)), (ref, [c["so"] for c in chu_thich])

# phần thân theo Điều
khoi = [{"id": "mo-dau", "trang": [], "doan": []}]
for d in than:
    m = re.match(r"Điều (\d+[a-z]?)\. ", d["chu"])
    if m:
        khoi.append({"id": f"dieu-{m.group(1)}", "trang": [], "doan": []})
    khoi[-1]["doan"].append(d["chu"])
    khoi[-1]["trang"] += [p for p in d["trang"] if p not in khoi[-1]["trang"]]
assert [k["id"] for k in khoi] == ["mo-dau"] + [f"dieu-{x}" for x in "1 2 3 4 4a 4b 4c 4d 5 6 7 8".split()]

# Ghi chú (trang 51) và Danh mục 3 (trang 52)
gc, _ = trang(51)
assert gc[0] == "Ghi chú:" and len(gc) == 3
dm3, _ = trang(52)
assert dm3[3] == "STT | DVKT/Nhóm DVKT"
dm3_muc = [{"stt": int(a), "ten": b} for a, b in (x.split(" | ") for x in dm3[4:])]
assert [m["stt"] for m in dm3_muc] == list(range(1, 17))

# Danh mục 1, 2: mục trong phụ lục TT 39; mục bãi bỏ; mục chưa chép
BAI_BO = {"dm1": [14], "dm2": [12, 37, 50]}
SO_MUC = {"dm1": 15, "dm2": 109}
TIEU_DE = {"dm1": "DỊCH VỤ KỸ THUẬT Y TẾ (DVKT) CÓ QUY ĐỊNH CỤ THỂ ĐIỀU KIỆN, TỶ LỆ VÀ MỨC GIÁ THANH TOÁN",
           "dm2": "DỊCH VỤ KỸ THUẬT Y TẾ CÓ QUY ĐỊNH CỤ THỂ ĐIỀU KIỆN THANH TOÁN"}
TRANG_VBHN = {"dm1": [20, 30], "dm2": [31, 51]}
tt39 = json.loads((VB / "tt39.json").read_text(encoding="utf-8"))
# "131" của "131I" là chữ nhỏ trên (cờ superscript, span duy nhất như vậy trong phụ lục): lớp chữ làm mất, ghi lại bằng ký tự mũ
assert sum(json.dumps(x, ensure_ascii=False).count("131I") for x in tt39) == 1
for x in tt39:
    for h in x.get("hang", []):
        h["dieu_kien"] = h["dieu_kien"].replace("131I", "¹³¹I")
danh_muc = []
for dm in ("dm1", "dm2"):
    muc = []
    for x in tt39:
        if x["dm"] != dm:
            continue
        m = {"id": f"{dm}-{x['stt']}", "stt": x["stt"], "stt_tt39": x["stt39"], "ten": x["ten"]}
        if dm == "dm1":  # Danh mục 1: mỗi hàng con của bảng là một cặp điều kiện – tỷ lệ, mức giá
            m["hang"] = x["hang"]
        else:
            m["dieu_kien"] = x["dieu_kien"]
        m["sua_doi_boi"] = "TT 39/2024/TT-BYT"
        m["nguon"] = {"pdf": "tt39_pl", "trang": x["trang"]}
        muc.append(m)
    for s in BAI_BO[dm]:
        muc.append({"id": f"{dm}-{s}", "stt": s, "bai_bo": "Khoản 2 Điều 2 Thông tư 39/2024/TT-BYT"})
    muc.sort(key=lambda m: m["stt"])
    co = {m["stt"] for m in muc}
    assert len(co) == len(muc)
    danh_muc.append({"id": dm, "ten": f"Danh mục {dm[-1]}", "tieu_de": TIEU_DE[dm],
                     "trang_vbhn": TRANG_VBHN[dm], "so_muc": SO_MUC[dm], "muc": muc,
                     "chua_chep": [s for s in range(1, SO_MUC[dm] + 1) if s not in co]})

# tên và danh sách văn bản được hợp nhất: lấy nguyên chữ ở trang 1
md = khoi[0]["doan"]
hop_nhat = [x for x in md if re.match(r"\d\. Thông tư số ", x)]
assert len(hop_nhat) == 3
out = {
    "van_ban": {
        "so_hieu": "17/VBHN-BYT", "ngay": "31/12/2024",
        "ten": md[md.index("THÔNG TƯ") + 1],
        "hop_nhat": hop_nhat,
        "ghi_chu": "Bản hợp nhất của Bộ Y tế; khi có khác biệt, áp dụng văn bản gốc.",
        "pdf": PDF,
    },
    "than": khoi, "chu_thich": chu_thich, "danh_muc": danh_muc,
    "danh_muc_3": {"id": "dm3", "ten": "Danh mục 3", "tieu_de": dm3[1], "ban_hanh": dm3[2],
                   "trang_vbhn": [52], "muc": dm3_muc},
    "ghi_chu_danh_muc": {"trang_vbhn": [51], "doan": gc[1:]},
}


class D(yaml.SafeDumper):
    pass


D.add_representer(str, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|" if "\n" in s else None))
DAU = """# Toàn văn TT 35/2016/TT-BYT theo bản hợp nhất 17/VBHN-BYT (31/12/2024), cho trang /van-ban (docs/13).
# Đợt 1 (28/11/2026):
# - than, chu_thich, danh_muc_3, ghi_chu_danh_muc: hai lượt chép độc lập từ ảnh trang VBHN 17 (một lượt có lớp OCR làm gợi ý,
#   một lượt chỉ xem ảnh), so bằng máy; chỗ hai lượt khác nhau đã xem ảnh lần ba để chốt.
# - danh_muc[].muc có dieu_kien (Danh mục 2) hoặc hang [{dieu_kien, ty_le}] (Danh mục 1, mỗi hàng con của bảng một cặp): chữ thật của phụ lục TT 39/2024 (lớp chữ PDF, tách theo cột), soát lần hai với ảnh trang.
# - chua_chep: mục chưa chép (đợt 2 đọc từ ảnh VBHN 17 trang 20–51). Trang chỉ hiện số mục và link PDF.
# Bản chép hai lượt, lớp OCR, script tách phụ lục TT 39 và script dựng file này: data/tra-cuu/chep/ (docs/13 mục 8).
# Giữ nguyên lỗi in của bản gốc ("Bộ Y tể", "ô nhiễm trùng", "36°c"...). Không sửa chính tả.
"""
p = REPO / "data/tra-cuu/vbhn-17-2024.yaml"
p.parent.mkdir(exist_ok=True)
p.write_text(DAU + yaml.dump(out, Dumper=D, allow_unicode=True, sort_keys=False, width=10**6), encoding="utf-8", newline="\n")
print(p, len(khoi), "khối thân,", len(chu_thich), "chú thích,", sum(len(d["muc"]) for d in danh_muc), "mục DM1-2,",
      [len(d["chua_chep"]) for d in danh_muc], "chưa chép")
