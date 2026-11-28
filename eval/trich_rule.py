"""Bản thử trích xuất rule từ văn bản điều kiện thanh toán. Hợp đồng input/output: docs/14-trich-xuat-rule.md.

    python eval/trich_rule.py                          # chỉ báo số lượt gọi
    python eval/trich_rule.py --lan 3 --yes            # gọi OpenAI thật (tốn tiền), 4 dịch vụ x 3 lần
    python eval/trich_rule.py --yes --model gpt-x --effort high --ghi-chu "lần chạy 1, prompt đông cứng"

Input: `nguyen_van` của 4 dịch vụ trong data/rules/dieu-kien.yaml. Đáp án chuẩn: chính 4 rule đó, nhưng
chỉ chấm phần suy ra được từ văn bản; ngưỡng/danh sách tự dựng của nhóm (nguon: tu_dung) không chấm.
Ghi báo cáo ở eval/reports/trich-rule-*.{md,json}. KHÔNG ghi vào data/rules/.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.trich_rule import DIEU_KIEN, PROMPT_HASH, cham, goi, kiem_tu_dong  # noqa: E402


# ---------- báo cáo ----------

def tong(rs: list) -> dict:
    """Gộp các lần chạy của một dịch vụ: [(kiem, cham)] → số liệu."""
    dv = [c["don_vi"] for _, c in rs]
    ve = lambda L: [u for u in L if u["kieu"] != "nhanh"]
    mh = lambda L: [u for u in L if u["mo_ho"]]
    on_dinh = sum(1 for i in range(len(dv[0])) if len({(L[i]["tim_lai"], L[i].get("loai_ai"), L[i]["mo_ho_khop"]) for L in dv}) == 1)
    return {"lan": len(rs), "don_vi": len(dv[0]),
            "ve_tim_lai": [sum(u["tim_lai"] for u in ve(L)) for L in dv], "ve_tong": len(ve(dv[0])),
            "loai_khop": [sum(bool(u["loai_khop"]) for u in L) for L in dv], "loai_tren": [sum(u["loai_khop"] is not None for u in L) for L in dv],
            "mo_ho_khop": [sum(bool(u["mo_ho_khop"]) for u in mh(L)) for L in dv], "mo_ho_tong": len(mh(dv[0])),
            "on_dinh": on_dinh,
            "nguyen_van": [len(k["khong_nguyen_van"]) for k, _ in rs], "bia": [len(k["bia"]) for k, _ in rs],
            "lo": [len(k["lo_im_lang"]) for k, _ in rs], "phu": [round(k["phu"], 3) for k, _ in rs],
            "n_muc": [k["n_muc"] for k, _ in rs]}


def md(meta: dict, ket: dict) -> str:
    L = [f"# Trích xuất rule, bản thử — {meta['ts']}", "",
         f"Model: `{meta['model']}` · reasoning_effort: `{meta['effort']}` · lần lặp: {meta['lan']} · prompt: `{PROMPT_HASH}` · "
         f"đáp án chuẩn: 4 rule trong `dieu-kien.yaml` (chỉ chấm phần suy ra được từ văn bản)", ""]
    if meta.get("ghi_chu"):
        L += [f"> {meta['ghi_chu']}", ""]
    L += ["## Tóm tắt (mỗi ô: giá trị qua các lần chạy, cách nhau bằng `/`)", "",
          "| Dịch vụ | Vế AI | Trích không nguyên văn | Giá trị bịa | Lỗ hổng im lặng | Phủ văn bản | Vế chuẩn tìm lại | Nhãn loại khớp | Điểm mơ hồ tìm lại | Ổn định |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    s = lambda x: "/".join(str(i) for i in x)
    for ma, r in ket.items():
        t = r["tong"]
        L.append(f"| {r['ten']} | {s(t['n_muc'])} | {s(t['nguyen_van'])} | {s(t['bia'])} | {s(t['lo'])} | {s(t['phu'])} | "
                 f"{s(t['ve_tim_lai'])} / {t['ve_tong']} | {s(t['loai_khop'])} / {s(t['loai_tren'])} | "
                 f"{s(t['mo_ho_khop'])} / {t['mo_ho_tong']} | {t['on_dinh']}/{t['don_vi']} |")
    L += ["", "Mục tiêu: trích không nguyên văn = 0, giá trị bịa = 0, lỗ hổng im lặng = 0. Các cột còn lại chỉ báo cáo.", ""]
    for ma, r in ket.items():
        k1, c1 = r["rs"][0]
        L += [f"## {r['ten']} (`{ma}`), lần chạy 1", ""]
        for nhan, ds in (("Trích không nguyên văn", k1["khong_nguyen_van"]), ("Giá trị bịa", k1["bia"]),
                         ("Lỗ hổng im lặng", k1["lo_im_lang"]), ("Phần văn bản chưa thuộc vế nào", k1["chua_phu"]),
                         ("Cờ xin duyệt của AI ngoài các điểm mơ hồ chuẩn (để người xem)", c1["co_thua"])):
            L.append(f"- **{nhan}:** {ds if ds else 'không'}")
        L += ["", "| Đơn vị chuẩn | Loại | Tìm lại | Nhãn AI | Mơ hồ chuẩn | AI gắn cờ |", "|---|---|---|---|---|---|"]
        for u in c1["don_vi"]:
            L.append(f"| {u['id']} | {u['kieu']}/{u['loai'] or '-'} | {'có' if u['tim_lai'] else ('-' if u['kieu']=='nhanh' else 'KHÔNG')} | "
                     f"{u.get('loai_ai', '-')} | {'có' if u['mo_ho'] else '-'} | "
                     f"{'-' if u['mo_ho_khop'] is None else ('có' if u['mo_ho_khop'] else 'KHÔNG')} |")
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lan", type=int, default=3)
    ap.add_argument("--model")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--timeout", type=float, default=180)
    # mặc định 4 dịch vụ gốc để báo cáo so được với các lượt trước; HbA1c (thêm 28/11) chạy bằng --only 23.0083.1523
    ap.add_argument("--only", nargs="*", default=["23.0228.1483", "23.0130.1549", "18.0052.0004", "02.0085.1778"],
                    help="chỉ các mã dịch vụ này")
    ap.add_argument("--yes", action="store_true", help="xác nhận gọi OpenAI thật")
    ap.add_argument("--ghi-chu", default="")
    a = ap.parse_args()
    dk = yaml.safe_load(DIEU_KIEN.read_text(encoding="utf-8"))
    dk = {k: v for k, v in dk.items() if not a.only or k in a.only}
    n = len(dk) * a.lan
    if not a.yes:
        sys.exit(f"{len(dk)} dịch vụ x {a.lan} lần = {n} lượt gọi OpenAI thật. Thêm --yes để chạy.")
    from src.app import load_env
    load_env()
    model, key = a.model or os.environ.get("OPENAI_MODEL"), os.environ.get("OPENAI_API_KEY")
    if not (model and key):
        sys.exit("Cần OPENAI_API_KEY và model (--model hoặc OPENAI_MODEL).")
    from openai import OpenAI
    client = OpenAI(timeout=a.timeout, max_retries=1)
    jobs = [(ma, i) for ma in dk for i in range(a.lan)]
    with ThreadPoolExecutor(4) as ex:
        outs = list(ex.map(lambda j: goi(client, model, a.effort, a.timeout, {**dk[j[0]], "ma": j[0]}), jobs))
    ket = {}
    for (ma, i), (raw, loi) in zip(jobs, outs):
        r = ket.setdefault(ma, {"ten": dk[ma]["ten"], "rs": [], "nhap": [], "loi": []})
        if loi:
            r["loi"].append(loi)
            continue
        r["nhap"].append(raw)
        r["rs"].append((kiem_tu_dong(dk[ma]["nguyen_van"], raw), cham(dk[ma], raw)))
    loi = {ma: r["loi"] for ma, r in ket.items() if r["loi"]}
    ket = {ma: {**r, "tong": tong(r["rs"])} for ma, r in ket.items() if r["rs"]}
    meta = {"ts": datetime.now().strftime("%Y-%m-%d %H:%M"), "model": model, "effort": a.effort, "lan": a.lan,
            "prompt": PROMPT_HASH, "ghi_chu": a.ghi_chu, "loi_goi": loi}
    out = ROOT / "eval" / "reports" / f"trich-rule-{datetime.now():%Y%m%d-%H%M%S}"
    out.with_suffix(".md").write_text(md(meta, ket) + (f"\n\n**Lỗi gọi:** {loi}\n" if loi else ""), encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps({"meta": meta, "ket": {
        ma: {"ten": r["ten"], "tong": r["tong"], "nhap": r["nhap"], "kiem": [k for k, _ in r["rs"]], "cham": [c for _, c in r["rs"]]}
        for ma, r in ket.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Đã ghi {out.with_suffix('.md')}" + (f" · lỗi gọi: {loi}" if loi else ""))


if __name__ == "__main__":
    main()
