"""Cắt ảnh đúng dòng điều kiện trong PDF gốc cho nút "Vì sao?" (web/can-cu/*.png).

    python data/van-ban/cat_anh_can_cu.py

Đọc can_cu (file, stt, stt_tt35, trang) của từng mục trong data/rules/dieu-kien.yaml, tìm dòng theo số STT ở
cột 1 của bảng (đối chiếu thêm STT theo TT 35 ở cột 2), cắt theo đường kẻ của bảng. Dòng sang trang thì mỗi
trang một ảnh, trang sau bắt đầu dưới hàng tiêu đề lặp lại. Tên ảnh: {mã}-{số thứ tự}.png; ghi tên vào trường
`anh` của can_cu (sửa tay, check_rules.py kiểm file có tồn tại). Cần PyMuPDF (pip install pymupdf).
Không tìm thấy dòng → dừng, không ghi ảnh đoán.
"""
import sys
from pathlib import Path

import fitz
import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "web" / "can-cu"
ZOOM = 2


def _ke(p):
    """(đường kẻ ngang y, đường kẻ dọc x) của trang, đã sắp."""
    ngang, doc = set(), set()
    for dr in p.get_drawings():
        for it in dr["items"]:
            r = fitz.Rect(it[1], it[2]) if it[0] == "l" else it[1] if it[0] == "re" else None
            if r is None:
                continue
            if abs(r.y1 - r.y0) < 2:
                ngang.add(round(r.y0, 1))
            if abs(r.x1 - r.x0) < 2:
                doc.add(round(r.x0, 1))
    return sorted(ngang), sorted(doc)


def _stt_cot1(p, doc):
    """[(y, số)] của các ô STT ở cột 1, bỏ hàng tiêu đề."""
    return [(y0, t) for x0, y0, x1, y1, t, *_ in p.get_text("words") if doc[0] <= x0 < doc[1] and t.isdigit()]


def cat(pdf, stt, stt_tt35, trang):
    """→ [Pixmap] một ảnh cho mỗi trang mà dòng chiếm."""
    d, anh = fitz.open(pdf), []
    for i, so_trang in enumerate(trang):
        p = d[so_trang - 1]
        ngang, doc = _ke(p)
        o = _stt_cot1(p, doc)
        if i == 0:
            dong = [y for y, t in o if t == str(stt)]
            cot2 = {t for x0, y0, x1, y1, t, *_ in p.get_text("words")
                    if doc[1] <= x0 < doc[2] and dong and abs(y0 - dong[0]) < 3}
            if len(dong) != 1 or (stt_tt35 is not None and str(stt_tt35) not in cot2):
                sys.exit(f"{pdf.name} tr.{so_trang}: không thấy đúng một dòng STT {stt} / STT TT35 {stt_tt35}")
            tren, tu = max(y for y in ngang if y <= dong[0] + 1), dong[0]
        else:
            tren = tu = ngang[1]  # dưới hàng tiêu đề lặp lại
        sau = [y for y, _ in o if y > tu + 2]  # ô STT của dòng kế tiếp
        duoi = max(y for y in ngang if y <= sau[0] + 1) if sau else ngang[-1]
        clip = fitz.Rect(doc[0] - 1, tren - 1, doc[-1] + 1, duoi + 1)
        anh.append(p.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip))
    return anh


def main():
    dk = yaml.safe_load((ROOT / "data" / "rules" / "dieu-kien.yaml").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    for ma, e in dk.items():
        n = 0
        for c in e.get("can_cu") or []:
            if not (c.get("file") and c.get("stt") and c.get("trang")):
                continue
            for px in cat(ROOT / c["file"], c["stt"], c.get("stt_tt35"), c["trang"]):
                n += 1
                px.save(OUT / f"{ma}-{n}.png")
                print(f"{ma}-{n}.png  {px.width}x{px.height}")


if __name__ == "__main__":
    main()
