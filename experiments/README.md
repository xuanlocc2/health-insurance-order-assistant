# experiments/ — thử nhiều kiến trúc và recipe cho A1

Mục đích: so các cách dùng model (cloud và local) cho A1 trên **cùng bộ ca, cùng chỉ số** với `eval/run_eval.py`. Không sửa `src/` hay `eval/`. Cơ sở khoa học và lý do từng kiến trúc: [../research/kien-truc-sinh-roi-loc.md](../research/kien-truc-sinh-roi-loc.md). Bảng kiến trúc ↔ bài báo ↔ trạng thái: [matrix.md](matrix.md). Giải thích logic chung và khác biệt giữa các kiến trúc: [bao-cao-kien-truc.md](bao-cao-kien-truc.md).

| Thành phần | File |
|---|---|
| Recipe = một cấu hình model (máy chủ, model, quant, temperature, seed, kiểu ép JSON, prompt) | [recipes/*.yaml](recipes/) |
| Gọi model + cache từng mẫu | [llm.py](llm.py) |
| Kiến trúc = hàm thuần gộp các mẫu (K1, K1x, K2, K3, K3m, K4) | [archs.py](archs.py) |
| Chạy một recipe với nhiều kiến trúc, xuất báo cáo | [run.py](run.py) |
| **Excel chung** ghi kết quả | `ket-qua.xlsx` (nối bằng [ghi_xlsx.py](ghi_xlsx.py)) |
| Kết quả từng lần chạy (md, json, trace.jsonl) | `results/<thời gian>-<recipe>/` |

## Cách chạy

```bash
# 1. một recipe, nhiều kiến trúc. Sinh n mẫu một lần, mọi kiến trúc chấm trên cùng bộ mẫu
python -m experiments.run --recipe ollama-mau --archs k1 k1x k2 k3 k3m k4 --limit 10     # thử 10 ca trước
python -m experiments.run --recipe openai-cloud --archs k1 k3 k4 --yes                  # recipe tốn tiền cần --yes

# 2. Excel: run.py tự nối. Nếu báo chưa ghi được (file đang mở): đóng Excel rồi
python -m experiments.ghi_xlsx experiments/results/<lần chạy>/k3.json

# 3. test, không tốn tiền
python -m pytest experiments -q
```

`openpyxl` chỉ cần cho phần Excel (`pip install -r requirements-dev.txt`). Chưa có thì kết quả vẫn nằm trong `results/`, nối Excel sau.

Nếu chia sẻ `ket-qua.xlsx` qua git, file nhị phân dễ xung đột khi gộp. Nguồn gốc là `results/*.json`: `ghi_xlsx` dựng lại được các dòng số liệu từ đó, nhưng các cột điền tay (vàng) sẽ mất.

## Quy tắc

1. **Cổng an toàn trước**: *dòng quá thuận lợi* và *vế AI đạt sai* phải bằng 0 (cột L của Excel hiện Đạt/Không đạt). Lần chạy không qua cổng không dùng, dù khớp cao.
2. **Báo trước số lượt gọi** (run.py in "Tối đa N lần gọi"). Recipe `paid: true` đòi `--yes`. Cache: mẫu đã gọi thành công không gọi lại; lần lỗi thì gọi lại.
3. **K3/K4 cần temperature > 0** (run.py cảnh báo). Nếu các mẫu giống hệt thì bỏ phiếu và hợp không đo được gì. Mẫu số 0 là mẫu của K1, nên K1 và K3 so với nhau công bằng.
4. **Chỉ so các lần chạy cùng bộ ca, cùng `phien_ban_rule`, cùng hash prompt** (Excel ghi cả ba). Đổi prompt = recipe mới (hash đổi).
5. **Cổng K3/K4 chỉ dùng trích dẫn đã qua `verify` của từng mẫu**, không thêm trích dẫn mới. Kiến trúc có critic phải chỉ được hạ `dat → chua_thay`, và code phải ép điều đó (không dựa vào prompt).
6. Chỉ dữ liệu giả hoặc đã ẩn danh; `an_danh` vẫn chạy trước khi gửi model (kể cả local, để kết quả khớp với production).

## Đọc kết quả

- `a1_ms` trong báo cáo là **tổng ms các mẫu của một yêu cầu** (độ trễ nếu chạy tuần tự), không phải thời gian chấm lại từ cache.
- Dòng "Trích dẫn A1 bị loại" trong báo cáo **không đáng tin** ở đây (đếm trên đầu ra đã verify). Xem `trace.jsonl`: mỗi dòng có `tho` (ket_qua trước verify) và `sau_verify` cho từng mẫu, và `cuoi` của kiến trúc. Đó là dữ liệu để đo đóng góp từng lớp.
- Độ lật giữa các lần (cột "Độ lật vế") chỉ có ở `k1x`.
- 102 ca × 3 mẫu chỉ đủ nói "chưa thấy sai" (0 lỗi trên n=285 vế cũng chỉ chặn trên ~1%), chưa đủ nói "hơn". Hai kiến trúc chênh vài vế thì ghi là chưa phân biệt được.

## Thêm một thử nghiệm

- **Recipe mới**: copy `recipes/ollama-mau.yaml`, điền `model` (đúng tag `ollama list`). Chưa điền thì run.py từ chối chạy.
- **Kiến trúc chỉ gộp mẫu**: thêm hàm `(S, req, j) -> kết quả` trong `archs.py`, đăng ký vào `ARCHS`, thêm test, thêm dòng ở sheet Kiến trúc và `matrix.md`.
- **Kiến trúc cần gọi model thêm** (critic, hai bước, tầng cloud): chưa cài. Chờ một lần gọi local thật chạy được (ép schema? `store=False`? thinking?) rồi mới viết, vì kết quả đổi cách viết `llm.py`.

## Trạng thái môi trường (27/11/2026)

Chưa kiểm được: Ollama chưa cài (`ollama` không có trong PATH; `OLLAMA_MODELS=E:\ollama-models` đã đặt, thư mục có thể chưa tồn tại). Chưa có recipe local nào chạy thật. Công thức trong Excel chưa được tính thử bằng LibreOffice (không có trên máy này); Excel tự tính khi mở.
