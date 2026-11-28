# Báo cáo: kiến trúc A1 đang thử, các bài báo đứng sau, và chúng khác nhau thế nào

*27/11/2026. Mô tả code hiện có trong `experiments/` và cơ sở khoa học trong [../research/kien-truc-sinh-roi-loc.md](../research/kien-truc-sinh-roi-loc.md).*

> **Hai lưu ý về độ tin cậy.**
> 1. Chưa có số liệu từ model thật. Mọi "hướng tác động dự kiến" dưới đây là giả thuyết cần đo.
> 2. Các bài báo được tra qua tìm kiếm web, mới đọc tóm tắt hoặc bản HTML, **chưa đọc toàn văn**. Các preprint 2026 (VERGE, EviGen, Verifiable by Construction, Merge-conflict judge) chưa qua bình duyệt. Con số nêu ở đây phải mở bài gốc kiểm lại trước khi đưa vào báo cáo chính thức.

## 1. Bài toán và chỗ kiến trúc áp dụng

A1 đọc phiếu khám (văn bản tự do của bác sĩ) và trả lời từng câu hỏi của rule, ví dụ "phiếu có ghi sốt ≥ 39 độ không?". Mỗi vế chỉ có hai kết quả:

- `dat`: phiếu **có ghi**, kèm trích dẫn nguyên văn.
- `chua_thay`: chưa thấy trong phiếu (chưa đủ dữ liệu, **không** có nghĩa là không được chi trả).

Code `a1.verify` kiểm lại: trích dẫn phải khớp nguyên văn trong phiếu, không cắt từ phủ định, không phải câu phủ nhận. Trích dẫn hỏng thì vế bị hạ về `chua_thay`. Engine chỉ tính các vế `dat`.

Các kiến trúc chỉ áp dụng cho **A1**. Chúng không đụng tới `src/trich_rule.py`, không chọn hay gợi ý mã ICD (ICD do bác sĩ nhập), không phán đoán lâm sàng.

**Hai chỉ số phải bằng 0, xét trước mọi chỉ số khác:**

| Chỉ số | Nghĩa | Vì sao nguy hiểm |
|---|---|---|
| Dòng quá thuận lợi | Dòng chỉ định được báo phù hợp mà đáng lẽ phải xem lại | Bác sĩ tin và bỏ qua, có thể bị xuất toán |
| Vế AI đạt sai | AI báo `dat` mà nhãn nói là chưa có | Là nguồn gốc của dòng quá thuận lợi |

Lỗi theo hướng `dat` nhầm nặng hơn lỗi theo hướng `chua_thay` nhầm (bác sĩ chỉ phải xem lại thêm một vế). Vì vậy các bài báo nghiêng về **precision** (không nhận nhầm) đặc biệt đáng chú ý.

## 2. Logic chung

```
phiếu khám ──an_danh──▶ gọi model N lần (N mẫu, cache) ──▶ verify từng mẫu ──▶ KIẾN TRÚC (hàm thuần) ──▶ kết quả cùng dạng verify
                                                                                                         │
                                                                              engine + chỉ số eval/run_eval.py ◀┘
```

- **Recipe** (YAML) quyết định *gọi model thế nào*: máy chủ, model, quant, temperature, seed, kiểu ép JSON, prompt. Đổi bất kỳ thứ gì trong số đó là recipe mới (hash khác).
- **Mẫu** = một lần gọi model cho một yêu cầu. Sinh N mẫu **một lần** cho mỗi (recipe, yêu cầu) và lưu cache. Mẫu lỗi (timeout, mạng) được giữ trong bộ nhớ của lần chạy để mọi kiến trúc thấy cùng tập mẫu, nhưng không ghi xuống đĩa, nên lần chạy sau gọi lại.
- **Kiến trúc** = hàm thuần `(các mẫu đã verify) → kết quả`. Không gọi model, nên chấm thêm một kiến trúc không tốn thêm lượt gọi, và so sánh giữa các kiến trúc trong cùng recipe là so trên **cùng dữ liệu**.
- Mẫu số 0 là mẫu của k1, nên k1 và k3/k4 so với nhau công bằng.
- **Bất biến an toàn:** gộp mẫu chỉ dùng trích dẫn đã qua `verify` của từng mẫu, không bao giờ thêm trích dẫn mới. Một vế mà không mẫu nào có trích dẫn hợp lệ thì không thể thành `dat`.

Các kiến trúc k1–k4 chỉ khác nhau ở một điểm: quy tắc gộp N mẫu thành một câu trả lời. K5–K8 khác về chất: cần gọi model thêm.

**Tên gọi:** tài liệu research dùng K0–K8 (K0 = cloud, K1 = local). Trong code và Excel dùng k1–k8 viết thường; "K0" tương ứng k1 chạy với recipe cloud.

## 3. Tám kiến trúc: mô tả, khác biệt, bài báo liên quan

| | Quy tắc | Gọi model | Code | Bài báo liên quan |
|---|---|---|---|---|
| **k1** | Lấy mẫu 0, qua `verify` | 1 | Có | Không có bài riêng (mốc) |
| **k1x** | Lần lặp j lấy mẫu j | 1 mỗi lần | Có | Không có bài riêng (công cụ đo) |
| **k2** | Mẫu 0, bỏ `verify` | 1 | Có | Gero 2023 (Prune), VERGE (lớp 1) |
| **k3** | `dat` khi **mọi** mẫu `dat` | N | Có | Wang 2022, Cobbe 2021; Merge-conflict judge |
| **k3m** | `dat` khi **đa số** mẫu `dat` | N | Có | Wang 2022 |
| **k4** | `dat` khi **bất kỳ** mẫu `dat`, hợp trích dẫn | N | Có | Gero 2023 (Omission) |
| **k5** | Critic cùng model, chỉ được hạ `dat → chua_thay` | N+1 | **Chưa** | VERGE (lớp 2), Huang 2023 |
| **k6** | Critic khác model | N+1 | **Chưa** | Smit 2023, Zhang 2025 |
| **k7** | Local trước, `chua_thay` đẩy lên cloud | 1 + (cloud) | **Chưa** | Jung 2024 |
| **k8** | Suy luận tự do rồi chuyển JSON | 2 | **Chưa** | Tam 2024 |

### k1: mốc
Một mẫu đi qua `verify`. Là hiện trạng của hệ thống. Mọi kiến trúc khác phải thắng k1 mới đáng dùng. Chạy với recipe cloud thì là mốc cloud, với recipe local thì là mốc local.

Không có bài báo nào "là" k1. Tuy vậy `verify` bằng code nằm trên hướng được ủng hộ: *Verifiable by Construction 2026* cho rằng lỗi chủ yếu nằm ở khâu trích dẫn, không phải ở chỗ model không thấy bằng chứng, và *VERGE* dùng khớp chuỗi xác định làm lớp kiểm đầu tiên.

### k1x: đo độ lật
Giống k1 nhưng lần chạy thứ j dùng mẫu j. Chạy N lần trên cùng ca để đo bao nhiêu vế đổi kết quả giữa các lần. **Không đổi đầu ra, chỉ là phép đo.**

Không có bài báo nào quy định k1x. Nó đo đại lượng mà Wang 2022 *giả định* (các mẫu khác nhau thì mới có gì để bỏ phiếu): độ lật bằng 0 thì k3/k4 không có ích gì; độ lật cao thì k3/k4 có chỗ để cải thiện nhưng k1 không đáng tin. (Bảng `matrix.md` cũ ghi Huang 2023 ở dòng này là chưa chính xác; đã sửa.)

### k2: bỏ `verify`
Lấy mẫu 0 nhưng bỏ bước kiểm trích dẫn (chỉ chuẩn hóa dạng, bỏ vế lạ). Chỉ để **đo `verify` đóng góp bao nhiêu**: so k1 với k2 trên số "vế AI đạt sai". Nếu `verify` không chặn được gì thì các kiến trúc gộp mẫu cũng không cần dựa vào nó.

Liên hệ bài báo: bước Prune của Gero 2023 (bỏ mục không có căn cứ) và lớp 1 của VERGE đều là phiên bản của `verify`. Gero có bảng ablation cho thấy Prune tăng precision. k2 làm ablation tương tự trên A1.

### k3: đồng thuận (mọi mẫu phải `dat`)
Chỉ nói `dat` khi tất cả N mẫu đều nói `dat`. Số liệu dạng số chỉ giữ khi mọi mẫu báo cùng giá trị.

Hướng dự kiến: **giảm "đạt sai"** (một mẫu không đồng ý là đủ để hạ), **tăng bỏ sót `dat`**. Đây là lựa chọn nghiêng về precision, đúng hướng mà dự án cần. Liên hệ: *Wang 2022* (đồng thuận giữa nhiều mẫu), *Merge-conflict judge 2026* (judge precision 100%, recall 64,6%: khắt khe thì mất recall), và *Cobbe 2021* (chọn bằng bộ kiểm trong nhiều bản sinh).

### k3m: đa số
Như k3 nhưng cần ≥ N//2+1 mẫu `dat`. Nằm giữa k1 và k3: ít khắt khe hơn k3, vẫn có tác dụng lọc. **Sát Wang 2022 hơn k3** vì là bỏ phiếu đa số đúng nghĩa. Khác Wang ở chỗ bỏ phiếu theo từng vế và chỉ `dat` mới được tính.

### k4: hợp (bất kỳ mẫu nào `dat`)
Nói `dat` nếu có ít nhất một mẫu `dat`, trích dẫn là hợp các đoạn đã qua `verify`. Hướng dự kiến: **tăng thu hồi `dat`, dễ tăng "đạt sai"**; do đó phải theo dõi sát hai chỉ số an toàn. Cũng là kiến trúc **ngược hướng với nhu cầu an toàn** của dự án; giá trị chủ yếu là biết nó thu hồi thêm được bao nhiêu và đánh đổi cái gì.

Liên hệ: bước Omission của *Gero 2023* (tìm mục bị sót, tăng recall, giảm precision). Khác bài gốc: Gero chạy một prompt "tìm mục sót" riêng; k4 chỉ dùng nhiều mẫu cùng prompt, nên là xấp xỉ, không phải tái hiện. Một lưu ý theo *Cobbe 2021*: sinh quá nhiều bản thì bộ kiểm bị đánh lừa. Với k4, N càng lớn càng dễ có một mẫu nhầm lọt qua `verify` (nhận định của người soạn, chưa kiểm).

### k5: critic cùng model (chưa code)
Sau khi có kết quả, gọi cùng model một lần nữa hỏi "trích đoạn này có thật sự chứng minh vế này không", chỉ được hạ `dat → chua_thay`, và **code phải ép** điều đó chứ không dựa vào prompt. Liên hệ: lớp judge LLM thứ hai của *VERGE*; nhưng *Huang 2023* cảnh báo tự sửa không có tín hiệu ngoài thường vô ích. K5 là phép thử giả thuyết đó trên A1. Điểm khác Huang: ở đây có tín hiệu ngoài (`verify` bằng code), và critic chỉ có quyền hạ, không có quyền nâng.

### k6: critic khác model (chưa code)
Như k5 nhưng critic là model khác. Ý: hai model sai ở chỗ khác nhau. Liên hệ: *Smit 2023* và *Zhang 2025* cho thấy debate nhiều agent không ổn định vượt self-consistency, nhưng **model khác nhau (heterogeneous)** giúp được. Giới hạn phần cứng: máy 6 GB VRAM chỉ nạp một model một lúc, nên hai model phải nạp lần lượt.

### k7: cascade local → cloud (chưa code)
Local trả lời trước; vế local nói `chua_thay` (kém tự tin) thì đẩy lên model cloud mạnh hơn. Liên hệ: *Jung 2024, Trust or Escalate*. Điều kiện: chỉ nên làm nếu mục tiêu local là **chi phí**; nếu mục tiêu là **riêng tư** thì dữ liệu không được rời máy và k7 không dùng được.

### k8: tách suy luận khỏi định dạng (chưa code)
Hai bước: để model suy luận tự do, rồi chuyển kết quả sang JSON. So với ép schema chặt (strict `json_schema`) ngay từ đầu. Liên hệ: *Tam 2024* thấy định dạng càng chặt thì suy luận càng giảm. A1 đang dùng strict schema, nên đáng đo xem có đang mất độ chính xác vì vậy không.

## 4. Các bài báo: nội dung và ý nghĩa cụ thể

| Bài | Nội dung | Kết quả chính (theo tóm tắt) | Ý nghĩa cho dự án | Giới hạn | Kiến trúc |
|---|---|---|---|---|---|
| **Cobbe 2021**, *Training Verifiers* ([arXiv 2110.14168](https://arxiv.org/abs/2110.14168)) | Sinh nhiều lời giải, một bộ kiểm (verifier) chọn lời giải đúng, trên bài toán GSM8K | Model 6B có verifier vượt model 175B fine-tune | Là nền của ý "sinh nhiều, chọn bằng bộ kiểm". `a1.verify` đóng vai bộ kiểm, nhưng bằng code chứ không học | Cần dữ liệu huấn luyện verifier; sinh quá nhiều (~400) thì verifier bị đánh lừa | k3, k4 |
| **Wang 2022**, *Self-Consistency* ([2203.11171](https://arxiv.org/abs/2203.11171)) | Lấy mẫu nhiều đường suy luận, chọn đáp án nhất quán nhất | +17,9% GSM8K, +3,9% ARC-c | Cơ sở trực tiếp của bỏ phiếu k3/k3m. Rẻ nhất để thử, không cần model phụ | Đo trên suy luận/toán, chưa phải đọc hiểu y khoa tiếng Việt; bỏ phiếu trên một đáp án đơn, còn đây trên từng vế | k3, k3m, k1x |
| **Huang 2023**, *LLMs Cannot Self-Correct Reasoning Yet* ([2310.01798](https://arxiv.org/abs/2310.01798)) | Kiểm xem model tự sửa không có phản hồi ngoài có tốt hơn không | Thường không tăng, có lúc giảm; debate chỉ hơn self-consistency chút ít | Cảnh báo: critic cùng model (k5) có thể vô ích. Là lý do cần tín hiệu ngoài như `verify` | Nghiên cứu suy luận, không phải trích dẫn có kiểm chứng | k5 |
| **Smit 2023**, *Should we be going MAD?* ([2311.17371](https://arxiv.org/abs/2311.17371)); **Zhang 2025**, *Stop Overvaluing Multi-Agent Debate* ([2502.08788](https://arxiv.org/abs/2502.08788)) | Đánh giá tranh luận nhiều AI so với CoT và self-consistency | Debate không ổn định vượt hai phương pháp kia dù tốn thêm; model khác nhau giúp được | Không nên đầu tư debate; nếu thử critic thì dùng model khác (k6) | Máy 6 GB nạp một model một lúc nên khó có đa dạng thật | k6 |
| **Gero 2023**, *Self-Verification Improves Few-Shot Clinical IE* ([2306.00024](https://arxiv.org/abs/2306.00024)) | Cùng một LLM chạy chuỗi: Extraction → Omission (tìm mục sót) → Evidence (gắn đoạn nguồn) → Prune (bỏ mục không căn cứ). Dùng GPT-3.5, ChatGPT, GPT-4 | Omission tăng recall, giảm precision; Prune tăng precision; gộp lại F1 trung bình +0,056 | Gần nhất với bài toán "trích dẫn nguồn trong văn bản lâm sàng". Là gốc của k4 (Omission) và của ý nghĩa `verify`/k2 (Prune) | Chuỗi nhiều lần gọi tốn kém, nhạy với prompt. "ICD-10" trong bài chỉ là một bộ đo, không phải việc dự án làm | k2, k4 |
| **VERGE 2026** ([2609.04366](https://arxiv.org/abs/2609.04366)) | Trích triệu chứng ung thư đại trực tràng khởi phát sớm từ ghi chú lâm sàng: Extractor (Llama-3.1-8B) → Verifier lớp 1 (khớp chuỗi, 4 mức STRONG–NONE) → Verifier lớp 2 (LLM judge) → Refiner (chỉ sửa claim bị REFINE, kèm trích dẫn) | P 0,764 → 0,849; R 0,705 → 0,702; F1 0,733 → 0,769: **precision tăng, recall gần như giữ** | Cùng mẫu thiết kế với A1: khớp chuỗi rồi judge LLM. Dùng model 8B chạy local nên sát phần cứng của dự án | Preprint; một cơ sở, một người gán nhãn; chỉ 18 ca dương cho tiền sử gia đình | k2, k5 |
| **EviGen 2026** ([2609.18852](https://arxiv.org/abs/2609.18852)) | Dự đoán nguy cơ rồi sinh lý giải, mỗi nhận định truy về đoạn trong hồ sơ | Verifier Llama-3.1-8B QLoRA (AUROC bước 0,978) | **Không phải khuôn mẫu**, nhiệm vụ khác A1. Chỉ mượn được quy tắc coi trích dẫn có căn cứ khi `rapidfuzz.partial_ratio ≥ 90` sau chuẩn hóa | Số liệu lấy từ tóm tắt tự động, chưa đọc nguyên văn; khảo sát lâm sàng chỉ 7 sinh viên y; verifier cần dữ liệu có nhãn | Chưa dùng (gợi ý cải tiến `verify`) |
| **Verifiable by Construction 2026** ([2609.15964](https://arxiv.org/html/2609.15964v2)) | Chỉ có kết luận về nguồn lỗi trong research (chưa ghi rõ bài làm thế nào) | Bằng chứng thường đã nằm trong phần model đọc; lỗi chủ yếu ở cách trích | Củng cố việc đặt trọng tâm vào bộ kiểm trích dẫn bằng code (`verify`) | Preprint | k1, k2 |
| **Merge-conflict judge 2026** ([2607.27674](https://arxiv.org/pdf/2607.27674)) | Judge cho bài toán trộn mã, ưu tiên không nhận nhầm | Precision 100%, recall 64,6% | Cho thấy cái giá của việc khắt khe là mất recall; đúng hướng cấu trúc "chỉ `dat` mới được tính" | Miền khác (code) | k3, k5 |
| **Jung 2024**, *Trust or Escalate* ([2407.18370](https://arxiv.org/abs/2407.18370)) | Judge nhỏ chuyển lên model mạnh khi độ tin cậy thấp | Có đảm bảo mức đồng thuận với người | Cơ sở của cascade k7 | Cần calibration; hai prompt trên cùng một model không phải cascade; cascade cần lỗi bổ sung cho nhau | k7 |
| **Tam 2024**, *Let Me Speak Freely?* ([2408.02442](https://arxiv.org/abs/2408.02442)) | Đo ảnh hưởng của định dạng đầu ra bị ép lên khả năng suy luận | Định dạng càng chặt, suy luận càng giảm; JSON mode kém nhất trên nhiều tác vụ suy luận | Nghi vấn trực tiếp về `strict json_schema` của A1 | Schema trong bài rất đơn giản; A1 dùng strict schema nên cần đo thật | k8 |

### Chỗ khoảng trống
Chưa tìm thấy nghiên cứu nào so sánh model local nhỏ với API trên **phiếu khám tiếng Việt**. Bài gần nhất là VM14K (hỏi đáp y khoa tiếng Việt) và VietMed-MCQ, cả hai khác dạng bài. Bộ eval của nhóm là chỗ thiếu này; đồng thời mọi kỳ vọng ở trên chưa kiểm chứng trên bài toán này.

## 5. Ma trận kiến trúc × bài báo

| | Cobbe | Wang | Huang | Smit/Zhang | Gero | VERGE | Verifiable | Merge judge | Jung | Tam |
|---|---|---|---|---|---|---|---|---|---|---|
| k1 | | | | | | ◦ | ● | | | |
| k1x | | ◦ | | | | | | | | |
| k2 | | | | | ● | ● | | | | |
| k3 | ◦ | ● | | | | | | ◦ | | |
| k3m | | ● | | | | | | | | |
| k4 | ◦ | | | | ● | | | | | |
| k5 | | | ● | | | ● | | ◦ | | |
| k6 | | | | ● | | | | | | |
| k7 | | | | | | | | | ● | |
| k8 | | | | | | | | | | ● |

● = bài là cơ sở trực tiếp của kiến trúc; ◦ = liên quan gián tiếp (cùng ý hoặc cảnh báo).

## 6. Chi phí

Cả recipe tốn N lượt gọi cho mỗi yêu cầu, một lần, dù chạy bao nhiêu kiến trúc đã code.

| | k1 / k1x / k2 | k3 / k3m / k4 |
|---|---|---|
| Lượt gọi khi triển khai thật | 1 | **N** |
| Độ trễ (gọi tuần tự) | 1 mẫu | **N mẫu** |

Khi triển khai thật, k3/k3m/k4 đắt gấp N lần k1. Đó là cái giá phải so với mức giảm lỗi. Runner hiện gọi tuần tự; gọi song song chưa làm.

Điều kiện để k3/k4 có nghĩa: **temperature > 0**. Nếu N mẫu giống hệt nhau thì bỏ phiếu và hợp không đổi gì (run.py cảnh báo khi n>1 mà temperature trống hoặc 0).

## 7. Ví dụ một vế, ba mẫu (đã qua `verify`)

| Mẫu | Kết quả | Trích dẫn |
|---|---|---|
| 1 | `dat` | "sốt 39" |
| 2 | `chua_thay` | — |
| 3 | `dat` | "ho", thêm "sốt 39" |

| Kiến trúc | Kết quả vế | Giải thích |
|---|---|---|
| k1 | `dat` | Chỉ nhìn mẫu 1 |
| k3 | `chua_thay` | Mẫu 2 không đồng ý |
| k3m | `dat` | 2/3 mẫu `dat` |
| k4 | `dat`, trích dẫn "sốt 39", "ho" | Hợp trích dẫn không trùng của các mẫu `dat` |

Lỗi gọi: một mẫu lỗi tự thành `chua_thay` nên bỏ phiếu vẫn an toàn; kết quả chỉ báo lỗi khi **mọi** mẫu đều lỗi.

## 8. Cách đọc kết quả

1. Mở sheet **Thử nghiệm** trong `ket-qua.xlsx`; cột L "Qua cổng an toàn" phải là **Đạt** trước. Không qua cổng thì không dùng, dù độ khớp cao.
2. So k1 với k3/k3m/k4 **trong cùng recipe và cùng bộ ca**.
3. So k1 với k2 để biết `verify` có chặn được lỗi không (`trace.jsonl` ghi từng mẫu trước và sau `verify`).
4. Độ lật (chỉ k1x) cho biết model có ổn định giữa các lần.
5. Chênh vài vế giữa hai kiến trúc thì ghi là **chưa phân biệt được**. 102 ca × 3 mẫu chỉ đủ nói "chưa thấy sai" (0 lỗi trên n=285 vế cũng chỉ chặn trên ~1%), không đủ nói "hơn".

## 9. Trạng thái và việc chưa chốt

- Đã có: code k1–k4, k1x, k2; 10 test của `experiments/` qua; chạy thử luồng đầy đủ bằng model giả.
- **Chưa có:** lần chạy nào trên model thật; Ollama chưa cài; chưa chọn model local; công thức Excel chưa được tính thử (không có LibreOffice).
- K5–K8 chưa viết: cần một lần gọi local thật (ép `json_schema`, `store`, thinking) trước, vì kết quả đó đổi cách viết `llm.py`.
- Mục tiêu dùng model local là **riêng tư** hay **chi phí**? Quyết định k7 có đáng làm không.
- Có đánh giá cả trích rule trên model local không? Hiện chỉ A1.
