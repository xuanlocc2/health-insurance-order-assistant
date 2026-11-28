"""Trang /van-ban: toàn văn TT 35/2016/TT-BYT theo bản hợp nhất 17/VBHN-BYT (docs/13).
Dựng HTML ở server từ data/tra-cuu/vbhn-17-2024.yaml; neo id là HTML thật nên /van-ban#dm1-11 nhảy đúng mục không cần JS."""
import functools
import re
from html import escape as e
from pathlib import Path

import yaml

FILE = Path(__file__).resolve().parent.parent / "data" / "tra-cuu" / "vbhn-17-2024.yaml"


@functools.lru_cache(maxsize=1)
def du_lieu():
    return yaml.safe_load(FILE.read_text(encoding="utf-8"))


def _chu(s):
    """Escape, rồi đổi [^N] thành số chú thích bấm được."""
    return re.sub(r"\[\^(\d+)\]", r'<sup><a href="#cc-\1">\1</a></sup>', e(s))


def _pdf(d, khoa, trang, nhan=None):
    p = d["van_ban"]["pdf"][khoa]
    a, b = trang[0], trang[-1]
    nhan = nhan or f"{'Bản hợp nhất' if khoa == 'vbhn17' else 'Phụ lục TT 39/2024'}, tr. {a}{f'–{b}' if b != a else ''}"
    return f'<a href="{e(p["url"])}#page={a}" target="_blank" rel="noopener">{e(nhan)} ↗</a>'


def _doan(ds):
    return "".join(f"<p>{_chu(x)}</p>" for x in ds)


def _than(d):
    cc = {c["so"]: c for c in d["chu_thich"]}
    out = []
    for k in d["than"]:
        so = [int(x) for x in re.findall(r"\[\^(\d+)\]", " ".join(k["doan"]))]
        dau, *sau = k["doan"]
        tieu = f"<h3>{_chu(dau)}</h3>" if k["id"].startswith("dieu-") else ""
        than = _doan(sau if tieu else k["doan"])
        chu_thich = "".join(f'<div class="cc" id="cc-{n}"><b>{n}</b> {_doan(cc[n]["doan"])}</div>' for n in so)
        out.append(f'<section class="khoi" id="{e(k["id"])}">{tieu}{than}{chu_thich}'
                   f'<div class="nguon">{_pdf(d, "vbhn17", k["trang"])}</div></section>')
    return "".join(out)


def _muc(d, m, dm):
    if "bai_bo" in m:
        return f'<article class="muc bo" id="{e(m["id"])}"><h3>Mục {m["stt"]}</h3><p>Đã bãi bỏ ({e(m["bai_bo"])}).</p></article>'
    if "hang" in m:  # Danh mục 1: giữ bảng hai cột như văn bản, mỗi hàng một cặp điều kiện – tỷ lệ
        than = ('<table class="hang"><tr><th>Điều kiện thanh toán</th><th>Tỷ lệ, mức giá thanh toán</th></tr>'
                + "".join(f'<tr><td>{_doan(h["dieu_kien"].split(chr(10)))}</td><td>{_doan(h["ty_le"].split(chr(10)))}</td></tr>'
                          for h in m["hang"]) + "</table>")
    else:
        than = f'<h4>Điều kiện thanh toán</h4>{_doan(m["dieu_kien"].split(chr(10)))}'
    return (f'<article class="muc" id="{e(m["id"])}"><h3>Mục {m["stt"]} <span class="phu">(phụ lục TT 39: STT {m["stt_tt39"]})</span>'
            f' · {e(m["ten"])}</h3>{than}'
            f'<div class="nguon">Sửa đổi bởi {e(m["sua_doi_boi"])} · Chữ lấy từ {_pdf(d, m["nguon"]["pdf"], m["nguon"]["trang"])}</div></article>')


def _chua_chep(d, dm, ds):
    a, b = ds[0], ds[-1]
    so = f"Mục {a}" if a == b else f"Mục {a}–{b}"
    return f'<div class="chua">{so}: chưa chép, xem {_pdf(d, "vbhn17", dm["trang_vbhn"])}</div>'


def _danh_muc(d, dm):
    out, chua = [], set(dm["chua_chep"])
    muc = {m["stt"]: m for m in dm["muc"]}
    s = 1
    while s <= dm["so_muc"]:
        if s in chua:
            t = s
            while t + 1 in chua:
                t += 1
            out.append(_chua_chep(d, dm, list(range(s, t + 1))))
            s = t + 1
        else:
            out.append(_muc(d, muc[s], dm))
            s += 1
    return (f'<section id="{e(dm["id"])}"><h2>{e(dm["ten"])}</h2><p class="td">{e(dm["tieu_de"])}</p>'
            f'{"".join(out)}</section>')


CSS = """
:root{--text:#333;--muted:#777;--line:#ddd;--blue:#2f78c4;--link:#2a6db5;--corner:#f5b400;--hl:#fff8d6}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:var(--text);font:14px/1.6 Arial,"Segoe UI",Helvetica,sans-serif}
main{max-width:860px;margin:0 auto;padding:16px 16px 80px}
a{color:var(--link);text-decoration:none} a:hover{text-decoration:underline}
h1{font-size:19px;margin:4px 0 2px;color:var(--blue)} h2{font-size:17px;margin:28px 0 4px;color:var(--blue);border-bottom:2px solid var(--blue);padding-bottom:3px}
h3{font-size:14.5px;margin:0 0 6px} h4{font-size:12.5px;margin:10px 0 2px;color:var(--muted);font-weight:600}
p{margin:0 0 6px}
.sh{color:var(--muted);font-size:12.5px} .ten{margin:2px 0 6px}
.note{background:#f5f5f5;border-left:3px solid var(--corner);padding:6px 10px;font-size:13px}
nav{margin:10px 0 0;font-size:13.5px;display:flex;flex-wrap:wrap;gap:2px 14px} nav a{white-space:nowrap}
.khoi,.muc{padding:10px 12px;margin:10px -12px;border-left:3px solid transparent;scroll-margin-top:12px}
.khoi:target,.muc:target{background:var(--hl);border-left-color:var(--corner)}
#mo-dau p:nth-child(-n+4){text-align:center;font-weight:600}
.cc{font-size:12.5px;color:#555;border-top:1px solid var(--line);margin-top:8px;padding-top:6px;scroll-margin-top:12px}
.cc:target{background:var(--hl)} .cc p{display:inline} .cc p+p{display:block;margin-top:4px}
.nguon{font-size:12px;color:var(--muted);margin-top:6px}
.phu{font-weight:400;color:var(--muted);font-size:12.5px}
.td{font-weight:600;margin-bottom:6px}
.bo p{color:var(--muted)}
.chua{font-size:13px;color:var(--muted);padding:6px 0;border-bottom:1px dashed var(--line)}
table{border-collapse:collapse;width:100%;font-size:13.5px} td,th{border:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
.hang{margin-top:6px} .hang th{font-size:12.5px;color:var(--muted);font-weight:600;background:#fafafa} .hang td:first-child{width:68%} .hang p:last-child{margin:0}
"""


@functools.lru_cache(maxsize=1)
def trang():
    d = du_lieu()
    vb, dm1, dm2 = d["van_ban"], *d["danh_muc"]
    d3, gc = d["danh_muc_3"], d["ghi_chu_danh_muc"]
    dm3 = "".join(f"<tr><td>{m['stt']}</td><td>{e(m['ten'])}</td></tr>" for m in d3["muc"])
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TT 35/2016 hợp nhất · Tra cứu văn bản</title><link rel="icon" href="data:,"><style>{CSS}</style></head>
<body><main>
<div class="sh">Văn bản hợp nhất {e(vb["so_hieu"])} ngày {e(vb["ngay"])} · {_pdf(d, "vbhn17", [1], "PDF gốc")}</div>
<h1>Thông tư 35/2016/TT-BYT</h1>
<p class="ten">{e(vb["ten"])}</p>
<p class="note">{e(vb["ghi_chu"])} Trang này chỉ chép chữ của văn bản, không kèm cách hiểu của nhóm.</p>
<nav><a href="#mo-dau">Phần thân</a><a href="#dm1">Danh mục 1</a><a href="#dm2">Danh mục 2</a><a href="#ghi-chu">Ghi chú</a><a href="#dm3">Danh mục 3</a></nav>
<h2>Phần thân</h2>{_than(d)}
{_danh_muc(d, dm1)}{_danh_muc(d, dm2)}
<section class="khoi" id="ghi-chu"><h3>Ghi chú (sau Danh mục 2)</h3>{_doan(gc["doan"])}<div class="nguon">{_pdf(d, "vbhn17", gc["trang_vbhn"])}</div></section>
<section id="dm3"><h2>{e(d3["ten"])}</h2><p class="td">{e(d3["tieu_de"])}</p><p class="sh">{e(d3["ban_hanh"])}</p>
<table><tr><th>STT</th><th>DVKT/Nhóm DVKT</th></tr>{dm3}</table><div class="nguon">{_pdf(d, "vbhn17", d3["trang_vbhn"])}</div></section>
</main></body></html>"""
