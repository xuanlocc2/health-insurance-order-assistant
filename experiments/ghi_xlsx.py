"""Excel chung theo dõi các thử nghiệm: experiments/ket-qua.xlsx.

    python -m experiments.ghi_xlsx --tao                      # tạo file trắng (không ghi đè nếu đã có)
    python -m experiments.ghi_xlsx experiments/results/<lần chạy>/k3.json ...   # nối kết quả vào

run.py tự gọi them_dong sau mỗi kiến trúc. Cột vàng điền tay (người chạy, VRAM, tok/s, nhận xét, trạng thái).
Ghi lại một báo cáo đã có thì bỏ qua (khóa là cột 'Báo cáo'). File đang mở trong Excel thì Windows chặn ghi:
đóng file rồi chạy lại lệnh trên. Cần openpyxl (pip install openpyxl; chưa có trong venv của repo).
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "experiments" / "ket-qua.xlsx"
TN, KT, CT, HD = "Thử nghiệm", "Kiến trúc", "Công thức", "Hướng dẫn"
MAX_HANG = 500  # công thức tổng hợp ở sheet Kiến trúc quét tới dòng này

F = "Arial"
VANG = PatternFill("solid", fgColor="FFFF99")
DAM = PatternFill("solid", fgColor="1F3864")
# (tiêu đề, độ rộng, định dạng số, điền tay?)
COT = [("Mã", 8, None, False), ("Ngày", 17, None, False), ("Người chạy", 14, None, True),
       ("Công thức (recipe)", 22, None, False), ("Model", 24, None, False), ("Quant", 9, None, False),
       ("Kiến trúc", 10, None, False), ("Số mẫu", 8, "0", False), ("Số ca", 8, "0", False),
       ("Dòng quá thuận lợi (phải 0)", 14, "0", False), ("Vế AI đạt sai (phải 0)", 14, "0", False),
       ("Qua cổng an toàn", 12, None, False), ("Vế AI bỏ sót đạt", 12, "0", False),
       ("Khớp vế AI", 11, "0.0%", False), ("Khớp trạng thái dòng", 12, "0.0%", False),
       ("Lỗi A1", 9, "0.0%", False), ("A1 p50 (ms)", 11, "#,##0", False), ("A1 p95 (ms)", 11, "#,##0", False),
       ("Token vào", 11, "#,##0", False), ("Token ra", 11, "#,##0", False), ("Chi phí (USD)", 11, "0.00", False),
       ("Độ lật vế", 10, "0.0%", False), ("Peak VRAM (GB)", 11, "0.0", True), ("Token/giây", 10, "0.0", True),
       ("Nhận xét", 40, None, True), ("Báo cáo", 38, None, False), ("Hash recipe", 13, None, False),
       ("Hash prompt", 13, None, False), ("Phiên bản rule", 14, None, False)]
C = {t: get_column_letter(i + 1) for i, (t, *_) in enumerate(COT)}
KIEN_TRUC = [  # arch, mã research, tên, bài báo/cơ sở, đã cài (Có/Chưa)
    ("k1", "K0/K1", "Một lần gọi + verify (mốc; K0 = recipe cloud, K1 = recipe local)", "Hiện trạng dự án", "Có"),
    ("k1x", "K1", "K1 lặp n lần, mỗi lần một mẫu (đo độ lật)", "Huang 2023 (độ ổn định)", "Có"),
    ("k2", "K2", "Một mẫu KHÔNG verify (đo đóng góp của verify)", "Gero 2023 (Prune), VERGE", "Có"),
    ("k3", "K3", "Bỏ phiếu đồng thuận n mẫu (dat khi mọi mẫu dat)", "Wang 2022 (self-consistency)", "Có"),
    ("k3m", "K3", "Bỏ phiếu đa số n mẫu", "Wang 2022", "Có"),
    ("k4", "K4", "Hợp trích dẫn n mẫu (dat khi bất kỳ mẫu dat)", "Gero 2023 (Omission)", "Có"),
    ("k5", "K5", "Critic cùng model (chỉ hạ dat → chua_thay)", "VERGE (judge LLM), Huang 2023", "Chưa"),
    ("k6", "K6", "Critic khác model", "MAD / heterogeneous critic", "Chưa"),
    ("k7", "K7", "Local trước, chua_thay đẩy lên cloud (chỉ nếu mục tiêu là chi phí)", "Trust or Escalate", "Chưa"),
    ("k8", "K8", "Suy luận tự do rồi chuyển JSON (2 bước)", "Tam 2024", "Chưa"),
]


def _tieu_de(ws, hang, cols):
    for i, (t, w, _, tay) in enumerate(cols, 1):
        c = ws.cell(hang, i, t)
        c.font = Font(name=F, bold=True, color="000000" if tay else "FFFFFF", size=10)
        c.fill = VANG if tay else DAM
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[hang].height = 42
    ws.freeze_panes = f"D{hang + 1}"  # chuỗi, không dùng ws.cell: ws.cell tạo ô và đẩy max_row


def _font(ws):
    for row in ws.iter_rows():
        for c in row:
            if c.font.name != F:
                c.font = Font(name=F, size=10, bold=c.font.bold, italic=c.font.italic, color=c.font.color)


def _cong(r):
    return f'=IF(AND({C["Dòng quá thuận lợi (phải 0)"]}{r}=0,{C["Vế AI đạt sai (phải 0)"]}{r}=0),"Đạt","Không đạt")'


def tao(path=None):
    path = path or XLSX
    wb = Workbook()
    hd = wb.active
    hd.title = HD
    for i, (t, b) in enumerate([
        ("Excel chung theo dõi thử nghiệm A1 (model local và kiến trúc)", True),
        ("Dữ liệu: dòng nào cũng do `python -m experiments.run` tự nối vào sheet 'Thử nghiệm'. Đừng sửa số liệu tay; sai thì chạy lại.", False),
        ("Ô nền VÀNG là chỗ điền tay: người chạy, peak VRAM (nhìn nvidia-smi), token/giây, nhận xét, trạng thái kiến trúc.", False),
        ("Cổng an toàn: 'Dòng quá thuận lợi' và 'Vế AI đạt sai' phải bằng 0. Lần chạy không qua cổng thì không dùng, dù khớp cao đến đâu.", False),
        ("So sánh chỉ có nghĩa khi cùng bộ ca, cùng phiên bản rule, cùng hash prompt. Sheet Kiến trúc chỉ tổng hợp các dòng 'Qua cổng'.", False),
        ("Dòng E-000 là ví dụ (kiến trúc 'vd'), không tính vào tổng hợp; xóa được.", False),
        ("Đang mở file trong Excel thì lệnh nối bị Windows chặn: đóng file rồi chạy lại `python -m experiments.ghi_xlsx <file json>`.", False),
    ], 1):
        hd.cell(i, 1, t).font = Font(name=F, size=12 if b else 10, bold=b)
    hd.column_dimensions["A"].width = 130

    ws = wb.create_sheet(TN)
    _tieu_de(ws, 1, COT)
    vd = ["E-000", "2026-11-27 10:00", "ví dụ", "ollama-mau", "TODO-tag-model", "Q4_K_M", "vd", 3, 102, 0, 0, None, 4, 0.93, 0.98,
          0.0, 21000, 34000, 910000, 120000, 0.0, 0.03, 5.6, 28.0, "Dòng ví dụ, xóa được", "experiments/results/.../k3.json",
          "abc123def456", "123abc456def", "rule-hash"]
    for i, v in enumerate(vd, 1):
        ws.cell(2, i, v)
    ws.cell(2, 12, _cong(2))
    _dinh_dang_hang(ws, 2)
    for c in ws[2]:
        c.font = Font(name=F, size=10, italic=True, color="808080")
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COT))}{MAX_HANG}"
    L = C["Qua cổng an toàn"]
    ws.conditional_formatting.add(f"{L}2:{L}{MAX_HANG}", CellIsRule(operator="equal", formula=['"Đạt"'], fill=PatternFill("solid", bgColor="C6EFCE")))
    ws.conditional_formatting.add(f"{L}2:{L}{MAX_HANG}", CellIsRule(operator="equal", formula=['"Không đạt"'], fill=PatternFill("solid", bgColor="FFC7CE")))

    kt = wb.create_sheet(KT)
    cot_kt = [("Mã arch", 9, None, False), ("Mã research", 11, None, False), ("Kiến trúc", 60, None, False),
              ("Cơ sở (bài báo)", 32, None, False), ("Đã cài trong code", 12, None, False),
              ("Trạng thái thử", 14, None, True), ("Số lần chạy", 10, "0", False), ("Số lần qua cổng", 11, "0", False),
              ("Khớp vế AI cao nhất (qua cổng)", 16, "0.0%", False), ("Kết luận", 50, None, True)]
    _tieu_de(kt, 1, cot_kt)
    g, l, n = (f"'{TN}'!${C[t]}$2:${C[t]}${MAX_HANG}" for t in ("Kiến trúc", "Qua cổng an toàn", "Khớp vế AI"))
    for r, (a, mr, ten, bb, cai) in enumerate(KIEN_TRUC, 2):
        for i, v in enumerate([a, mr, ten, bb, cai, "Chưa thử"], 1):
            kt.cell(r, i, v)
        kt.cell(r, 7, f"=COUNTIF({g},A{r})")
        kt.cell(r, 8, f'=COUNTIFS({g},A{r},{l},"Đạt")')
        kt.cell(r, 9, f'=IFERROR(SUMPRODUCT(MAX(({g}=A{r})*({l}="Đạt")*{n})),0)')
        for i, (_, _, nf, _) in enumerate(cot_kt, 1):
            if nf:
                kt.cell(r, i).number_format = nf
    dv = DataValidation(type="list", formula1='"Chưa thử,Đang thử,Xong,Bỏ"', allow_blank=True)
    kt.add_data_validation(dv)
    dv.add(f"F2:F{len(KIEN_TRUC) + 1}")
    for r in range(2, len(KIEN_TRUC) + 2):
        kt.cell(r, 6).fill = VANG
        kt.cell(r, 10).fill = VANG

    ct = wb.create_sheet(CT)
    cot_ct = [("Recipe", 22, None, False), ("Model", 26, None, False), ("Quant", 10, None, False), ("Máy chủ (base_url)", 30, None, False),
              ("Số mẫu n", 9, "0", False), ("Temperature", 11, "0.0", False), ("Trả phí", 8, None, False),
              ("Ghi chú", 50, None, True)]
    _tieu_de(ct, 1, cot_ct)
    for ws_ in (hd, ws, kt, ct):
        _font(ws_)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return wb


def _dinh_dang_hang(ws, r):
    for i, (_, _, nf, tay) in enumerate(COT, 1):
        c = ws.cell(r, i)
        c.font = Font(name=F, size=10)
        if nf:
            c.number_format = nf
        if tay:
            c.fill = VANG


def _g(d, *ks):
    for k in ks:
        d = d.get(k) if isinstance(d, dict) else None
    return d


def them_dong(json_path, path=None):
    """Nối một kết quả (file .json của run.py) vào sheet Thử nghiệm. Trả chuỗi báo kết quả."""
    path = path or XLSX
    jp = Path(json_path).resolve()
    d = json.loads(jp.read_text(encoding="utf-8"))
    m, s = d["meta"], d["chi_so"]
    rel = str(jp.relative_to(ROOT)).replace("\\", "/") if ROOT in jp.parents else str(jp)
    wb = load_workbook(path) if Path(path).exists() else tao(path)
    ws = wb[TN]
    cot_bc = list(C).index("Báo cáo") + 1
    if rel in [ws.cell(i, cot_bc).value for i in range(2, ws.max_row + 1)]:
        return f"đã có ({rel})"
    ids = [int(str(ws.cell(i, 1).value)[2:]) for i in range(2, ws.max_row + 1)
           if str(ws.cell(i, 1).value or "").startswith("E-") and str(ws.cell(i, 1).value)[2:].isdigit()]
    r = ws.max_row + 1
    hang = {"Mã": f"E-{max(ids, default=0) + 1:03d}", "Ngày": m["thoi_gian"], "Công thức (recipe)": m.get("recipe"),
            "Model": m.get("model"), "Quant": m.get("quant"), "Kiến trúc": m.get("arch"), "Số mẫu": m.get("n_mau"),
            "Số ca": m.get("so_ca"), "Dòng quá thuận lợi (phải 0)": _g(s, "dong", "qua_thuan_loi"),
            "Vế AI đạt sai (phải 0)": _g(s, "ve", "ai", "dat_sai"), "Vế AI bỏ sót đạt": _g(s, "ve", "ai", "bo_sot_dat"),
            "Khớp vế AI": _g(s, "ve", "ai", "ty_le_dung"), "Khớp trạng thái dòng": _g(s, "dong", "ty_le_dung"),
            "Lỗi A1": _g(s, "ops", "ty_le_loi"), "A1 p50 (ms)": _g(s, "ops", "a1_ms_p50"), "A1 p95 (ms)": _g(s, "ops", "a1_ms_p95"),
            "Token vào": _g(s, "ops", "token_vao"), "Token ra": _g(s, "ops", "token_ra"),
            "Chi phí (USD)": _g(s, "ops", "chi_phi_usd"), "Độ lật vế": _g(s, "on_dinh", "ve", "ty_le_lat"),
            "Báo cáo": rel, "Hash recipe": m.get("recipe_hash"), "Hash prompt": m.get("prompt_hash"),
            "Phiên bản rule": (m.get("phien_ban_rule") or "")[:12]}
    for i, (t, *_) in enumerate(COT, 1):
        ws.cell(r, i, hang.get(t))
    ws.cell(r, 12, _cong(r))
    _dinh_dang_hang(ws, r)
    ct = wb[CT]
    if m.get("recipe") and m["recipe"] not in [c.value for c in ct["A"]]:
        rc = ct.max_row + 1
        for i, v in enumerate([m["recipe"], m.get("model"), m.get("quant"), m.get("base_url"), m.get("recipe_n"), m.get("temperature"),
                  "có" if m.get("paid") else "không"], 1):
            ct.cell(rc, i, v).font = Font(name=F, size=10)
    wb.save(path)
    return f"{hang['Mã']} ({m.get('arch')}) → {path}"


if __name__ == "__main__":
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--tao"]:
        if XLSX.exists():
            print("Đã có", XLSX)
        else:
            tao()
            print("Đã tạo", XLSX)
    else:
        for p in sys.argv[1:]:
            print(them_dong(p))
