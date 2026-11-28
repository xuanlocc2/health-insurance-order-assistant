# Kiến trúc "sinh rồi lọc" (generate-then-filter): bằng chứng, chỉ số, ma trận thử

*Soạn 26/11/2026 để chọn model local cho A1. Mọi nguồn dưới đây được tra qua tìm kiếm web (đọc tóm tắt/đoạn trích, **chưa đọc toàn văn**). Con số trích từ tóm tắt; trước khi đưa vào báo cáo chính thức phải mở bài gốc kiểm lại.*

> **Phạm vi:** kiến trúc này áp dụng cho **A1** (đọc phiếu khám khi đánh giá BHYT, chạy lúc bác sĩ chỉ định, có dữ liệu bệnh nhân), **không** áp dụng cho trích xuất rule (`src/trich_rule.py`, chạy offline trên văn bản pháp luật công khai, có người duyệt). Folder thử nghiệm: [../experiments/](../experiments/README.md).

## 1. Bằng chứng cho từng thành phần

| Thành phần của kiến trúc | Nghiên cứu | Điều rút ra cho bài này | Giới hạn |
|---|---|---|---|
| **Sinh nhiều, chọn bằng bộ kiểm** | [Cobbe 2021, Training Verifiers](https://arxiv.org/abs/2110.14168) | Verifier chọn trong nhiều bản sinh giúp model 6B vượt model 175B fine-tune trên GSM8K | Cần đủ dữ liệu huấn luyện verifier; sinh quá nhiều (~400) thì verifier bị "đánh lừa" và giảm |
| **Bỏ phiếu đồng thuận** | [Wang 2022, Self-Consistency](https://arxiv.org/abs/2203.11171) | Lấy mẫu nhiều rồi chọn đáp án nhất quán: +17,9% GSM8K, +3,9% ARC-c | Số trên bài toán suy luận/toán, chưa phải đọc hiểu y khoa tiếng Việt |
| **Chỉ dựa vào chính model tự sửa thì không đáng tin** | [Huang 2023, LLMs Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) | Tự sửa không có tín hiệu bên ngoài thường không tăng, có lúc giảm; debate chỉ hơn self-consistency chút ít | → critic cùng model dễ vô ích; cần tín hiệu ngoài (như `verify` bằng code) |
| **Tranh luận nhiều AI** | [Smit 2023, Should we be going MAD?](https://arxiv.org/abs/2311.17371); [Zhang 2025, Stop Overvaluing Multi-Agent Debate](https://arxiv.org/abs/2502.08788) | Debate không ổn định vượt CoT/self-consistency dù tốn thêm tính toán; **model khác nhau (heterogeneous)** giúp được | Máy 6 GB nạp được một model → khó có đa dạng thật |
| **Trích nguồn + tự kiểm trong IE lâm sàng** | [Gero 2023, Self-Verification Improves Few-Shot Clinical IE](https://arxiv.org/abs/2306.00024) | Cùng nhiệm vụ trích thông tin lâm sàng: tự kiểm (có trích đoạn nguồn) tăng F1 trung bình 0,056; bước "bổ sung" tăng recall nhưng giảm precision, bước "cắt" loại mục không có căn cứ | Tóm tắt không có bảng ablation đầy đủ |
| **Kiểm xác định + judge LLM hai lớp** | [VERGE 2026](https://arxiv.org/abs/2609.04366) (EviGen chỉ mượn được quy tắc khớp fuzzy, xem mục 1b) | VERGE dùng cùng mẫu thiết kế với A1: khớp chuỗi trước, rồi judge LLM hỏi "trích đoạn này có thật sự chứng minh không". Giống `a1.verify` + critic | Preprint |
| **Lỗi nằm ở khâu trích dẫn** | [Verifiable by Construction 2026](https://arxiv.org/html/2609.15964v2) | Bằng chứng thường đã nằm trong phần model đọc; lỗi chủ yếu là cách trích | Preprint |
| **Judge "không được nhận nhầm"** | [Merge-conflict judge 2026](https://arxiv.org/pdf/2607.27674) | Judge đạt precision 100% (không nhận nhầm) với recall 64,6%: phí của việc khắt khe là mất recall | Miền khác (code) |
| **Cascade nhỏ → lớn khi kém tự tin** | [Trust or Escalate, Jung 2024](https://arxiv.org/abs/2407.18370) | Judge nhỏ chuyển lên model mạnh khi độ tin cậy thấp, có đảm bảo mức đồng thuận | Cần calibration; hai prompt trên cùng một model không phải cascade; cascade cần lỗi bổ sung cho nhau ([System-1 survey](https://arxiv.org/pdf/2610.33775)) |
| **Ép JSON schema có thể hại suy luận** | [Tam 2024, Let Me Speak Freely?](https://arxiv.org/abs/2408.02442) | Định dạng càng chặt, suy luận càng giảm; JSON mode kém nhất trên nhiều tác vụ suy luận | Schema thử nghiệm rất đơn giản. A1 dùng strict schema → cần đo |

**Kết luận cho dự án (nhận định của người soạn, không phải của nguồn):**
- Phần có bằng chứng mạnh nhất: bộ kiểm xác định bằng code (đã có) và cấu trúc "chỉ `dat` mới được tính" (đúng hướng judge nghiêng về precision).
- Critic cùng model và debate: bằng chứng yếu → chỉ thêm nếu đo được lợi ích.
- Bỏ phiếu đồng thuận: bằng chứng khá mạnh, rẻ nhất để thử.
- Chưa tìm thấy nghiên cứu so sánh model local nhỏ với API trên **phiếu khám tiếng Việt**. Đây là khoảng trống, và bộ eval của nhóm là đóng góp mới. Gần nhất: [VM14K](https://arxiv.org/abs/2506.01305) (hỏi đáp y khoa tiếng Việt, GPT-4o dẫn đầu, vài model mở cỡ 12B cạnh tranh được ở một số mức) và [VietMed-MCQ](https://arxiv.org/abs/2601.03792) (model đa ngữ như Qwen2.5 hơn model chuyên tiếng Việt).

## 1b. Ba bài sát nhất (đã đọc trang bài gốc, bản HTML/tóm tắt, 26/11/2026)

**Gero 2023** ([arXiv 2306.00024](https://arxiv.org/abs/2306.00024)): cùng một LLM chạy chuỗi prompt: Extraction → Omission (tìm mục bị sót, lặp tối đa 5 lần với đầu vào dài) → Evidence (gắn mỗi mục với đoạn văn bản nguồn) → Prune (bỏ mục không có căn cứ). Model: GPT-3.5, ChatGPT, GPT-4. Bảng ablation: Omission tăng recall, giảm precision; Prune tăng precision; gộp lại F1 tăng (GPT-4 trích nhánh thử nghiệm 0,419→0,530; ICD-10 0,487→0,533; trung bình +0,056; "ICD-10" ở đây chỉ là một bộ đo của bài báo, KHÔNG phải việc dự án làm: dự án không chọn hay gợi ý mã ICD, mã ICD do bác sĩ nhập và A1 chỉ đọc). Hạn chế nêu: chuỗi nhiều lần gọi tốn kém, nhạy với prompt.

**VERGE 2026** ([arXiv 2609.04366](https://arxiv.org/abs/2609.04366)): trích triệu chứng ung thư đại trực tràng khởi phát sớm từ ghi chú lâm sàng, 4.033 cặp ghi chú-dấu hiệu có nhãn của một bác sĩ. Extractor (**Llama-3.1-8B**, greedy) → Verifier lớp 1 (khớp nguyên văn/chuẩn hóa/ROUGE-L/BERTScore, 4 mức STRONG–NONE) → Verifier lớp 2 (LLM judge trên toàn ghi chú) → Refiner chỉ chạy trên claim bị REFINE, mỗi sửa phải kèm trích dẫn, tối đa 5 vòng, chưa giải quyết xong chuyển người xem (1,5% claim). Kết quả bảng II: Extractor P 0,764 / R 0,705 / F1 0,733; VERGE P 0,849 / R 0,702 / F1 0,769. Tức **precision tăng, recall gần như giữ nguyên**. Hạn chế: một cơ sở, một người gán nhãn, chỉ 18 ca dương cho tiền sử gia đình.

**EviGen 2026** ([arXiv 2609.18852](https://arxiv.org/abs/2609.18852)): dự đoán nguy cơ (tử vong 1 năm MIMIC-IV, tự kỷ, ADHD) rồi sinh lý giải mà mỗi nhận định truy về đoạn trong hồ sơ. Bước trước sinh là chọn đoạn bằng truy vấn học được. Nhiệm vụ khác A1 nên **không phải khuôn mẫu**. Phần mượn được: quy tắc coi trích dẫn là có căn cứ khi `rapidfuzz.partial_ratio ≥ 90` sau chuẩn hóa NFKC, gộp khoảng trắng, chữ thường; trích có dấu "..." chấm từng đoạn và lấy điểm thấp nhất. Có một verifier Llama-3.1-8B tinh chỉnh QLoRA (AUROC bước 0,978), nhưng cần dữ liệu có nhãn. Khảo sát lâm sàng chỉ 7 sinh viên y, không đủ lực thống kê. *Phần số liệu và grounding của bài này lấy từ bản tóm tắt tự động, chưa đọc nguyên văn: kiểm lại Bảng 1, 2, 3, 15 trước khi trích.*

## 1c. Các bài thử trên bộ dữ liệu nào (đọc toàn văn PDF trong [papers/](papers/), 27/11/2026)

PDF của 12 bài nằm ở `research/papers/`. Bảng dưới lấy từ phần thiết lập thí nghiệm của từng bài. Ô ghi *(tóm tắt)* là từ bản HTML bị cắt, chưa đối chiếu nguyên văn.

| Bài | Bộ test | Cỡ | Mẫu / lần chạy | Model | Độ khó, phạm vi |
|---|---|---|---|---|---|
| Cobbe 2021 | GSM8K | 1K ca test (7,5K huấn luyện) | Baseline 1 mẫu T=0; verifier lấy **100 mẫu**, T=0,7; 3 lần chạy | GPT-3 6B và 175B | Toán tiểu học 2–8 bước, tiếng Anh |
| Wang 2022 | Toán (GSM8K, SVAMP, AQuA…), suy luận thường thức, ký hiệu | không nêu rõ cỡ từng bộ | **40 mẫu**/câu, trung bình **10 lần chạy**, T=0,5–0,7 | UL2 20B, GPT-3 175B, LaMDA 137B, PaLM 540B | Chỉ nhận bài có đáp án cố định; tiếng Anh |
| Huang 2023 | GSM8K 1.319, CommonsenseQA 1.221, HotpotQA 100 | GPT-3.5 chạy đủ; model khác lấy ngẫu nhiên 200 (HotpotQA 100) | Tối đa 2 vòng tự sửa; T=1 (GPT) hoặc T=0 | GPT-3.5, GPT-4, GPT-4-Turbo, Llama-2-70B | Suy luận chung, không y khoa |
| Smit 2023 | MedQA 1.273, PubMedQA 500, MMLU lâm sàng 123, CosmosQA 500, CIAR 50, GPQA 448, Chess | như bên | không thấy ghi số lần chạy | chủ yếu GPT-3.5 | Câu hỏi trắc nghiệm y khoa và suy luận |
| Zhang 2025 | 9 bộ: MMLU, MMLU-Pro, GSM8K, MATH, HumanEval, MBPP, ARC, CSQA, AGIEval | không đọc kỹ | T=1, top-p=1 | GPT-4o-mini, Llama-3.1 8B/70B, Claude-3.5-haiku | Kiến thức chung, toán, lập trình |
| **Gero 2023** | Trích tên nhánh thử nghiệm (100 tóm tắt EBM-NLP), trạng thái thuốc (105 đoạn CASI), mã ICD (250 MIMIC-III + 250 MIMIC-IV) | 100–250 ca/tác vụ | **3 seed**, T=0,1, few-shot; chấm F1 khớp chuỗi chính xác | GPT-3.5, ChatGPT, GPT-4 | Đoạn ngắn (382–1.620 ký tự) đến tóm tắt xuất viện dài (~1.400–5.200 từ); tiếng Anh |
| **VERGE 2026** | 1 bệnh viện (Parkland), 578 ghi chú của 326 bệnh nhân, **4.033 cặp ghi chú–dấu hiệu**, 17,4% dương | 4.033 cặp | greedy, **1 lần chạy**, 1 bác sĩ gán nhãn | Llama-3.1-8B | Ghi chú dài trung vị 383 token (tối đa 5.110); có mẫu ROS dễ gây phủ định sai; **tiền sử gia đình chỉ 18 ca dương** |
| EviGen 2026 *(tóm tắt)* | MIMIC-IV tử vong 1 năm (13.394 BN), tự kỷ (9.597), ADHD (9.756) | chia 8:1:1 | baseline trung bình 3 lần; verifier 10 rollout × 300 BN; 7 sinh viên y chấm | Llama-3.1 8B/70B, Qwen3-32B, GPT-4o-mini | Dự đoán nguy cơ trên hồ sơ dài, không phải đọc từng điều kiện |
| Verifiable by Construction 2026 *(tóm tắt)* | **222 câu hỏi do gpt-4o-mini sinh** từ 4 hướng dẫn AHA/ADA | 222 câu, 12 model | judge 3 lần lấy đa số; 2 người gán nhãn 70 ca (κ=0,853) | gpt-5.x, claude, deepseek, glm, kimi | Hỏi đáp trên hướng dẫn, dữ liệu tổng hợp |
| Merge-conflict 2026 | ConflictBench: 180 xung đột Java từ 180 dự án | judge kiểm trên n=292 ca có nhãn người | — | OpenAI/Gemini | Mã nguồn, không phải y khoa |
| Jung 2024 | Chatbot Arena, TL;DR, AlpacaEval, Auto-J | tập hiệu chỉnh 392–500 | 1.000 lần chia ngẫu nhiên hiệu chỉnh/test | Mistral-7B, GPT-3.5, GPT-4 | **Đánh giá cặp câu trả lời chat**, không phải trích xuất |
| Tam 2024 | GSM8K, Last Letter, Shuffled Objects (suy luận); DDXPlus (49 bệnh), Sports, MultiFin, NL Task 280 (phân loại) | DDXPlus lấy tập con | 9 tổ hợp prompt/nhiệm vụ | GPT-3.5, Claude-3-haiku, Gemini-1.5-flash, Llama-3-8B, Gemma-2-9B | Ép JSON **hại suy luận nhưng có thể giúp phân loại** |

**Điều rút ra:**
- Không bài nào thử trên văn bản tiếng Việt, và không bài nào có bước "trích dẫn nguyên văn + code kiểm lại" giống `a1.verify`.
- Gero và VERGE gần nhất về tác vụ. Gero dùng 100–250 ca × 3 seed (cùng cỡ với 102 ca × 3 của nhóm). VERGE có 4.033 cặp nhưng chỉ 1 lần chạy, 1 bệnh viện, 1 người gán nhãn.
- VERGE: baseline luật medspaCy+ConText đạt precision 0,846, gần bằng VERGE 0,849, nhưng recall thấp hơn (0,613 so với 0,702). Kiểm bằng code đã cho phần lớn precision. Lớp LLM judge cộng thêm chủ yếu ở recall.
- Tam 2024: ép schema hại tác vụ suy luận, nhưng DDXPlus (phân loại) lại được lợi. A1 là đọc và trích, gần phân loại hơn suy luận, nên K8 ít khẩn.
- Jung 2024 và Merge-conflict 2026 là bài về judge ở miền khác (chat, mã nguồn). Chúng chỉ cho ý tưởng "judge phải khắt khe, đo trước trên ca có nhãn", không chứng minh gì cho A1.
- Gero tự báo "F1 tăng trung bình 0,056", nhưng tôi tính trung bình chênh lệch 15 ô của Bảng 2 ra khoảng 0,035. Chưa đối chiếu được, **đừng trích 0,056 khi chưa mở lại bài**.

## 2. Chỉ số

Dùng bộ chỉ số có sẵn ở docs/12 mục 5 để so cùng 102 ca × 3 lần, thêm các chỉ số sau.

| Nhóm | Chỉ số | Ghi chú |
|---|---|---|
| An toàn (phải = 0) | dòng quá thuận lợi; vế AI đạt sai | Với 0 lỗi trên n=285 lượt dòng, cận trên 95% xấp xỉ 3/n ≈ **1%** (quy tắc ba). Không thể chứng minh "bằng 0" chỉ bằng 102 ca |
| Hữu ích | bỏ sót đạt; khớp `ket_qua` vế; khớp trạng thái dòng | |
| Chọn lọc (selective prediction) | **coverage** (tỉ lệ vế được tính `dat`) và **selective risk** (tỉ lệ sai trong số đó); Risk@Coverage; [AURC/AUGRC](https://arxiv.org/abs/2407.01032) | Đây là cách đúng để so "kiến trúc lọc" với "gọi thẳng": cùng coverage thì ai sai ít hơn, hoặc cùng mức sai thì ai bao phủ nhiều hơn |
| Đóng góp từng tầng | số vế bị `verify` loại; số vế bị critic hạ; trong đó bao nhiêu **đúng nhãn** (đã lọc đúng) và bao nhiêu sai (mất recall) | Cần đo kết quả **trước** và **sau** từng tầng, kiểm xem `eval/run_eval.py` có xuất được kết quả trước `verify` chưa |
| Ổn định | tỉ lệ đổi kết quả giữa các lần; phương sai giữa các lượt chạy | |
| Local | lỗi `a1_*`/JSON hỏng; đoạn trích bị loại/lượt; p50/p95 `engine.check`; token/giây; VRAM đỉnh | |
| Chi phí | USD/lượt (API) so thời gian GPU/lượt (local); số lượt gọi/lượt khám | |
| Thống kê | so cặp trên cùng ca (McNemar hoặc bootstrap), báo khoảng tin cậy, không chỉ chênh phần trăm | 102 ca chỉ phát hiện được chênh lệch lớn |

## 3. Ma trận thử

Biến thử: **kiến trúc × model**. Chạy sàng bằng `data/eval/a1-kho.yaml` trước, chỉ chạy đủ 102×3 cho ứng viên tốt.

| Mã | Kiến trúc | Mục đích |
|---|---|---|
| K0 | Gọi API thẳng (cấu hình hiện tại, gpt-6-luna, effort low) + `verify` | Mốc so sánh |
| K1 | Gọi local thẳng + `verify` | Mốc local |
| K2 | K1 không có `verify` (chỉ để đo) | Đo đóng góp của `verify` |
| K3 | K1 + bỏ phiếu 3 lần, cần đồng thuận | Thử giảm đạt sai |
| K4 | K1 + hợp trích dẫn của 3 lần, rồi `verify` | Thử tăng recall |
| K5 | K1 + critic cùng model | Kiểm chứng giả thuyết "critic cùng model vô ích" |
| K6 | K1 + critic khác model (nếu có hai model vừa VRAM, nạp lần lượt) | Kiểm chứng lợi ích của tính dị biệt |
| K7 | Local trước, `chua_thay` thì đẩy lên cloud (chỉ khi mục tiêu là chi phí) | Cân bằng chi phí/chất lượng |
| K8 | Biến thể định dạng: suy luận tự do rồi chuyển JSON (2 bước) so với strict schema | Kiểm tra phát hiện của Tam 2024 trên A1 |

Model: chọn 2–3 model local cỡ 7–9B (một đa ngữ, một thế hệ mới hơn, một bản tiếng Việt nếu có GGUF đáng tin) cộng mốc cloud. Tên cụ thể chốt sau khi đối chiếu thư viện Ollama/Hugging Face.

## 4. Điều chưa biết
- Chưa có số đo nào cho phiếu khám Nhi tiếng Việt với model local; mọi kỳ vọng ở mục 1 chưa kiểm chứng trên bài này.
- Các preprint 2026 chưa qua bình duyệt, cần đọc toàn văn trước khi trích.
