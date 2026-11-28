# Ma trận thử nghiệm

Trạng thái thử được đánh dấu trong sheet **Kiến trúc** của `ket-qua.xlsx`; file này ghi cơ sở và chỗ khác bài báo. Bằng chứng chi tiết: [../research/kien-truc-sinh-roi-loc.md](../research/kien-truc-sinh-roi-loc.md) (mục 1, 1b).

## Kiến trúc

| arch | research | Làm gì | Bài báo | Giống / khác bài báo | Code |
|---|---|---|---|---|---|
| k1 | K0 (recipe cloud), K1 (recipe local) | Một lần gọi + `verify` | Hiện trạng | — | có |
| k1x | K1 | Như k1, n lần, mỗi lần một mẫu → độ lật | Không có bài riêng | Đo phương sai mà Wang 2022 giả định (độ lật giữa các lần) | có |
| k2 | K2 | Một mẫu, bỏ `verify` | Gero 2023 (Prune), VERGE | Đo `verify` đóng góp bao nhiêu | có |
| k3 | K3 | `dat` chỉ khi mọi mẫu `dat` | Wang 2022 | Wang bỏ phiếu đa số trên đáp án đơn; ở đây là đồng thuận trên `ket_qua` từng vế (đồng thuận vì chỉ `dat` mới tính) | có |
| k3m | K3 | Đa số | Wang 2022 | Sát bài gốc hơn k3 | có |
| k4 | K4 | `dat` nếu bất kỳ mẫu `dat`, hợp trích dẫn | Gero 2023 (Omission) | Gero chạy prompt "tìm mục sót" riêng; ở đây chỉ dùng nhiều mẫu cùng prompt. Tăng recall, có thể tăng đạt sai | có |
| k5 | K5 | Critic cùng model, chỉ hạ `dat → chua_thay` | VERGE (judge LLM), Huang 2023 | Huang: tự sửa không có phản hồi ngoài thường không giúp; đây là giả thuyết cần kiểm | chưa |
| k6 | K6 | Critic khác model | MAD, tính dị biệt | Hai model phải nạp lần lượt vừa 6 GB | chưa |
| k7 | K7 | Local trước, `chua_thay` đẩy lên cloud | Trust or Escalate | Chỉ làm nếu mục tiêu là chi phí; nếu mục tiêu là riêng tư thì dữ liệu không được rời máy | chưa |
| k8 | K8 | Suy luận tự do rồi chuyển JSON | Tam 2024 | Kiểm trên A1 xem ép schema có làm giảm độ chính xác không | chưa |

## Thứ tự nên chạy

1. Một lần gọi local thật (1 ca) để biết Ollama có ép `json_schema` không, có nhận `store`, có bật "thinking" không. Điền kết quả vào ghi chú recipe.
2. `k1 k1x k2` trên 10 ca (`--limit 10`) để xem model có ra JSON hợp lệ, độ trễ, VRAM.
3. Chọn 2–3 model đạt bước 2, chạy `k1 k1x k2 k3 k3m k4` trên `data/eval/a1-kho.yaml`.
4. Chỉ model tốt nhất mới chạy đủ 102 ca × 3.
5. Chưa viết critic/k7/k8 cho tới khi bước 1 xong.

## Việc chưa chốt

- Model local: chưa chọn. Cần tra Ollama library / Hugging Face (lần tìm trước ra ít kết quả đáng tin về tiếng Việt).
- Mục tiêu local là **riêng tư** hay **chi phí**? Quyết định k7 có nên làm không.
- Có đánh giá trích rule (`src/trich_rule.py`) trên model local không? Hiện chỉ A1.
