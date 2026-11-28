"""Chạy các kiến trúc A1 trên MỘT recipe, dùng lại chỉ số của eval/run_eval.py.

    python -m experiments.run --recipe openai-cloud --archs k1 k2 k3 k4 --yes
    python -m experiments.run --recipe ollama-mau --archs k1 k1x k2 k3 k3m k4 --cases "data/eval/*.yaml" --limit 10

Sinh N mẫu một lần cho mỗi yêu cầu (cache trong experiments/cache/), mỗi kiến trúc chấm trên cùng bộ mẫu.
Kết quả: experiments/results/<thời gian>-<recipe>/<kiến trúc>.md|json + trace.jsonl, rồi nối một dòng
vào experiments/ket-qua.xlsx (bỏ bằng --khong-xlsx).
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import run_eval as E  # noqa: E402
from experiments import llm  # noqa: E402
from experiments.archs import ARCHS, mau_that_bai  # noqa: E402
from src.a1 import verify  # noqa: E402


def make_a1(recipe, arch, n, khoang, trace_f, meter):
    fn, _, _ = ARCHS[arch]
    seen = {}  # lần lặp thứ j của cùng phiếu (cho k1x)

    def a1(req):
        req = llm.anon_req(req)
        khoa = [c["khoa"] for c in req["cau_hoi"]]
        S = []
        for i in range(n):
            o = llm.sample(recipe, req, i)
            S.append({**o, "v": mau_that_bai(req, o["loi"])["v"] if o["raw"] is None else
                      verify(req["phieu_kham"], o["raw"], khoang, khoa)})
        key = llm.md5(req["phieu_kham"] + "|".join(khoa))
        j = seen[key] = seen.get(key, -1) + 1
        res = fn(S, req, j)
        used = [S[j % len(S)]] if arch == "k1x" else S  # k1x chỉ dùng một mẫu mỗi lần lặp
        meter["mau"] += len(used)
        meter["goi_moi"] += sum(not s["cache"] for s in used)
        meter["tok_vao"] += sum(s["tok_vao"] or 0 for s in used)
        meter["tok_ra"] += sum(s["tok_ra"] or 0 for s in used)
        meter["ms_yeu_cau"].append(sum(s["ms"] for s in used))  # độ trễ nếu chạy tuần tự N mẫu
        trace_f.write(json.dumps({"arch": arch, "key": key, "mau": [
            {"loi": s["loi"], "tho": {x.get("khoa"): x.get("ket_qua") for x in (s["raw"] or {}).get("ve", []) if isinstance(x, dict)},
             "sau_verify": {x["khoa"]: x["ket_qua"] for x in s["v"]["ve"]}} for s in S],
            "cuoi": {x["khoa"]: x["ket_qua"] for x in res["ve"]}}, ensure_ascii=False) + "\n")
        return res
    return a1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--recipe", required=True)
    ap.add_argument("--archs", nargs="+", default=["k1", "k2", "k3", "k4"], choices=list(ARCHS))
    ap.add_argument("--cases", nargs="+", default=["data/test-cases/*.yaml", "data/eval/*.yaml"])
    ap.add_argument("--rules", default="data/rules")
    ap.add_argument("--n", type=int, help="ghi đè số mẫu của recipe")
    ap.add_argument("--limit", type=int, help="chỉ chạy N ca đầu (chạy thử)")
    ap.add_argument("--out", help="thư mục kết quả")
    ap.add_argument("--yes", action="store_true", help="đồng ý gọi model tốn tiền (recipe paid: true)")
    ap.add_argument("--khong-xlsx", action="store_true")
    a = ap.parse_args(argv)
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8")

    from src.app import load_env
    load_env()  # trước load_recipe: model_env/khóa API có thể chỉ nằm trong .env
    recipe = llm.load_recipe(a.recipe)
    n = a.n or recipe["n"]
    from src.rules import load_rules
    rules = load_rules(ROOT / a.rules)
    cases = E.load_cases(a.cases)[: a.limit]
    if not cases:
        sys.exit("Không có ca nào.")
    ts = rules.tham_so if isinstance(rules.tham_so, dict) else {}
    khoang = ts.get("khoang_hop_le")
    if isinstance(khoang, dict) and "gia_tri" in khoang:
        khoang = khoang["gia_tri"]

    n_mau = n if any(ARCHS[x][1] == "n" for x in a.archs) else 1
    uoc = E.uoc_tinh_goi(cases, rules) * n_mau
    print(f"Tối đa {uoc} lần gọi model ({recipe['model']}, recipe {recipe['ten']}, {len(cases)} ca × {n_mau} mẫu; "
          f"mẫu đã có trong cache được bỏ qua).", file=sys.stderr)
    if recipe["paid"] and not a.yes:
        sys.exit("Recipe tốn tiền: thêm --yes để chạy thật.")

    run_dir = Path(a.out) if a.out else ROOT / "experiments" / "results" / f"{datetime.now():%Y%m%d-%H%M%S}-{recipe['ten']}"
    run_dir.mkdir(parents=True, exist_ok=True)
    gia_vao, gia_ra = E._f(os.environ.get("EVAL_PRICE_IN_PER_1M")), E._f(os.environ.get("EVAL_PRICE_OUT_PER_1M"))
    out_rows = []
    with open(run_dir / "trace.jsonl", "a", encoding="utf-8") as trace_f:
        for arch in a.archs:
            _, need, lan = ARCHS[arch]
            ns = n if need == "n" else 1
            lan = n if lan == "n" else 1
            meter = {"mau": 0, "goi_moi": 0, "tok_vao": 0, "tok_ra": 0, "ms_yeu_cau": []}
            print(f"== {arch} (mẫu {ns}, lặp {lan})", file=sys.stderr)
            rec = E.chay(cases, rules, "live", lan, make_a1(recipe, arch, ns, khoang, trace_f, meter), [])
            s = E.tinh(rec, gia_vao, gia_ra)
            op = s["ops"]  # chay() không thấy usage (không qua src.a1.OpenAI) → lấy từ meter; a1_ms = tổng ms các mẫu
            op["token_vao"], op["token_ra"] = meter["tok_vao"] or None, meter["tok_ra"] or None
            op["a1_ms_p50"], op["a1_ms_p95"] = E.phan_vi(meter["ms_yeu_cau"], 50), E.phan_vi(meter["ms_yeu_cau"], 95)
            if meter["tok_vao"] and gia_vao is not None and gia_ra is not None:
                op["chi_phi_usd"] = meter["tok_vao"] / 1e6 * gia_vao + meter["tok_ra"] / 1e6 * gia_ra
            meta = {"thoi_gian": f"{datetime.now():%Y-%m-%d %H:%M}", "a1": f"live/{arch}", "model": recipe["model"],
                    "lan": lan, "so_ca": len(cases), "cases": a.cases, "phien_ban_rule": rules.phien_ban_rule,
                    "recipe": recipe["ten"], "recipe_hash": recipe["hash"], "prompt_hash": recipe["prompt_hash"],
                    "quant": recipe["quant"], "base_url": recipe["base_url"], "paid": recipe["paid"], "recipe_n": n, "arch": arch, "n_mau": ns, "temperature": recipe["temperature"],
                    "goi_moi": meter["goi_moi"], "mau_dung": meter["mau"],
                    "ghi_chu": [f"Kiến trúc {arch} trên recipe {recipe['ten']} (hash {recipe['hash']}), {ns} mẫu/yêu cầu.",
                                "engine.check p50/p95 đo trên mẫu đã cache (từ kiến trúc thứ hai trở đi): không đại diện, dùng a1_ms.",
                                "a1_ms = TỔNG ms các mẫu của một yêu cầu (độ trễ nếu chạy tuần tự), không phải thời gian chấm lại từ cache.",
                                "Dòng 'Trích dẫn A1 bị loại' trong bảng trên KHÔNG đáng tin ở báo cáo này (đếm trên đầu ra đã verify); xem trace.jsonl (tho vs sau_verify) để biết verify loại gì."]}
            md = E.render_md(s, meta)
            (run_dir / f"{arch}.md").write_text(md, encoding="utf-8")
            (run_dir / f"{arch}.json").write_text(
                json.dumps({"meta": meta, "chi_so": s, "ban_ghi": rec}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
            print(md.split("## 1.")[0])
            out_rows.append(run_dir / f"{arch}.json")
    print(f"→ {run_dir}", file=sys.stderr)

    if not a.khong_xlsx:
        try:
            from experiments.ghi_xlsx import them_dong
            for p in out_rows:
                print("Excel:", them_dong(p), file=sys.stderr)
        except Exception as e:  # kết quả đã nằm trong results/, nối lại bằng: python -m experiments.ghi_xlsx <json>
            print(f"Chưa ghi được Excel ({type(e).__name__}: {e}). Đóng file Excel rồi chạy: "
                  f"python -m experiments.ghi_xlsx {' '.join(map(str, out_rows))}", file=sys.stderr)


if __name__ == "__main__":
    main()
