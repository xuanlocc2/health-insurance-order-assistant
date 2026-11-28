# Luồng AI đọc phiếu khám (A1): kỹ thuật đang dùng, mức an toàn đã đạt, hướng đi khi tự host model lớn

*27/11/2026. Đọc kèm: bản đồ luồng [docs/12-luong-xu-ly.md](../docs/12-luong-xu-ly.md), chi tiết tám kiến trúc thử k1–k8 [experiments/bao-cao-kien-truc.md](../experiments/bao-cao-kien-truc.md), bằng chứng từ bài báo [kien-truc-sinh-roi-loc.md](kien-truc-sinh-roi-loc.md), bối cảnh Trung Quốc [bao-cao-tong-hop-2026-11-27.md](bao-cao-tong-hop-2026-11-27.md).*

## 0. "Không được có ca rủi ro" nghĩa là gì trong hệ thống này

Có hai chỉ số dễ bị gọi chung là "recall". Chúng đi ngược chiều nhau:

| | Ý nghĩa | Chỉ số trong eval | Ảnh hưởng | Mục tiêu |
|---|---|---|---|---|
| **An toàn** | Mọi dòng thực sự thiếu căn cứ đều bị báo "Cần xem lại", không dòng nào được báo tốt hơn nhãn | **Dòng quá thuận lợi** và **vế AI đạt sai** | Rủi ro xuất toán, sai lệch cho bác sĩ | **Phải bằng 0** |
| **Độ phủ của AI** | Phiếu có ghi căn cứ thì AI tìm ra | **Bỏ sót đạt** | Bác sĩ phải tự xem lại nhiều hơn (tải công việc) | Càng thấp càng tốt, nhưng **không được đổi lấy an toàn** |

Tài liệu này hiểu "recall 1/1" theo nghĩa thứ nhất: không bỏ lọt dòng rủi ro nào. Về kỹ thuật, nghĩa thứ nhất tương đương với precision của câu trả lời `dat` của AI. Hệ quả: các kỹ thuật làm AI "đạt" nhiều hơn, như gộp nhiều mẫu (k4), giúp độ phủ nhưng **đi ngược** an toàn.

**Nguyên tắc thiết kế:** an toàn đến từ **cấu trúc luồng**, không đến từ việc model thông minh. Model chỉ được phép đưa ra một loại thông tin, là "phiếu có ghi, đây là đoạn trích". Mọi thứ khác (không chắc, không thấy, lỗi, hết giờ) đều đổ về "chưa đủ dữ liệu", tức là bác sĩ xem lại.

## 1. Luồng đang chạy (k1)

1. **Rule** (không đọc phiếu): thẻ → danh mục → trùng/tần suất → điều kiện. Số liệu được so sánh bằng code.
2. Những vế điều kiện chỉ có trong lời bác sĩ ghi được gom thành câu hỏi cho AI.
3. **Ẩn danh** phiếu → **một lượt gọi** cho mỗi lượt khám, với strict JSON schema và `store=False`. AI trả `dat` hoặc `chua_thay` cho từng vế, kèm trích dẫn nguyên văn.
4. **`a1.verify` (code)** kiểm từng trích dẫn. Trích dẫn không qua thì vế đó về `chua_thay`.
5. **Gộp**:
   - Nhánh chỉ có rule thì ra **Phù hợp**.
   - Nhánh có vế AI `dat` đã kiểm thì ra **Đủ căn cứ · bác sĩ xác nhận**.
   - Còn lại là **Cần xem lại**.
   - **"Không được chi trả" chỉ đến từ lỗi dữ liệu nhập**, AI không bao giờ sinh ra trạng thái này.

AI không bao giờ tạo ra "Phù hợp" hay "Không được chi trả". Kết luận mạnh nhất AI dẫn tới được là "Đủ căn cứ · bác sĩ xác nhận". Xem thêm mục 4.2 về ô BHYT được tích sẵn.

Số đo cũng theo cùng nguyên tắc. Nếu ô sinh hiệu trống, A1 trích số từ phiếu và code so ngưỡng. Số A1 trích mà **đạt ngưỡng** thì nhánh đó là "Đủ căn cứ" (không phải "Phù hợp"). Số A1 trích mà **không đạt ngưỡng** thì bị hạ thành *chưa đủ dữ liệu* ([src/engine.py:273](../src/engine.py#L273), spec mục 6), không thành "Không được chi trả".

## 2. Kỹ thuật đang dùng và nguồn gốc

Luồng đang chạy **chỉ là k1** (một lượt gọi + `verify`). Các kỹ thuật lấy nhiều mẫu (k3 đồng thuận theo Wang 2022, k4 hợp theo bước Omission của Gero 2023) **mới nằm ở lớp thử nghiệm**, chưa vào sản phẩm.

**Thứ tự thời gian:** luồng đang chạy được dựng và chỉnh từ 14 đến 20/11, dựa trên nguyên tắc dự án và các vòng eval. Phần tra bài báo làm sau, vào 26–27/11, để chọn model local. Vì vậy luồng hiện tại **không lấy trực tiếp kỹ thuật nào từ các bài báo này**. Các bài báo chỉ xác nhận sau rằng thiết kế đi đúng hướng. Phần thực sự xuất phát từ bài báo là lớp thử nghiệm k1–k8 ([experiments/](../experiments/README.md)).

| # | Kỹ thuật | Ở đâu | Nguồn gốc / bằng chứng ủng hộ (bài báo đọc sau) | Chặn loại lỗi nào |
|---|---|---|---|---|
| 1 | Rule đi trước, AI chỉ đọc phần rule không đọc được | `src/engine.py` pha 1 | VERGE 2026: baseline rule đạt precision 0,846, gần bằng pipeline LLM 0,849. Bảo hiểm Trung Quốc: cảnh báo lúc kê chỉ định chạy bằng rule trên trường có cấu trúc | Giữ phần quyết định chắc chắn ở code |
| 2 | Câu hỏi hỏi "bác sĩ đã ghi chưa", không hỏi đánh giá lâm sàng | `data/rules/dieu-kien.yaml`, quy tắc 8 và 12 trong prompt | Nguyên tắc dự án | AI tự suy bệnh từ triệu chứng |
| 3 | Bất đối xứng: chỉ `dat` kèm trích dẫn mới được tính; "không" thành *chưa đủ dữ liệu* | engine pha 2 | Ý tưởng từ Merge-conflict judge 2026 (judge ưu tiên precision) và Jung 2024 (không chắc thì chuyển người). Cả hai ở miền khác, chỉ là ý tưởng | AI kết luận thay bác sĩ |
| 4 | Bắt buộc trích dẫn nguyên văn, trọn mệnh đề, giữ từ phủ định và chủ thể | schema, quy tắc 5–6 trong prompt | Gero 2023 (bước Evidence) | Trích lệch ngữ cảnh |
| 5 | **Code kiểm trích dẫn**: khớp nguyên văn sau chuẩn hóa, không cắt giữa từ hay số; từ phủ định cùng mệnh đề nằm ngoài đoạn trích; cụm phủ nhận nằm trong đoạn trích | `a1.verify` | Nguyên tắc dự án. Ủng hộ: Gero 2023 cũng có bước Prune, nhưng do chính LLM làm; ở đây làm bằng code. VERGE lớp 1. Huang 2023: tín hiệu kiểm phải đến từ ngoài model | Trích bịa, trích cắt mất "không", trích câu phủ nhận |
| 6 | Strict JSON schema, enum cho khóa vế và `ket_qua` | `_schema` | Tam 2024: ép schema hại tác vụ suy luận nhưng không hại tác vụ gần phân loại | Trả lời sai định dạng, vế lạ |
| 7 | **Hỏng thì đóng (fail-closed)**: lỗi mạng, hết giờ, từ chối, JSON hỏng, bị cắt độ dài đều thành `chua_thay`; vế trả hai lần mâu thuẫn thành `chua_thay`; vế thiếu được điền `chua_thay` | `_goi`, `_fail`, `verify` | Nguyên tắc dự án | Lỗi kỹ thuật biến thành "đạt" |
| 8 | Phiếu khám đặt **cuối** tin nhắn, không có dấu đóng, coi là dữ liệu | `_user_msg`, quy tắc 1 | Vòng eval (KHO-40/41, chèn lệnh vào phiếu) | Chèn lệnh vào phiếu (prompt injection) |
| 9 | Cách đọc chung: mức chắc chắn, thời điểm (lần khám này), mức cụ thể (cơ quan) | quy tắc 13–15 | Vòng eval 16/11: đạt sai 15 → 3 | Lấy chẩn đoán lần trước; chữ chung chung |
| 10 | Siết câu hỏi từng vế | YAML | Vòng eval: đạt sai 65 → 27 → 15 → 3 → 0 qua 5 vòng | Hiểu một vế quá rộng |
| 11 | Loại trích dẫn có cụm phủ nhận bên trong ("Chưa rõ ổ nhiễm trùng.") | `_PHU_NHAN` | Lỗi ca CRP-07, eval 20/11 | Trích chính câu nói "không có" |
| 12 | Số liệu: token số trọn vẹn, đơn lẻ, trong khoảng hợp lệ; hai giá trị khác nhau thì bỏ trống; so ngưỡng bằng code | `_co_so`, `_in_range` | Nguyên tắc dự án | Số khoảng ("38-39"), số kể lại, đọc nhầm số |
| 13 | Ẩn danh + `store=False` | `src/an_danh.py` | Nguyên tắc dữ liệu | Lộ thông tin bệnh nhân ra ngoài |
| 14 | Nhớ câu trả lời theo (phiếu, câu hỏi) | `src/luu_tru.py` | Chi phí | Cùng phiếu bấm lại cho kết quả khác (suy luận) |

Mức giảm lỗi đến từ **vòng eval** (mục 9–11) và nguyên tắc dự án. Bài báo cho thấy khung (mục 1, 3–6) khớp với những gì nghiên cứu khác đã thấy.

## 3. Đã đạt đến đâu (từ docs/12 mục 5, 102 ca × 3 lần)

| Lượt | Dòng quá thuận lợi | Vế AI đạt sai | Bỏ sót đạt |
|---|---|---|---|
| 19/11 (cấu hình đang host) | **0** | **0** | 6 |
| 20/11, thêm ẩn danh | 1 (CRP-07, 1/3 lần) | 1 | 8 |
| 20/11, thêm kiểm phủ nhận | 1 (A1-01 "Vết tiêm sưng nhẹ", 1/3 lần) | 1 | 7 |

**Nói thẳng:**
- **Cổng an toàn chưa đạt ổn định.** Ba lượt gần nhất cho khoảng 0–1 dòng quá thuận lợi mỗi lượt.
- **0 lỗi trên bộ eval không phải bảo đảm trên dữ liệu thật.**
  - Báo cáo eval có 285 lượt dòng mỗi lượt, nhưng đó là **95 dòng có nhãn × 3 lần chạy**.
  - Theo quy tắc "3/n", 0 lỗi trên 95 dòng khác nhau chỉ cho cận trên cỡ 3% (độ tin cậy 95%).
  - Ba lần chạy lặp lại cùng ca nên **không được nhân lên** thành n = 285.
  - Nếu chỉ tính các dòng thực sự có rủi ro (ít hơn 95) thì cận còn rộng hơn.
- Nhãn do nhóm viết, bác sĩ chưa duyệt. Bộ ca chỉ thuộc khoa Nhi.

## 4. Rủi ro còn lại nằm ở đâu

### 4.1. Code kiểm được gì, phần nào chỉ dựa vào prompt

| Loại lỗi | Code chặn? |
|---|---|
| Trích dẫn không có thật, bị sửa, cắt giữa từ hay số | **Có** |
| Từ phủ định cùng mệnh đề nằm ngoài đoạn trích ("phổi **không** ran" mà chỉ trích "ran") | **Có** |
| Câu phủ nhận nằm trong đoạn trích ("Chưa rõ ổ...") | **Có** (danh sách cụm cố định) |
| Phủ định kéo qua dấu phẩy ("không ho, sốt") | **Không** (đã ghi trong code là giới hạn đã biết) |
| **Chủ thể** khác bệnh nhân ("mẹ đang viêm họng") | Không, chỉ dựa vào prompt (quy tắc 3, 6) |
| **Thời điểm** khác lần khám này (tiền sử, lần trước, tái khám) | Không, chỉ dựa vào prompt (quy tắc 14) |
| **Mức nghi thấp, đã loại trừ** ("ít nghĩ", "loại trừ") | Không, chỉ dựa vào prompt (quy tắc 13) |
| Số đo **không phải của lần khám này**: lời kể, đo ở nhà ("mẹ đo ở nhà 39 độ"), số của lần trước | Không, chỉ dựa vào prompt (quy tắc 9). Code chỉ kiểm con số có thật, là số đơn, nằm trong khoảng hợp lệ |
| **Trích dẫn thật nhưng không trả lời đúng câu hỏi** (A1-01: "Vết tiêm sưng nhẹ" bị tính là dấu hiệu viêm) | Không. Đây là phần khó nhất, code chuỗi không hiểu nghĩa |

Mọi lỗi an toàn còn gặp đều thuộc ba dòng cuối: một đoạn trích có thật, qua được `verify`, nhưng mang nghĩa khác điều câu hỏi hỏi. VERGE gọi đây là việc của lớp kiểm thứ hai (judge).

### 4.2. Ô BHYT được tích sẵn: chỗ duy nhất AI ảnh hưởng tới kết quả mặc định

Vế AI `dat` đã kiểm cho trạng thái "Đủ căn cứ · bác sĩ xác nhận". Engine đặt `o_bhyt_goi_y = "tich"` ([src/engine.py:562](../src/engine.py#L562)), và màn hình **tích sẵn ô BHYT** ([web/index.html:282](../web/index.html#L282)). Dòng được tô màu và bác sĩ bỏ tích được. Nhưng nếu bác sĩ không xem kỹ, kết quả AI trở thành mặc định.

Với nguyên tắc "AI không có quyền kết luận", có hai cách:
- **A. Giữ như hiện tại:** tích sẵn, tô màu, bác sĩ bỏ tích nếu không đồng ý.
- **B. Không tích sẵn cho "Đủ căn cứ":** bác sĩ đọc trích dẫn rồi tự tích.

Đây là quyết định sản phẩm, không phải kỹ thuật, nên **chưa sửa**. Nếu chọn B thì phải đổi spec mục 8 và hành vi đã mô tả cho bác sĩ (docs/08 và docs/gui-bac-si đã gửi, không sửa nội dung cũ, chỉ thông báo bản mới).

Bài học từ Trung Quốc (báo Yicai, 16/10/2026) liên quan trực tiếp: khi cảnh báo trở thành rào cản, bác sĩ viết bệnh án để "qua cảnh báo". Nên ghi lại lý do khi bác sĩ không theo gợi ý.

## 5. Hướng đi gần, xếp theo độ mạnh của bằng chứng

**1. Đồng thuận nhiều mẫu (k3): mọi mẫu đều phải `dat` có trích dẫn đã kiểm.** *Đã đưa vào luồng thật ngày 27/11 (`A1_SO_MAU=3`), chưa chạy eval live.* Có dữ liệu trực tiếp ủng hộ:
- Cả hai lỗi an toàn ngày 20/11 chỉ xảy ra **1/3 lần**, tức model dao động. Đòi đồng thuận nhiều khả năng sẽ hạ được chúng.
- Lỗi KHO-40 xảy ra 3/3 lần, là hiểu sai có hệ thống. Đồng thuận không bắt được loại này; lỗi đó đã được sửa bằng cách siết câu hỏi. Lỗi này nằm ở vế N2, vốn đã bị khóa `toi_da: chua_thay` (AI chỉ được trích, không được đạt), nên nó chỉ làm tăng chỉ số "vế AI đạt sai" chứ không đổi trạng thái dòng.
- Lỗi A1-01 đã gặp 2/3 lần ở bản 16/11 và 1/3 lần ở bản 20/11, tức là ca nằm sát ranh giới và lặp lại, không phải nhiễu ngẫu nhiên. Đồng thuận có thể bắt được nó, nhưng cách sửa bền là ở nghĩa: siết câu hỏi, hoặc dùng critic ở mục 3.
- Cái giá:
  - Khoảng n lần số lượt gọi.
  - Gọi song song thì độ trễ bằng lượt chậm nhất trong n lượt, nên p95 tăng. Một mẫu hết giờ thì vế đó đổ về `chua_thay`, làm tăng "Cần xem lại".
  - Bỏ sót đạt sẽ tăng.
- Điều kiện: mỗi mẫu phải là một lần gọi độc lập (có dao động), không được lấy cùng một kết quả từ cache.
- Nền: Wang 2022 (self-consistency).

**2. Luật đọc kiểu ConText cho tiếng Việt, chỉ được hạ `dat → chua_thay`.** Đưa chủ thể (mẹ, bố, anh, chị, người nhà...), thời điểm (tiền sử, lần trước, đợt trước, tái khám...) và mức nghi (ít nghĩ, loại trừ...) cùng mệnh đề với đoạn trích từ prompt xuống code.
- Đây là luật đọc chữ, không phải suy luận lâm sàng, nên không phạm nguyên tắc "không thêm luật ho + sốt = viêm phổi".
- Nền: baseline medspaCy+ConText trong VERGE.
- Cái giá: bỏ sót đạt tăng ở những câu như "phổi còn ran như lần trước". Cần ca thử cho cả hai chiều.

**3. Critic chỉ được hạ (k5 cùng model, k6 khác model).** Critic hỏi hẹp: "đoạn trích này có nói đúng điều câu hỏi hỏi, cho chính bệnh nhân, ở lần khám này không". Đây là lớp nhắm vào loại lỗi A1-01.
- Chưa chứng minh.
- Huang 2023 làm yếu phương án cùng model. Zhang 2025 ủng hộ dùng model khác nhau.

**4. Mở rộng eval trước khi tin con số 0:**
- Bác sĩ duyệt nhãn.
- Thêm ca có trích dẫn thật nhưng sai nghĩa (loại A1-01).
- Thêm ca chủ thể, thời điểm, phủ định qua dấu phẩy.
- Báo cáo cả cận trên theo quy tắc 3/n.

**Không làm vì mục tiêu an toàn:** k4 (hợp các mẫu) chỉ là thử nghiệm giảm tải cho bác sĩ. Chỉ được bật nếu hai cổng an toàn vẫn bằng 0.

Mỗi thay đổi ở trên đều phải chạy lại eval live với cả hai cổng. Báo trước số lượt gọi.

## 6. Khi tự host được model lớn (Qwen, DeepSeek...)

### Điều không đổi

**Model lớn hơn không thay được `verify`.** Model lớn chủ yếu giảm **bỏ sót đạt** và đọc tiếng Việt, chữ viết tắt tốt hơn. An toàn vẫn đến từ cấu trúc ở mục 0 và mục 2.

Bằng chứng gián tiếp từ Trung Quốc: một CIO bệnh viện hạng ba mua bản DeepSeek 671B và cho biết bác sĩ "không dám dùng" cho việc lâm sàng (Huxiu, 3/6/2025, nguồn giấu tên). Model lớn không tự tạo ra niềm tin. Cơ chế trích dẫn có kiểm mới tạo ra niềm tin.

### Điều thay đổi

| Hạng mục | Hiện tại (OpenAI API) | Khi tự host model lớn |
|---|---|---|
| Dữ liệu | Ẩn danh rồi gửi ra ngoài, `store=False` | Không rời bệnh viện, như thực tế ở Trung Quốc. Vẫn cần IT và pháp chế duyệt, và vẫn nên giữ ẩn danh trong log |
| Ép định dạng JSON | Strict `json_schema` của OpenAI, đã dùng ổn | **Chưa kiểm** với Ollama hay vLLM. Đây là bước 1 trong [experiments/matrix.md](../experiments/matrix.md). Không ép được thì `verify` vẫn chặn, nhưng tỷ lệ `chua_thay` sẽ tăng |
| Cascade (k7) | Bị vướng câu hỏi "riêng tư hay chi phí" | Thành **model nhỏ tại chỗ → model lớn tại chỗ**, hết vướng chuyện dữ liệu rời máy |
| Critic khác model (k6) | Khó (hai nhà cung cấp, hai hợp đồng dữ liệu) | Khả thi: ví dụ Qwen sinh, DeepSeek kiểm, cả hai chỉ được hạ |
| Đồng thuận (k3) | Tốn n lần tiền API | Chi phí là phần cứng và thời gian, không tính theo lượt |
| Model suy luận (DeepSeek-R1, Qwen chế độ thinking): k8 | Đang dùng `reasoning_effort=low` vì độ trễ | Suy luận dài có thể giúp các vế khó. Nhưng p95 hiện đã 4,7–6,1 giây, và bài ở Sơn Đông cho thấy bác sĩ thấy rõ khi HIS chậm. Cần giới hạn độ dài suy luận và đo độ trễ |
| Cỡ model | — | Ở Trung Quốc, **32B và 70B phổ biến nhất**, 671B dành cho viện đầu ngành. Cả hai cỡ đều vượt xa laptop 6 GB hiện có. Nhu cầu phần cứng cụ thể **cần đo**, chưa ước tính trong tài liệu này |

### Thứ tự đề xuất khi có máy chủ

1. **Một lượt gọi thật** với từng model ứng viên: có ép JSON được không, độ trễ bao nhiêu, có bật thinking không.
2. **k1 trên 102 ca × 3 lần**, so với mốc OpenAI 19/11 trên cả hai cổng và bỏ sót đạt.
3. Model nào giữ được 0/0 mới xét tiếp: k3 → luật ConText (độc lập với model) → k6 khác model → k7 cascade.
4. **Đổi model là đổi hệ thống:** mỗi lần đổi model, đổi bản lượng tử hóa hay đổi prompt đều phải chạy lại eval đầy đủ.

## 7. Việc cần quyết định

1. ~~Ô BHYT cho "Đủ căn cứ"~~: đã chốt 27/11. Giữ tích sẵn, nhưng ô có **màu tích riêng** (xanh ngọc) kèm chú thích, tới khi bác sĩ đổi.
2. ~~k3~~: đã đưa vào luồng 27/11. Còn chờ eval live (khoảng 657 lượt gọi).
3. Cài Ollama và chạy một lượt gọi local thật (chưa cài).
4. Luật đọc kiểu ConText (mục 5.2): danh sách từ là chuyện cách hiểu, cần nhóm và bác sĩ chọn.
