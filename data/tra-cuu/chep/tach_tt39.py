"""Tách 56 mục phụ lục TT 39/2024 theo tọa độ dòng (PyMuPDF dict). Dùng: python tach_tt39.py <pdf phụ lục> > tt39.json
Bản 28/11/2026, sửa theo lượt soát với ảnh:
- mục mới bắt đầu từ y_STT - 8 (dòng đầu ô nằm cao hơn số STT tới 5,5pt);
- Danh mục 1: tách hàng con theo đường kẻ ngang chỉ chạy qua cột Điều kiện + Tỷ lệ, giữ cặp điều kiện–tỷ lệ;
- xuống đoạn khi: dòng trước không có dấu cách cuối (trừ từ bị cắt giữa chừng), dòng sau bắt đầu bằng ký hiệu điểm
  (a), đ), 1., -, +), dòng trước dừng sớm so với lề phải (văn bản căn đều hai bên), hoặc sang hàng con mới."""
import json, re, sys
import fitz

COT = {"dm1": [("stt39", 0), ("stt", 135), ("ten", 182), ("dieu_kien", 270), ("ty_le", 476)],
       "dm2": [("stt39", 0), ("stt", 105), ("ten", 148), ("dieu_kien", 234)]}
MARK = re.compile(r"([a-zđ]\)|\d+\.|[-+])\s")
LOG = []


def la_y(t):
    """Dòng mở một ý: a) / đ) / 1. / - Chữ hoa / + Chữ hoa ("thanh quản
- hạ họng" là gạch nối, không phải ý mới)."""
    return bool(MARK.match(t)) and not (t[0] in "-+" and t[2:3].islower())


def cot_cua(dm, x0):
    ten = None
    for c, b in COT[dm]:
        if x0 >= b - 0.5:
            ten = c
    return ten


def ghep(dong, nhan, cot, phai):
    """dong: [(chữ, x1, hàng_con)]. Trả các đoạn nối bằng \\n."""
    out, truoc = "", None
    for t, x1, h in dong:
        if truoc is None:
            out = t
        else:
            ngan = phai is not None and truoc[1] < phai - 15 and re.search(r"[.;:][”\"]?\s*$", truoc[0])
            moi = la_y(t) or bool(ngan) or h != truoc[2]
            if not out[-1].isspace() and ((re.search(r"[\w\-\[(/]$", out) and re.match(r"[a-zà-ỹđ0-9\])]", t) and not re.match(r"[a-zđ]\)", t))
                                          or (out.endswith("-") and re.match(r"[A-Z]", t))):
                LOG.append(f"NỐI LIỀN {nhan} [{cot}]: …{out[-20:]}|{t[:20]}…")
                out += t
            elif out[-1].isspace() and not moi:
                out += t
            else:
                if out[-1].isspace():
                    ly_do = "hàng con" if h != truoc[2] else ("ký hiệu điểm" if la_y(t) else "dòng ngắn")
                    LOG.append(f"TÁCH ({ly_do}) {nhan} [{cot}]: …{out[-40:]!r} | {t[:40]!r}")
                out += "\n" + t
        truoc = (t, x1, h)
    return "\n".join(re.sub(r"[ \t]+", " ", x).strip() for x in out.split("\n"))


def ke_ngang(p, tu_x, y_min):
    """y các đường kẻ ngang chia hàng con, dưới tiêu đề bảng (y > y_min), bỏ viền ngoài bảng (x0 = 99).
    tu_x = 270 (DM1: kẻ từ cột Điều kiện, hoặc từ x 100 khi ý cuối là hàng riêng, vd PET/CT ý 4) hoặc 234 (DM2).
    Đường chia hai mục (x 100, ngay trên số STT) cũng lọt vào mục sau: mọi dòng của mục đó cùng tăng 1 chỉ số, không sao."""
    ys = []
    for dr in p.get_drawings():
        for it in dr["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 1 and abs(it[1].x - it[2].x) > 20 and min(it[1].x, it[2].x) >= tu_x - 6                     and it[1].y > y_min:
                ys.append(it[1].y)
            elif it[0] == "re" and it[1].height < 2 and it[1].width > 20 and it[1].x0 >= tu_x - 6 and it[1].y0 > y_min:
                ys.append(it[1].y0)
    return ys


def main(pdf):
    doc = fitz.open(pdf)
    muc, cur, ke = [], None, []
    for i, p in enumerate(doc, 1):
        dm = "dm1" if i <= 10 else "dm2"
        d = p.get_text("dict")
        seg = [(l["bbox"], "".join(s["text"] for s in l["spans"])) for b in d["blocks"] for l in b.get("lines", [])]
        y_dau = max(bb[3] for bb, t in seg if t.strip() == "sung" and bb[1] < 260)
        ke += [(i, y) for y in ke_ngang(p, 105.5 if dm == "dm1" else 234, y_dau + 10)]
        seg = sorted((x for x in seg if x[0][1] > y_dau + 1 and x[1].strip()), key=lambda x: x[0][1])
        moc = [(bb[1] - 8, t) for bb, t in seg if cot_cua(dm, bb[0]) == "stt39"]
        for bb, t in seg:
            truoc = [m for m in moc if m[0] <= bb[1]]
            if truoc and (not muc or muc[-1]["_moc"] != (i, truoc[-1][0])):
                cur = {"dm": dm, "stt39": int(truoc[-1][1].strip().rstrip(".")), "trang": [i], "_dong": [], "_moc": (i, truoc[-1][0])}
                muc.append(cur)
            assert cur is not None
            if i not in cur["trang"]:
                cur["trang"].append(i)
            c = cot_cua(dm, bb[0])
            if c != "stt39":
                cur["_dong"].append((i, bb[1], c, bb[0], bb[2], t))
    # lề phải mỗi cột = x1 lớn nhất của dòng trong cột đó (văn bản căn đều)
    phai = {}
    for m in muc:
        for pg, y, c, x0, x1, t in m["_dong"]:
            phai[(m["dm"], c)] = max(phai.get((m["dm"], c), 0), x1)
    kq = []
    for k, m in enumerate(muc):
        bat_dau = m.pop("_moc")
        ket_thuc = muc[k + 1]["_moc"] if k + 1 < len(muc) else (99, 0)
        ke_m = [x for x in ke if bat_dau < x < ket_thuc]
        if m["dm"] == "dm1":
            for pg in m["trang"][1:]:
                dk = sorted(x for x in m["_dong"] if x[0] == pg and x[2] == "dieu_kien")
                tl = sorted(x for x in m["_dong"] if x[0] == pg and x[2] == "ty_le")
                tl_truoc = sorted(x for x in m["_dong"] if x[0] == pg - 1 and x[2] == "ty_le")
                if dk and tl and tl_truoc and abs(dk[0][1] - tl[0][1]) < 3 and la_y(dk[0][5])                         and re.search(r"[.;:][”\"]?\s*$", tl_truoc[-1][5]):
                    ke_m.append((pg, 0.0))
                    LOG.append(f"HÀNG CON qua trang {m['dm']}-stt39 {m['stt39']} trang {pg}: {dk[0][5]!r} | {tl[0][5]!r}")
        dong = sorted(m.pop("_dong"), key=lambda x: (x[0], x[1]))
        cot = {}
        for c in ("stt", "ten", "dieu_kien", "ty_le"):
            ds, y0 = [], None
            for pg, y, cc, x0, x1, t in dong:
                if cc != c:
                    continue
                if y0 is None or (pg, y) > (y0[0], y0[1] + 3):
                    ds.append([pg, y, 0, []]); y0 = (pg, y)
                ds[-1][3].append((x0, x1, t))
            # mỗi dòng: chữ ghép theo x, x1 lớn nhất, số hàng con (số đường kẻ hàng con nằm phía trên)
            cot[c] = [("".join(t for _, _, t in sorted(g)), max(x1 for _, x1, _ in g), sum(1 for e in ke_m if e < (pg, y)))
                      for pg, y, _, g in ds]
        m["stt"] = int("".join(t for t, _, _ in cot["stt"]).strip().rstrip("."))
        nhan = f"{m['dm']}-{m['stt']}"
        m["ten"] = ghep([(t, x1, 0) for t, x1, _ in cot["ten"]], nhan, "ten", None).replace("\n", " ")
        if m["dm"] == "dm2":
            m["dieu_kien"] = ghep(cot["dieu_kien"], nhan, "dieu_kien", phai[("dm2", "dieu_kien")])
        else:
            so_hang = sorted({h for c in ("dieu_kien", "ty_le") for _, _, h in cot.get(c, [])})
            m["hang"] = [{c: ghep([x for x in cot.get(c, []) if x[2] == h], nhan, c, phai[("dm1", c)]) for c in ("dieu_kien", "ty_le")}
                         for h in so_hang]
            assert all(r["dieu_kien"] and r["ty_le"] for r in m["hang"]), nhan
        kq.append(m)
    json.dump(kq, sys.stdout, ensure_ascii=False, indent=1)
    print(f"{len(kq)} mục; lề phải: {phai}", file=sys.stderr)
    print("\n".join(LOG), file=sys.stderr)


main(sys.argv[1])
