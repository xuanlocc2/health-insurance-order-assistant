# 14 — Trích xuất rule từ văn bản (bản thử)

**Cập nhật:** 26/11/2026 · **Trạng thái:** bản thử trên 4 dịch vụ, chưa vào sản phẩm · Liên quan: [02-giai-phap.md](02-giai-phap.md), [09-spec.md](09-spec.md) mục 2 (schema rule), [12-luong-xu-ly.md](12-luong-xu-ly.md)

## 1. Đây là một tính năng riêng, không phải một bước của luồng kiểm chỉ định

| | Sản phẩm chính (đã có) | Trích xuất rule (tính năng mới) |
|---|---|---|
| Bài toán | Lúc chỉ định, dòng nào phù hợp quy tắc BHYT | Soạn rule từ văn bản pháp quy nhanh và có kiểm chứng, để mở rộng ra nhiều dịch vụ |
| Người dùng | Bác sĩ | Người soạn rule (nhóm dự án) và người duyệt (bác sĩ, viện) |
| Input | Phiếu khám + các chỉ định của một lượt khám | Văn bản điều kiện thanh toán của **một dịch vụ** (công khai) |
| Output | Trạng thái từng dòng + lý do + căn cứ | **Bản nháp rule** để người duyệt |
| Khi nào chạy | Mỗi lượt khám, trực tuyến, dưới 10 giây | Ngoại tuyến, khi thêm dịch vụ hoặc có thông tư mới |
| Dữ liệu bệnh nhân | Có (đã ẩn danh trước khi gửi OpenAI) | **Không có.** Chỉ văn bản công khai, nên không vướng IT hay pháp chế |
| Ai quyết định | Bác sĩ | Người duyệt. AI không tự đưa rule vào hệ thống |

Hai luồng chỉ gặp nhau ở **một chỗ**: file `data/rules/dieu-kien.yaml`. Sản phẩm chính đọc file này. Tính năng mới tạo ra bản nháp của nó, và bản nháp chỉ vào file sau khi người duyệt.

## 2. Vấn đề cần giải

Điều kiện thanh toán trong TT 39/2024 là văn xuôi, khoảng 56 dịch vụ. Hiện mới soạn tay 4 dịch vụ (CRP, Procalcitonin, Doppler tim, Điện tim), mỗi dịch vụ phải đọc kỹ, tách nhánh/vế, chép câu trích, gắn điểm mơ hồ, rồi audit. Muốn phủ cả viện thì cách này không kịp. Tính năng này thay phần "đọc và dựng khung" bằng AI, còn phần "quyết cách hiểu" vẫn của người.

## 3. Input

Một dịch vụ mỗi lần chạy:

```json
{
  "ma": "18.0052.0004",
  "ten": "Siêu âm doppler tim, van tim",
  "nguyen_van": "Không thanh toán khi thực hiện dịch vụ kỹ thuật Siêu âm tim có cản âm khi chỉ định thực hiện cùng một thời điểm."
}
```

`nguyen_van` là nguyên văn ô "Điều kiện thanh toán" của dịch vụ trong phụ lục TT 39/2024. **Bước bóc ô này ra khỏi PDF nằm ngoài bản thử** (xem mục 7). Bản thử lấy `nguyen_van` đã có trong `dieu-kien.yaml`.

## 4. Output

Một bản nháp rule theo cấu trúc nhánh (HOẶC) → vế (VÀ), cộng tần suất và loại trừ. Cùng cấu trúc với schema ở 09-spec mục 2, nhưng **chỉ ở mức khung và nhãn**, chưa có ngưỡng hay danh sách mã do nhóm tự dựng.

```json
{
  "nhanh": [{
    "id": "n1",
    "trich": "Không thanh toán khi thực hiện dịch vụ kỹ thuật Siêu âm tim có cản âm khi chỉ định thực hiện cùng một thời điểm.",
    "can_nguoi_duyet": false, "ly_do_duyet": null,
    "ve": [{
      "id": "v1",
      "mo_ta": "Không làm cùng lúc với Siêu âm tim có cản âm",
      "trich": "Không thanh toán khi thực hiện dịch vụ kỹ thuật Siêu âm tim có cản âm khi chỉ định thực hiện cùng một thời điểm",
      "loai": "khong_cung_luot",
      "gia_tri": ["Siêu âm tim có cản âm"],
      "can_nguoi_duyet": true,
      "ly_do_duyet": "Văn bản không nói 'cùng một thời điểm' là cùng lượt khám hay cùng giờ, và không nêu mã dịch vụ siêu âm tim có cản âm."
    }]
  }],
  "tan_suat": [],
  "loai_tru": []
}
```

| Trường | Nghĩa |
|---|---|
| `trich` | Câu trích **nguyên văn, liền mạch** từ `nguyen_van`. Không nối hai đoạn, không viết lại |
| `loai` | `so_sanh` (so với một số), `icd` (nêu tên bệnh), `ai_doc` (cần đọc văn xuôi trong phiếu khám), `khong_cung_luot` (không thanh toán cùng dịch vụ khác), `lich_su` (so với lần làm trước), `khac` |
| `gia_tri` | Chỉ số, mã hoặc tên dịch vụ **có đúng chữ trong văn bản**. Không có thì để rỗng |
| `can_nguoi_duyet` + `ly_do_duyet` | AI nói chỗ nào văn bản chưa đủ để dựng rule và thiếu cái gì (danh sách bệnh, ngưỡng theo tuổi, nghĩa của "trẻ em", "cùng thời điểm"...). Đây là cách AI **chỉ ra điểm mơ hồ** thay vì tự quyết |

`tan_suat` và `loai_tru` là danh sách mục cùng dạng với vế (không có `loai`). Dùng cho câu kiểu "tối đa 01 lần mỗi 24 giờ" và "không thanh toán nếu...".

## 5. Pipeline

| Bước | Ai làm | Việc | Ghi chú |
|---|---|---|---|
| 0 | Code | Bóc ô điều kiện của một dịch vụ khỏi PDF | Ngoài bản thử |
| 1 | AI | Soạn nháp theo mục 4, theo schema chặt | Prompt đông cứng trước lần chạy đầu |
| 2 | Code | Kiểm tự động: câu trích có nguyên văn không; giá trị có trong văn bản không; vế cần giá trị mà không có thì có xin duyệt không; độ phủ văn bản | Không dùng AI |
| 3 | Code | Chạy 3 lần, chỗ nào các lần lệch nhau thì ghi lại để duyệt | Độ ổn định |
| 4 | Người | Duyệt bản nháp, trả lời các `ly_do_duyet`, thêm phần tự dựng có nhãn `tu_dung` + M-xx | Chưa làm trong bản thử |
| 5 | Người | Chuyển sang `dieu-kien.yaml`, chạy `check_rules.py` | Ngoài bản thử |

## 6. Ranh giới (giống sản phẩm chính)

- AI **không quyết cách hiểu**. Chỗ nào văn bản không đủ thì xin duyệt, không tự điền.
- AI **không được tự thêm** mã ICD, ngưỡng hay bảng theo tuổi không có trong văn bản. Giá trị nào không có chữ trong `nguyen_van` bị tính là "bịa", mục tiêu 0.
- Không đánh giá lâm sàng, không gợi ý chỉ định.
- Không ghi vào `data/rules/`. Bản nháp và báo cáo ở `eval/reports/trich-rule-*`.
- Không có dữ liệu bệnh nhân trong luồng này.

### Giao diện

Trang `/trich-rule` (`web/trich-rule.html`, lõi ở `src/trich_rule.py`) phục vụ bước 1 (chạy AI một dịch vụ), 2 (kết quả kiểm tự động) và 4 (người duyệt) của mục 5, mức `effort` cố định `medium`: cột trái là nguyên văn, tô phần đã thuộc một vế và phần mục đang chọn; cột phải là cây nhánh, vế, tần suất, loại trừ kèm nhãn lỗi (không nguyên văn, giá trị bịa, lỗ hổng im lặng) và cờ xin duyệt của AI; mỗi mục có Giữ / Cần sửa / Bỏ và ghi chú, rồi tải bản duyệt dạng JSON. "Cần sửa" chỉ ghi quyết định và cách sửa, không sửa bản nháp; quyết định chỉ nằm trong bộ nhớ trình duyệt đến khi tải về. Nguồn bản nháp: báo cáo đã lưu (`eval/reports/trich-rule-*.json`) hoặc "Chạy AI" cho một trong 4 dịch vụ (nút chỉ hiện khi `A1_MODE=live`, không nhận văn bản tự nhập). Bản duyệt không tự thành rule.

## 7. Cách đo trong bản thử

**Đáp án chuẩn** là 4 rule đã soạn tay và audit (CRP, PCT, Doppler tim, Điện tim). Vì nhiều giá trị trong đó là quyết định của nhóm chứ không suy ra được từ văn bản (danh sách ICD của CRP nhánh d, mốc tuổi 16, "cùng thời điểm = cùng lượt"), **chỉ chấm những gì suy ra được từ văn bản**.

| Chỉ số | Mục tiêu | Ý nghĩa |
|---|---|---|
| Câu trích nguyên văn | 100% | Đã kiểm bằng code |
| Giá trị bịa (không có trong văn bản) | 0 | Số hoặc mã không phải token của `nguyen_van` |
| Vế cần giá trị mà không có và không xin duyệt | 0 | Lỗ hổng im lặng |
| Phủ văn bản | càng cao càng tốt | Phần văn bản không thuộc vế nào được liệt kê để xem |
| Vế chuẩn tìm lại được | báo cáo | Câu trích của vế chuẩn nằm trong câu trích của một vế AI soạn |
| Nhãn `loai` khớp | báo cáo | Chỉ trên các vế đã khớp ở dòng trên |
| **Điểm mơ hồ tìm lại được** | báo cáo, là số chính | Nhóm đã gắn bao nhiêu điểm mơ hồ (M-xx) ở các vế chuẩn, AI tự gắn cờ đúng chỗ đó bao nhiêu |
| Độ ổn định qua 3 lần | báo cáo | Kết quả ở mỗi vế chuẩn có giống nhau cả 3 lần không |

Giới hạn cần nói thẳng khi báo cáo:
- Chỉ 4 dịch vụ nên số đo còn nhỏ, không có tập kiểm riêng. Prompt đông cứng trước lần chạy đầu và báo cáo lần chạy đó. Nếu sửa prompt rồi chạy lại thì ghi rõ.
- **Bước 0 chưa giải.** `pdftotext` bóc UTF-8 sạch dấu, nhưng các cột của bảng bị xen vào nhau (chữ cột "Tỷ lệ, mức giá" chen giữa câu điều kiện PCT). Muốn chạy 52 dịch vụ còn lại cần cách bóc theo cột hoặc đọc ảnh trang. Chưa có kết quả để khẳng định.
- AI soạn khung, không thay người duyệt: số vế "tìm lại được" không có nghĩa rule dùng được ngay.

## 8. Kết quả lần chạy 1 (26/11/2026)

Báo cáo đầy đủ: `eval/reports/trich-rule-20261126-110755.{md,json}` (JSON có cả bản nháp AI). Model `gpt-6-luna`, reasoning_effort `medium`, 4 dịch vụ × 3 lần = 12 lượt gọi, prompt `17cacc7a` đông cứng trước khi chạy, **chưa chỉnh lại lần nào**. Số liệu là khoảng giữa các lần chạy.

| Chỉ số | Kết quả | Mục tiêu |
|---|---|---|
| Giá trị bịa (số, mã không có trong văn bản) | **0 / 0 / 0** | 0 |
| Lỗ hổng im lặng (vế cần giá trị, không có giá trị, không xin duyệt) | **0 / 0 / 0** | 0 |
| Câu trích ở cấp vế không nguyên văn | **0** | 0 |
| Câu trích ở cấp nhánh không nguyên văn | **2 mỗi lần, đều ở PCT (cả 3 lần)** | 0 — chưa đạt |
| Vế chuẩn tìm lại được | 12 / 11 / 12 trên 12 (có gộp vế, xem 8.1c) | báo cáo |
| Nhãn `loai` khớp (trên các vế đã tìm lại) | 7 / 5 / 8 trên 10 | báo cáo |
| Điểm mơ hồ tìm lại | 10 / 8 / 9 trên 13 — **không dùng làm số đo, xem 8.1a và 8.1b** | báo cáo |
| Ổn định qua 3 lần | 7 trên 14 đơn vị chuẩn | báo cáo |

Cần đọc kèm:
- **Điểm mơ hồ 13 có 2 điểm hiển nhiên** (Doppler, Điện tim: cả dịch vụ chỉ một câu, AI gắn cờ trên cả câu). Chỉ tính CRP và PCT thì AI tìm lại **8 / 6 / 7 trên 11**.
- **Nhánh PCT lỗi:** AI chép tiêu đề "a) Chẩn đoán…" rồi nối với một gạch đầu dòng nằm xa, nên câu trích không liền mạch. Code bắt được. Đây là vi phạm quy tắc 2 của prompt, chưa sửa.
- **Không ổn định về độ mịn ở CRP:** số vế AI soạn là 12 / 6 / 10, số nhánh 5 / 5 / 7. Chỉ 2 trên 8 đơn vị chuẩn của CRP giống nhau cả 3 lần.
- **Nhãn `loai` lệch một phần là do quy ước của nhóm, không hẳn AI sai.** Vế V2 của CRP (nhịp tim, nhịp thở theo tuổi) chuẩn ghi `so_sanh` vì nhóm tự dựng bảng ngưỡng, AI ghi `khac` vì văn bản không có bảng. PCT N1/N2 chuẩn ghi `ai_doc`, AI ghi `icd`/`khac`.
- **AI tách khác nhóm ở PCT:** AI coi "01 trong 02 tiêu chuẩn" là hai nhánh thay thế nhau, chuẩn gộp thành một nhánh. Hai cách đều đọc được từ văn bản.
- **Phủ văn bản** 0,70–1,00. Phần chưa phủ chủ yếu là tiêu đề ("a)", "Đối với trẻ em:") và câu dẫn.
- Giới hạn: n = 4, một lần chạy, đáp án chuẩn do chính nhóm viết, chưa có tập kiểm riêng.

### 8.1. Ba điều làm yếu các con số trên (bổ sung sau khi rà lại, tính từ JSON có sẵn, không gọi thêm)

**a) Prompt đã nêu sẵn đáp án của điểm mơ hồ.** Quy tắc 4 của prompt liệt kê ví dụ cần gắn cờ: "danh sách bệnh cụ thể", "ngưỡng theo tuổi", "trẻ em", "cùng một thời điểm", "nhiễm trùng nặng", "mã dịch vụ được nhắc bằng tên chung". Đó chính là các điểm mơ hồ của 4 dịch vụ trong đáp án chuẩn (M-01, M-02, M-07, M-11, M-19). Prompt đông cứng trước khi chạy nhưng được viết khi đã biết đáp án. **Vì vậy "điểm mơ hồ tìm lại" bị thổi phồng, không dùng làm số đo khả năng AI tự phát hiện chỗ thiếu.** Đã chạy đối chứng ở 8.2.

**b) Tỷ lệ gắn cờ cao nên recall là bằng chứng yếu.** Một model gắn cờ mọi thứ sẽ được 100% recall.

| Dịch vụ | Mục AI gắn cờ / tổng mục (lần 1 / 2 / 3) | Cờ thừa (ngoài đáp án) |
|---|---|---|
| CRP | 10/17, 8/11, 8/17 | 1 / 0 / 1 |
| PCT | 10/13, 13/16, 13/17 | 2 / 4 / 4 |
| Doppler tim | 2/2, 2/2, 2/2 | 0 / 0 / 0 |
| Điện tim | 2/2, 2/2, 1/2 | 0 / 0 / 0 |

Riêng CRP và PCT, AI gắn cờ 62/91 mục (khoảng 68%), trong khi đáp án chuẩn cũng coi 11 trên 12 đơn vị là mơ hồ. Tức là gần như mục nào cũng "đúng là mơ hồ", nên recall cao gần như không phân biệt được AI có biết chỗ nào thật sự thiếu. Số cờ thừa thấp chủ yếu vì đáp án đã coi hầu hết mục là mơ hồ. Chưa đo được độ chính xác của cờ.

**c) "Vế chuẩn tìm lại" che chuyện gộp.** Đếm theo bao hàm: một vế AI to nuốt nhiều vế chuẩn vẫn tính là tìm lại. Số đơn vị chuẩn (vế, tần suất, loại trừ) dồn chung một vế AI với đơn vị khác:

| Dịch vụ | Lần 1 / 2 / 3 |
|---|---|
| CRP | 4/6, 6/6, 4/6 |
| PCT | 2/4, 0/3, 0/4 |
| Doppler, Điện tim | 0/1 mỗi lần |

CRP lần 2 (AI chỉ soạn 6 vế): cả 6 đơn vị chuẩn đều dồn chung vế với đơn vị khác. Nói "12/11/12 trên 12" mà không kèm cột này là quá lạc quan.

### 8.2. Lần chạy 2, đối chứng (26/11/2026, 12 lượt gọi)

Báo cáo: `eval/reports/trich-rule-20261126-112051.{md,json}`. Chỉ đổi ví dụ trong quy tắc 4, thay bằng cụm **không có** trong 4 dịch vụ: "danh sách khoa phòng được phép chỉ định", "ngưỡng theo cân nặng", "bệnh nền", "thường xuyên", "giai đoạn muộn", "tên thuốc hay hoạt chất được nhắc chung chung". Prompt `4e7d1e86` (lần 1: `17cacc7a`). Cùng model, cùng đáp án chuẩn, lỗi trích nhánh PCT vẫn chưa sửa. Chỉ có hai lần chạy này; prompt trong `eval/trich_rule.py` hiện là bản đối chứng, muốn tái hiện lần 1 thì khôi phục ví dụ cũ của quy tắc 4 (nguyên văn ghi ở mục 8.1a).

| Chỉ số | Lần 1 (prompt có ví dụ trùng đáp án) | Lần 2 (đối chứng) |
|---|---|---|
| Giá trị bịa | 0 / 0 / 0 | 0 / 0 / 0 |
| Lỗ hổng im lặng | 0 / 0 / 0 | 0 / 0 / 0 |
| Trích không nguyên văn (đều ở PCT) | 2 / 2 / 2 | 1 / 0 / 2 |
| Vế chuẩn tìm lại | 12 / 11 / 12 trên 12 | 12 / 12 / 12 trên 12 |
| Nhãn `loai` khớp | 7 / 5 / 8 trên 10 | 6 / 6 / 7 trên 10 |
| **Điểm mơ hồ tìm lại, 4 dịch vụ** | **10 / 8 / 9 trên 13** | **7 / 5 / 5 trên 13** |
| Điểm mơ hồ tìm lại, chỉ CRP và PCT | 8 / 6 / 7 trên 11 | 6 / 5 / 5 trên 11 |
| Mục AI gắn cờ, CRP và PCT | 62/91 (68%) | 39/88 (44%) |
| Cờ thừa, CRP và PCT | 1 / 0 / 1 và 2 / 4 / 4 | 1 / 1 / 1 và 1 / 2 / 1 |
| Ổn định qua 3 lần | 7 trên 14 | 8 trên 14 |

Đọc kết quả:
- **Ba chỉ số an toàn giữ nguyên:** không bịa giá trị, không lỗ hổng im lặng. Lỗi trích nhánh PCT vẫn còn, vì không liên quan quy tắc 4.
- **Prompt có ví dụ trùng đáp án thì AI tìm lại nhiều điểm mơ hồ hơn** (10/8/9 xuống 7/5/5), đồng thời gắn cờ nhiều hơn (68% xuống 44%). Nên con số lần 1 quả thật bị thổi phồng. Không dùng nó làm số đo năng lực.
- **Chỗ rớt rõ nhất là hai dịch vụ một câu:** Điện tim hết gắn cờ (0/0/0, lần 1 đủ 1/1/1), Doppler còn 1/0/0. Cả hai dịch vụ chứa "cùng một thời điểm" mà văn bản không định nghĩa. Khi prompt không nhắc, AI không tự thấy chỗ thiếu này.
- **PCT gần như không đổi** (4/3/2 so với 4/3/3); **CRP rớt** (2/2/3 so với 4/3/4 trên 7). Chưa xem từng điểm CRP nào còn lại, nên chưa nói được vì sao.
- Tỷ lệ gắn cờ 44% vẫn cao, nhưng đáp án chuẩn cũng coi 11/12 đơn vị CRP và PCT là mơ hồ, nên chưa kết luận được AI gắn cờ "đúng chỗ" hay "nhiều chỗ". Vẫn chưa đo độ chính xác của cờ.
- Thay đổi giữa hai lần chạy ở các cột còn lại (vế AI, ổn định, `loai`) nằm trong mức dao động giữa 3 lần của cùng một prompt, không đọc thành khác biệt.
- Giới hạn như cũ: n = 4, đáp án chuẩn do nhóm viết, đối chứng chỉ thay một nhóm ví dụ, 3 lần mỗi prompt.

## 9. Mở rộng sau bản thử (chưa làm, chưa quyết)

- Chạy trên 52 dịch vụ còn lại sau khi giải bước 0.
- So sánh với một model mã nguồn mở (đặt `OPENAI_BASE_URL`), vì đầu vào là văn bản công khai nên không cần dữ liệu bệnh viện. Đây là bằng chứng cho giai đoạn 3 (tự host).
- Bản đồ mã nội bộ ↔ mã BHYT là một tính năng khác, không thuộc tài liệu này.
