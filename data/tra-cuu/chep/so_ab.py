"""So bản chép A, B (và lớp OCR làm phiếu thứ ba) từng trang. In mọi chỗ A khác B.
Dùng: python so_ab.py <thu_muc_vb> <trang...>"""
import sys, re, difflib, unicodedata
from pathlib import Path
vb = Path(sys.argv[1])
def doc(p):
    return unicodedata.normalize("NFC", p.read_text(encoding="utf-8"))
def tok(s):  # tách chữ và dấu câu, giữ dấu cách đơn
    return re.findall(r"\[\^\d+\]|\[\?\]|\w+|[^\w\s]|\n", re.sub(r"[ \t]+", " ", s))
def ocrnorm(s):
    return re.sub(r"\s+", " ", s)
tong = 0
for n in sys.argv[2:]:
    n = int(n); f = f"trang-{n:02d}.txt"
    a, b = doc(vb/"than/A"/f), doc(vb/"than/B"/f)
    ocr = ocrnorm(doc(vb/"ocr"/f"trang-{n:02d}.txt")) if (vb/"ocr"/f"trang-{n:02d}.txt").exists() else ""
    ta, tb = tok(a), tok(b)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    khac = [op for op in sm.get_opcodes() if op[0] != "equal"]
    print(f"=== trang {n}: A {len(ta)} token, B {len(tb)} token, {len(khac)} chỗ khác; dòng A {a.count(chr(10))} B {b.count(chr(10))}")
    for tag, i1, i2, j1, j2 in khac:
        tong += 1
        ctx = " ".join(ta[max(0,i1-6):i1]).replace("\n", "⏎")
        sa = " ".join(ta[i1:i2]).replace("\n", "⏎"); sb = " ".join(tb[j1:j2]).replace("\n", "⏎")
        sau = " ".join(ta[i2:i2+4]).replace("\n", "⏎")
        # phiếu OCR: chuỗi A/B (bỏ ⏎) có trong OCR không
        def co(x):
            x = x.replace("⏎", " ").strip()
            return "?" if not x or not re.search(r"\w", x) else ("có" if x in ocr else "-")
        print(f"  [{tag}] …{ctx} ‹A: {sa!r} | B: {sb!r}› {sau}…   OCR A:{co(sa)} B:{co(sb)}")
print("TỔNG", tong)
# lượt 2: khác về dấu cách (token bỏ qua dấu cách)
print("--- khác dấu cách ---")
for n in sys.argv[2:]:
    f = f"trang-{int(n):02d}.txt"
    la = [re.sub(r"[ \t]+", " ", x).strip() for x in doc(vb/"than/A"/f).splitlines()]
    lb = [re.sub(r"[ \t]+", " ", x).strip() for x in doc(vb/"than/B"/f).splitlines()]
    for x, y in zip(la, lb):
        if x != y and tok(x) == tok(y):
            sm = difflib.SequenceMatcher(None, x, y, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal": print(f"  trang {n}: …{x[max(0,i1-25):i2+15]!r}  vs  …{y[max(0,j1-25):j2+15]!r}")
