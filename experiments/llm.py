"""Gọi model theo recipe (YAML) và lưu cache từng mẫu. Không sửa src/a1.py.

Một "mẫu" = một lần gọi model cho một yêu cầu A1. Sinh N mẫu MỘT LẦN cho mỗi (recipe, yêu cầu),
các kiến trúc K1/K2/K3/K4 chỉ là hàm thuần trên N mẫu đó (archs.py) nên chấm lại không gọi model nữa.
Đĩa chỉ lưu mẫu gọi thành công; lần lỗi (timeout, mạng) được gọi lại ở lần chạy SAU, còn trong một lần chạy
mọi kiến trúc dùng đúng tập mẫu đã có (kể cả mẫu lỗi) để so sánh công bằng.
"""
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import yaml
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.a1 import SYSTEM_PROMPT, _schema, _user_msg  # noqa: E402
from src.an_danh import an_danh  # noqa: E402

DIR = Path(__file__).resolve().parent
# khóa quyết định đầu ra của model → vào hash của recipe (ghi_chu, paid, ten không vào)
_KHOA_HASH = ("base_url", "model", "temperature", "top_p", "seed_base", "max_tokens", "response_format",
              "reasoning_effort", "extra_body", "gui_store_false")
_MAC_DINH = {"base_url": None, "api_key": None, "api_key_env": "OPENAI_API_KEY", "model": None, "model_env": None,
             "temperature": None, "top_p": None, "seed_base": None, "max_tokens": None, "timeout_s": 120,
             "response_format": "json_schema", "reasoning_effort": None, "extra_body": {}, "gui_store_false": True,
             "prompt_file": None, "paid": False, "n": 3, "quant": None, "ghi_chu": ""}


def md5(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()[:12]


def load_recipe(ref: str) -> dict:
    """ref = đường dẫn .yaml hoặc tên file trong experiments/recipes/ (không đuôi)."""
    p = Path(ref)
    if not p.exists():
        p = DIR / "recipes" / (ref + ".yaml")
    r = {**_MAC_DINH, **(yaml.safe_load(p.read_text(encoding="utf-8")) or {})}
    r["ten"] = p.stem
    if not r["model"] and r["model_env"]:
        r["model"] = os.environ.get(r["model_env"])
    if not r["model"] or str(r["model"]).startswith("TODO"):
        sys.exit(f"Recipe {p.name}: chưa điền 'model' (hoặc đặt biến {r['model_env']}).")
    r["prompt"] = Path(r["prompt_file"]).read_text(encoding="utf-8") if r["prompt_file"] else SYSTEM_PROMPT
    r["prompt_hash"] = md5(r["prompt"])
    r["hash"] = md5(json.dumps({k: r[k] for k in _KHOA_HASH} | {"prompt": r["prompt_hash"]},
                               sort_keys=True, default=str))
    if r["n"] > 1 and not r["temperature"]:
        print(f"CẢNH BÁO {p.name}: n={r['n']} mà temperature rỗng/0 → các mẫu có thể giống hệt, K3/K4 không đo được gì "
              f"(model suy luận không nhận temperature thì bỏ qua cảnh báo này).", file=sys.stderr)
    return r


def anon_req(req: dict) -> dict:
    """Ẩn danh một lần; gửi và verify trên CÙNG bản này (như make_live)."""
    return {**req, "phieu_kham": an_danh(req.get("phieu_kham"))}


_clients: dict = {}
_mem: dict = {}  # mọi kết quả trong tiến trình, kể cả lỗi: các kiến trúc trong một lần chạy thấy CÙNG tập mẫu


def _client(r):
    if r["hash"] not in _clients:
        key = r["api_key"] or os.environ.get(r["api_key_env"]) or "chua-dat-khoa"
        _clients[r["hash"]] = OpenAI(base_url=r["base_url"], api_key=key, timeout=r["timeout_s"], max_retries=0)
    return _clients[r["hash"]]


def _json(txt):
    """Model không ép schema hay hay bọc ```json: lấy khối {...} ngoài cùng."""
    txt = (txt or "").strip()
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", txt, re.S)
        return json.loads(m.group(0)) if m else json.loads(txt)


def _call(r, req, i):
    schema = _schema(req)
    system = r["prompt"]
    kw = {"model": r["model"], "messages": [{"role": "user", "content": _user_msg(req)}]}
    if r["response_format"] == "json_schema":
        kw["response_format"] = {"type": "json_schema", "json_schema": {"name": "a1_ket_qua", "strict": True, "schema": schema}}
    else:
        if r["response_format"] == "json_object":
            kw["response_format"] = {"type": "json_object"}
        system += "\n\nTrả lời CHỈ bằng một JSON đúng schema sau, không thêm chữ nào khác:\n" + json.dumps(schema, ensure_ascii=False)
    kw["messages"].insert(0, {"role": "system", "content": system})
    for k in ("temperature", "top_p", "max_tokens", "reasoning_effort"):
        if r[k] is not None:
            kw[k] = r[k]
    if r["seed_base"] is not None:
        kw["seed"] = r["seed_base"] + i
    if r["gui_store_false"]:
        kw["store"] = False
    if r["extra_body"]:
        kw["extra_body"] = r["extra_body"]
    t0 = time.perf_counter()
    out = {"raw": None, "loi": None, "tok_vao": None, "tok_ra": None, "ms": 0}
    try:
        resp = _client(r).chat.completions.create(**kw)
        ch = resp.choices[0]
        u = getattr(resp, "usage", None)
        if u is not None:
            out["tok_vao"], out["tok_ra"] = u.prompt_tokens, u.completion_tokens
        if getattr(ch.message, "refusal", None):
            out["loi"] = "a1_tu_choi"
        elif ch.finish_reason == "length":
            out["loi"] = "a1_bi_cat_do_dai"
        else:
            out["raw"] = _json(ch.message.content)
    except json.JSONDecodeError:
        out["loi"] = "a1_json_loi"
    except Exception as e:  # chỉ ghi tên lớp lỗi, không ghi nội dung
        out["loi"] = f"a1_loi_{type(e).__name__}"
    out["ms"] = int((time.perf_counter() - t0) * 1000)
    return out


def sample(r: dict, req: dict, i: int) -> dict:
    """req đã ẩn danh (anon_req). Trả {raw, loi, tok_vao, tok_ra, ms, cache: bool}."""
    key = md5(_user_msg(req) + json.dumps(_schema(req), sort_keys=True))
    mk = (r["hash"], key, i)
    if mk in _mem:
        return {**_mem[mk], "cache": True}
    f = DIR / "cache" / r["hash"] / f"{key}-{i}.json"
    if f.exists():
        _mem[mk] = json.loads(f.read_text(encoding="utf-8"))
        return {**_mem[mk], "cache": True}
    out = _mem[mk] = _call(r, req, i)
    if out["raw"] is not None:  # đĩa chỉ giữ mẫu thành công: lần chạy sau gọi lại mẫu lỗi
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return {**out, "cache": False}
