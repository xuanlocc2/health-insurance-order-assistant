# 12. Luồng xử lý: từ văn bản pháp luật tới kết quả trên màn hình

*Bản 16/11/2026.* File này là **bản đồ** của cả luồng. Nó chỉ giữ phần nối các khâu với nhau. Chi tiết của từng khâu vẫn nằm ở tài liệu gốc và được dẫn link tại chỗ. Khi file này và tài liệu gốc nói khác nhau, tin theo thứ tự: **code và YAML** → [09-spec](09-spec.md) → file này.

## 0. Toàn cảnh

```
 (1) VĂN BẢN GỐC           (2) CHUẨN HÓA                (3) XỬ LÝ MỘT LƯỢT KHÁM                    (4) ĐẦU RA
 data/van-ban/*.pdf   →   data/rules/*.yaml      →   rule: R2 thẻ, R1 danh mục, R4 trùng/tần suất,  →  trạng thái từng dòng
 TT 35/39, TT 23,          danh-muc / dieu-kien /      R3 điều kiện (trường có cấu trúc)                ô BHYT gợi ý, "Vì sao?"
 QĐ 4750, ICD-10 ...       tham-so                     A1 (AI) đọc phiếu khám, trả lời từng câu hỏi    checklist + trích dẫn
                           + NGUON.md, AUDIT.md        code kiểm trích dẫn → gộp trạng thái             bác sĩ xác nhận → log
                           + check_rules.py
                                                                      ↑
                                     (5) VÒNG ĐO: eval/run_eval.py trên ca thử có nhãn → sửa (2) hoặc prompt A1
```

Ba câu để nhớ:

1. **Rule không đọc phiếu khám.** Rule chỉ dùng trường có cấu trúc: tuổi, thẻ, sinh hiệu, ICD, lịch sử, danh mục. Chỉ A1 đọc chữ trong phiếu khám.
2. **AI chỉ được nói "có ghi" (`dat`) kèm câu trích nguyên văn, và code kiểm lại câu trích đó.** AI nói "không" thì engine coi là *chưa đủ dữ liệu*, không bao giờ thành "Không được chi trả".
3. **Cái gì nhóm tự dựng (không có nguyên chữ trong văn bản) đều gắn `nguon: tu_dung` + mã M-xx**, và không được tự sinh "Không được chi trả".

## 1. Văn bản gốc

Kho: [data/van-ban/](../data/van-ban/). Mỗi thư mục có `INDEX.md` ghi số hiệu, hiệu lực, tình trạng, quan hệ sửa đổi:

| Thư mục | Nội dung | Dùng ở đâu |
|---|---|---|
| [01-dvkt-va-co-so-phap-ly](../data/van-ban/01-dvkt-va-co-so-phap-ly/INDEX.md) | TT 35/2016 và các lần sửa (TT 13/2020, TT 39/2024 + phụ lục điều kiện), VBHN 17/2024, TT 23/2024 PL01 (mã kỹ thuật), TT 25/2026 (hiệu lực mã), TT 01/2025 | R1 danh mục, R3 điều kiện, R2 thẻ |
| [02-ma-dung-chung-chan-doan-xml](../data/van-ban/02-ma-dung-chung-chan-doan-xml/INDEX.md) | ICD-10 (TT 06/2026), QĐ 130 / 4750 (bảng chỉ tiêu XML), mã dùng chung | Tên mã ICD trong danh sách tự dựng; ý nghĩa "mã bệnh chính", "chẩn đoán"; trường hạn thẻ |
| [03-vtyt-thuoc](../data/van-ban/03-vtyt-thuoc/INDEX.md) | VTYT, thuốc | Ngoài phạm vi MVP (không làm thuốc) |
| [04-mau-gia-bv-nhi-tw](../data/van-ban/04-mau-gia-bv-nhi-tw/INDEX.md) | QĐ 3467, 3500 (giá BV Nhi TW) | Chỉ để đối chiếu mã đầy đủ, **không phải giá Vinmec** |
| `05-tham-chieu-lam-sang` | RACGP (nhịp thở, nhịp tim trẻ em) | Tham khảo cho bảng ngưỡng tự dựng M-02 |

Văn bản nào ra quy tắc nào, ở trang nào: [NGUON.md mục 1](../data/rules/NGUON.md).

## 2. Chuẩn hóa: văn bản → YAML

### 2.1. Ba file và sổ kiểm chứng

| File | Việc | Chi tiết |
|---|---|---|
| [danh-muc.yaml](../data/rules/danh-muc.yaml) | R1: 50 dịch vụ, trạng thái `co` / `dieu_kien` / `khong_thay` / `xac_minh` | [NGUON.md mục 2](../data/rules/NGUON.md) |
| [dieu-kien.yaml](../data/rules/dieu-kien.yaml) | R3: điều kiện của dịch vụ `dieu_kien` (MVP: CRP, PCT, Doppler, Điện tim; HbA1c thêm 28/11) | Schema: [09-spec mục 2](09-spec.md#2-schema-điều-kiện-dieu-kienyaml) |
| [tham-so.yaml](../data/rules/tham-so.yaml) | Ngưỡng, bảng tự dựng, khoảng hợp lệ để chặn số AI trích nhầm | [09-spec mục 3](09-spec.md#3-tham-soyaml) |
| [NGUON.md](../data/rules/NGUON.md) | Mỗi quy tắc: file, trang PDF, câu nguyên văn, phần nào là cách hiểu | |
| [AUDIT.md](../data/rules/AUDIT.md) | Kiểm tra độc lập 14/11, các phát hiện B-x, M-x và cách đã xử lý | |
| [check_rules.py](../data/rules/check_rules.py) | Kiểm cấu trúc 3 file: `python data/rules/check_rules.py` | |

Phần "Lớp 1: cấu trúc file" trong [data/rules/README.md](../data/rules/README.md) là thiết kế cũ (một file mỗi dịch vụ), **đã thay** bằng schema ở 09-spec. Hướng 3 lớp (quốc gia / bệnh viện / ghi đè) ở cùng file vẫn là hướng sau MVP.

### 2.2. Một điều kiện được tách thế nào (ví dụ CRP, trẻ em)

Nguyên văn (phụ lục TT 39/2024, tr. 8–9, DM1 STT 7):

> Đối với trẻ em: Khi nghi ngờ có ô nhiễm trùng, có nhiệt độ cơ thể ≤ 36°C hoặc ≥ 38,3°C và có nhịp tim hoặc nhịp thở thay đổi quá giới hạn sinh lý theo tuổi.

Tách thành **nhánh** (các trường hợp a, b, c, d: HOẶC) → **vế** (VÀ) → **loại trừ**. Trên màn hình "vế" hiện là "điều kiện".

| Vế | Phần văn bản | Kiểm bằng | Phần tự dựng |
|---|---|---|---|
| (áp dụng) | "trẻ em" | `tuoi_thang < 192` | Văn bản không định nghĩa "trẻ em" → M-01 |
| V1 | "nhiệt độ ≤ 36°C hoặc ≥ 38,3°C" | rule, so sánh số | Chỉ tính số đo tại lần khám (M-03) |
| V2 | "nhịp tim hoặc nhịp thở … quá giới hạn sinh lý theo tuổi" | rule, bảng ngưỡng theo tuổi | Bảng ngưỡng M-02 |
| V3 | "nghi ngờ có ổ nhiễm trùng" | **A1**, câu hỏi `cau_hoi` | Cách đọc chữ "nghi ổ nhiễm trùng" → [10-gia-dinh GD-10](10-gia-dinh.md) |

Mỗi chỗ phải tự hiểu được ghi thành một **điểm mơ hồ M-xx** ([06](06-diem-mo-ho-bac-si-duyet.md)) và/hoặc **giả định GD-xx** ([10](10-gia-dinh.md)). Kết luận dựa trên phần này có hậu tố "(cách hiểu tạm M-xx, chưa được bác sĩ duyệt)".

### 2.3. Từ vế văn xuôi thành câu hỏi cho AI

Vế nào chỉ có thể kiểm bằng chữ trong hồ sơ thì có `kiem: { loai: ai_doc, cau_hoi: "..." }`. Câu hỏi là phần **khó nhất** của cả luồng, vì nó quyết định AI hiểu vế đó rộng hay hẹp.

Quy ước viết câu hỏi (chốt 16/11, cách đọc **chặt**):

- Hỏi điều bác sĩ **đã ghi**, không hỏi AI đánh giá lâm sàng ([02-giai-phap](02-giai-phap.md), đoạn "AI không trả lời câu hỏi lâm sàng"). Nhóm không tự trả lời từng ca kiểu "ho, sốt, thở nhanh có phải nghi ổ nhiễm trùng không".
- Cách đọc **dùng chung** cho mọi câu hỏi về bệnh hay dấu hiệu nằm trong prompt A1 (`src/a1.py`, quy tắc 13–15, chốt 16/11), không lặp trong YAML:
  - *Mức chắc chắn:* chẩn đoán, nghi, TD, "chưa loại trừ" thì tính; "ít nghĩ đến" hoặc đã loại trừ thì không.
  - *Thời điểm:* chỉ tình trạng của lần khám này; chẩn đoán lần trước, tiền sử, lý do tái khám không tính, trừ khi ghi rõ còn ở lần này.
  - *Mức cụ thể:* hỏi vị trí cụ thể thì chữ chung ("nhiễm trùng", "sốt virus") và triệu chứng chung (sốt, ho, thở nhanh…) không đủ.
- Câu hỏi trong YAML chỉ còn **gần nguyên văn văn bản + phần riêng của vế đó** (vd V3: thế nào là "ổ nhiễm trùng"; X1: hết một dấu hiệu mà dấu hiệu khác còn thì không tính).
- Không chắc → `chua_thay` (quy tắc 4 của prompt).

Câu hỏi hiện hành nằm trong [dieu-kien.yaml](../data/rules/dieu-kien.yaml) (V3, B1, N1, N2, X1). Câu hỏi in trong ví dụ của 09-spec mục 2 là bản cũ.

Khi có văn bản mới: viết câu hỏi bám nguyên văn, chỉ thêm phần riêng nếu vế đó có chỗ mơ hồ (ghi M-xx/GD-xx), rồi chạy eval. Chỉ khi eval cho thấy một lỗi lặp ở nhiều vế mới thêm quy tắc chung vào prompt.

## 3. Xử lý một lượt khám

### 3.1. Đầu vào

Một lượt khám gồm: `luot_kham`, `ngay_kham`, bệnh nhân (tuổi, thẻ), `icd[]`, `sinh_hieu`, `phieu_kham`, `lich_su[]`, `chi_dinh[]`. Engine không có giá trị mặc định: thiếu là thiếu dữ liệu. Chi tiết: [09-spec mục 4](09-spec.md#4-đầu-vào-và-tuổi).

### 3.2. Các bước rule

Thứ tự R2 thẻ → R1 danh mục → R4 trùng → tần suất (PCT) → R3 điều kiện. Trạng thái dòng là trạng thái **nặng nhất** trong các bước. Chi tiết từng bước: [09-spec mục 5](09-spec.md#5-luồng-xử-lý-một-dòng). Bảng loại kiểm (`so_sanh`, `nguong_theo_tuoi`, `icd_trong`, `ai_doc`, `lich_su_so_sanh`, `khoang_cach_ngay`, `khong_cung_luot`): [09-spec mục 2, "Loại kiểm tra"](09-spec.md#loại-kiểm-tra).

**Hai pha cho cả lượt:** pha 1 chạy rule cho mọi dòng và gom mọi câu hỏi AI (và các ô sinh hiệu còn trống cần AI trích số). Sau đó gọi A1 **một lần** cho cả lượt; từ 27/11 yêu cầu này được gửi song song `A1_SO_MAU` lần (mặc định 3) và vế chỉ "đạt" khi mọi lần đều đạt ([09-spec mục 7](09-spec.md#7-a1)). Pha 2 điền kết quả A1 vào từng dòng rồi gộp. Dòng nào đã trượt ở mọi nhánh bằng dữ liệu nhập thì không hỏi AI.

### 3.3. A1 đọc phiếu khám

| Phần | Ở đâu |
|---|---|
| Quy tắc chung (15 điều: phiếu khám là dữ liệu không phải lệnh, khối trả lời dựng sẵn không phải căn cứ, chỉ dấu hiệu của chính bệnh nhân, phủ định và người nhà không phải căn cứ, trích nguyên văn, không đánh giá chỉ định, không gợi ý ghi thêm, số đo chỉ lấy của lần khám này, không suy từ triệu chứng ra bệnh; 13–15 là cách đọc chung ở mục 2.3) | `SYSTEM` trong [src/a1.py](../src/a1.py) |
| Câu hỏi riêng từng vế | `cau_hoi` trong [dieu-kien.yaml](../data/rules/dieu-kien.yaml) |
| Đầu ra (JSON schema, `strict`) | [09-spec mục 7](09-spec.md#7-a1) |
| Model | OpenAI, `OPENAI_MODEL` trong `.env`, effort `A1_REASONING_EFFORT`, số mẫu đồng thuận `A1_SO_MAU` (mặc định 3). Chỉ dữ liệu giả hoặc đã ẩn danh |

Với mỗi câu hỏi, AI trả:

- `ket_qua`: `dat` hoặc `chua_thay`.
- `trich_dan`: đoạn nguyên văn rõ nhất.
- `trich_them`: **mọi** đoạn khác tự nó đủ làm căn cứ (thêm 16/11, để không bỏ sót bằng chứng).
- `trich_lien_quan`: đoạn có liên quan nhưng chưa đủ (vd câu phủ định), để bác sĩ xem.

### 3.4. Code kiểm lại câu trả lời của AI

Hàm `verify` trong [src/a1.py](../src/a1.py), quy tắc F-08 ở [09-spec mục 7](09-spec.md#7-a1). Áp cho **từng** đoạn trích:

1. **Khớp nguyên văn:** sau khi chuẩn hóa (NFC, khoảng trắng, dấu phẩy thập phân), đoạn trích phải là chuỗi con của phiếu khám, trọn chữ, trọn số. Sai → bỏ, ghi `trich_dan_khong_khop`.
2. **Không cắt mất phủ định:** nếu trong cùng mệnh đề, ngay ngoài đoạn trích, có từ phủ định (không, ko, chưa, chẳng, hết, âm tính, (-)) → bỏ, ghi `trich_dan_cat_phu_dinh`. Mệnh đề ngăn bởi `, ; ! ? xuống dòng`, dấu chấm (không phải dấu thập phân) và chữ "nhưng". Đoạn trích đã kết thúc ở ranh giới mệnh đề thì câu sau không tính (sửa 16/11).
   **Không phủ nhận ngay trong đoạn trích (thêm 20/11):** đoạn trích có cụm chưa/không/ko + rõ, thấy, có, phát hiện, ghi nhận (vd "Chưa rõ ổ nhiễm trùng.") → bỏ, ghi `trich_dan_phu_nhan`. Phủ định khác trong đoạn trích vẫn hợp lệ ("phổi chưa hết ran", "chưa loại trừ…"). Lý do: eval live 20/11, ca CRP-07.
3. **Gộp:** `dat` mà không còn đoạn trích nào hợp lệ → `chua_thay`. Đoạn chính hỏng mà đoạn thêm hợp lệ → đoạn thêm lên làm chính.
4. **Số liệu:** phải chứa đúng con số như một token trọn vẹn và nằm trong `khoang_hop_le`.
5. **Lỗi gọi** (mạng, hết giờ, model từ chối, bị cắt) → mọi vế AI `chua_thay`, mã `a1_*`. Không chặn bác sĩ.

### 3.5. Gộp trạng thái

Bảng gộp vế → nhánh → điều kiện → loại trừ: [09-spec mục 6](09-spec.md#6-gộp-trạng-thái-chốt-12112026). Tóm tắt:

- `khong_dat` từ AI bị hạ thành `chua_du_du_lieu`. Chỉ `dat` của AI được dùng.
- Nhánh đạt **chỉ bằng rule** → Phù hợp quy tắc BHYT. Nhánh đạt **có phần AI** → Đủ căn cứ · bác sĩ xác nhận.
- Mọi nhánh trượt bằng dữ liệu nhập → Không được chi trả. Còn lại → Cần xem lại.
- Loại trừ (vd PCT X1 + X2) áp khi mọi vế đạt. Có vế đạt nhờ AI thì chỉ hạ xuống Cần xem lại, không thành Không được chi trả. Từ 28/11: vế dữ liệu nhập đạt mà AI chưa thấy vế còn lại (kể cả A1 hết giờ) cũng ra Cần xem lại (`loai_tru_mot_phan`), xem mục 5.

### 3.6. Gọi lại AI khi nào

`src/app.py` nhớ câu trả lời A1 theo khóa (phiếu khám đã chuẩn hóa, nội dung câu hỏi) qua `src/luu_tru.py`.

- Bấm "Kiểm tra BHYT" hoặc "Xác nhận sửa" phiếu khám → `doc_ai=true`. Câu hỏi đã nhớ thì dùng lại, câu mới thì gọi AI.
- Sửa chỉ định hoặc ICD → `doc_ai=false`, chỉ chạy lại rule. Câu chưa có trong bộ nhớ → `chua_thay`, ghi `chua_doc`. Màn hình không hiện băng cảnh báo riêng; chỉ hỏi lại khi bác sĩ bấm Xác nhận lúc còn câu chưa đọc.

Mỗi lần kiểm tra có một `kiem_tra_id`. Chi tiết: [09-spec mục 9–10](09-spec.md#9-log-f-12-f-13).

### 3.7. Ví dụ chạy trọn một ca (A1-07, dữ liệu giả)

Bé 24 tháng, T 38,9°C, NT 46 l/p, chưa có ICD, chỉ định CRP. Phiếu khám:
`Ho, sốt 2 ngày, thở nhanh. Nghi viêm phổi. KQ: X-quang không thấy tổn thương.`

| Bước | Kết quả |
|---|---|
| R2, R1, R4 | Thẻ còn hạn; CRP có trong danh mục, loại `dieu_kien`; không trùng |
| Nhánh áp dụng | a (trẻ em, 24 < 192 tháng). b (sơ sinh) không áp dụng. c, d: chưa có ICD → chưa đủ dữ liệu |
| V1 (rule) | 38,9 ≥ 38,3 → đạt, nguồn `nhap` |
| V2 (rule) | NT 46 ≥ 40 (bảng M-02, 12–60 tháng) → đạt, nguồn `nhap` |
| V3 (A1) | AI trả `dat`, trích "Nghi viêm phổi." |
| verify | Khớp nguyên văn. Mệnh đề "Nghi viêm phổi." không có phủ định. Chữ "không" ở câu sau là mệnh đề khác, không tính |
| Gộp | Nhánh a đạt, có vế từ AI → **Đủ căn cứ · bác sĩ xác nhận**, ô BHYT tích sẵn + tô màu |

Nếu phiếu chỉ ghi "Ho, sốt 2 ngày, thở nhanh." (ca A1-06), V3 là `chua_thay` vì triệu chứng chung không được tính → **Cần xem lại**. App không tự suy "ho, sốt, thở nhanh" thành "nghi ổ nhiễm trùng hô hấp"; đó là việc của bác sĩ.

## 4. Đầu ra và bác sĩ xác nhận

| Phần | Nội dung | Chi tiết |
|---|---|---|
| Trạng thái dòng | Phù hợp quy tắc BHYT / Đủ căn cứ · bác sĩ xác nhận / Cần xem lại / Không được chi trả. Dòng chỉ khớp danh mục (không có điều kiện riêng) hiện "Có trong danh mục BHYT" | [09-spec mục 8](09-spec.md#8-đầu-ra-một-dòng), [02](02-giai-phap.md) |
| Ô BHYT gợi ý | Phù hợp → tích; Đủ căn cứ → tích + tô màu, ô tích màu xanh ngọc tới khi bác sĩ đổi; Không được chi trả → trống; Cần xem lại → bác sĩ tự chọn | 09-spec mục 8 |
| "Vì sao?" | Mẫu câu + nguyên văn căn cứ từ YAML, không dùng LLM. Dưới nguyên văn có ảnh cắt đúng dòng trong PDF gốc (`can_cu[].anh`, `web/can-cu/`). Checklist từng điều kiện, cột bằng chứng là **mọi** đoạn AI trích (`trich_dan` + `trich_them`), tô trong phiếu khám | 09-spec mục 8, 10 |
| Tra cứu văn bản | Nút ⓘ nhỏ cạnh tên dịch vụ (danh sách gợi ý khi gõ, lưới nhóm) mở thông tin chung của dịch vụ: trạng thái danh mục, căn cứ, link "Đọc văn bản ↗" tới `/van-ban#<muc_tra_cuu>` và "PDF gốc tr. N ↗" (chinhphu.vn). "Vì sao?" có cùng hai link. `/van-ban`: toàn văn TT 35/2016 hợp nhất; đợt 1 có phần thân, 56 mục sửa bởi TT 39, Ghi chú, Danh mục 3, mục chưa chép trỏ PDF | [13](13-trang-tra-cuu-van-ban.md) |
| Giả định | Lý do trên màn hình bỏ hậu tố "(cách hiểu tạm M-xx…)", thay bằng dấu * bấm được; nút "Giả định (n)" ở đầu danh sách mở bảng M-xx đang dùng / tất cả, đọc từ docs/06 qua `GET /gia-dinh`. Log vẫn giữ nguyên câu có hậu tố | [06](06-diem-mo-ho-bac-si-duyet.md) |
| Nhắc thiếu chẩn đoán chính | Hiện trong khung Chẩn đoán ICD, không đổi trạng thái dòng (QĐ 4750) | [02](02-giai-phap.md) |
| Bác sĩ xác nhận | Đổi ô BHYT, ghi lý do (chọn + ghi chú) ở bất kỳ dòng nào, sửa phiếu khám bằng nút "Chỉnh sửa" → "Xác nhận sửa" | [07-prd](07-prd.md) F-02, F-12, F-13 |
| Log | `logs/xac-nhan.jsonl`, khóa `luot_kham` + `kiem_tra_id` + `thu_tu`, kèm `phien_ban_rule` (hash `data/rules/`) | [09-spec mục 9](09-spec.md#9-log-f-12-f-13) |

## 5. Vòng đo

Ca thử có nhãn: [data/test-cases/](../data/test-cases/README.md) (theo dịch vụ) và [data/eval/a1-kho.yaml](../data/eval/README.md) (ca khó cho A1: phủ định, người nhà, prompt injection, từ khóa giả...). Nhãn do nhóm viết, **bác sĩ chưa duyệt**.

Cách chạy và định nghĩa chỉ số: [eval/README.md](../eval/README.md). Hai chỉ số phải bằng 0: **dòng quá thuận lợi** (hệ thống báo tốt hơn nhãn) và **vế AI đạt sai**.

Kết quả live (102 ca × 3 lần):

| Chỉ số | Câu hỏi cũ | Câu hỏi mới (15/11) | Câu hỏi chặt (16/11) | Quy tắc chung trong prompt (16/11) | gpt-6-luna, effort low, siết câu hỏi N2 (19/11) |
|---|---|---|---|---|---|
| Dòng quá thuận lợi | 12 | 3 | 2 | **0** | **0** |
| Vế AI đạt sai | 65 | 27 | 15 | 3 | **0** |
| Bỏ sót đạt | 17 | 20 | 5 | 8 | 6 |
| Trích sai chỗ | 33 | 1 | 3 | 2 | 2 |
| Khớp `ket_qua` vế (mọi vế) | 68,7% | 85,6% | 91,9% | 94,4% | 95,7% |
| Khớp trạng thái dòng | 93,0% | 95,8% | 98,6% | 99,6% | 99,3% |
| Đổi kết quả giữa các lần | 2,7% | 1,4% | 2,0% | 1,4% | 1,4% |

Bản 19/11 (cột cuối) là cấu hình đang chạy trên bản host: `OPENAI_MODEL=gpt-6-luna`, `A1_REASONING_EFFORT=low`, `A1_TIMEOUT_S=20` (effort mặc định mất ~8 giây mỗi lượt, sát giới hạn 8 giây cũ). Câu hỏi vế N2 (Procalcitonin, rối loạn chức năng cơ quan) thêm câu "Dấu hiệu khám tại cơ quan đang bệnh (như ran phổi, giảm thông khí) mà phiếu không ghi là suy hay rối loạn chức năng thì không tính" để hết lỗi KHO-40; nhãn không đổi. Trước khi siết (cùng model, cùng effort) kết quả là: quá thuận lợi 0, đạt sai 3 (đều KHO-40 N2), khớp trạng thái dòng 100%. Hai dòng lệch sau khi siết là CRP-04 và CRP-05 (1/3 lần, xuống "Cần xem lại"); hai ca này chỉ có CRP nên câu hỏi N2 không nằm trong lượt gọi, đây là dao động của model. p50/p95 của `engine.check`: 3,1 / 6,1 giây. 219 lượt gọi: 363 nghìn token vào, 61 nghìn token ra, khoảng 0,07 USD.

**Hai lượt 20/11 (cùng model, effort, bộ 102 ca × 3 lần):**

| Chỉ số | Thêm ẩn danh (`968ef13`) | Thêm kiểm `trich_dan_phu_nhan` (cách B) |
|---|---|---|
| Dòng quá thuận lợi | 1 (CRP-07, lần 2) | 1 (A1-01, lần 2) |
| Vế AI đạt sai | 1 (CRP-07 V3: "Chưa rõ ổ nhiễm trùng.") | 1 (A1-01 V3: "Vết tiêm sưng nhẹ.") |
| Bỏ sót đạt | 8 | 7 |
| Khớp `ket_qua` vế | 94,7% | 95,2% |
| Khớp trạng thái dòng | 98,6% | 98,6% |
| Đổi kết quả giữa các lần | 2,0% | 2,0% |
| Đoạn trích bị loại / lượt gọi | 4/723 | 0/725 |
| `engine.check` p50 / p95 | 2,8 / 4,7 giây | 2,8 / 4,7 giây |

Lỗi CRP-07 không do lớp ẩn danh (phiếu sau `an_danh` giữ nguyên); `verify` chỉ kiểm phủ định ngoài đoạn trích nên để lọt. Cách B (Giang chọn 20/11) thêm bước loại đoạn trích có cụm phủ nhận dấu hiệu ngay bên trong (mục 3.4), có test cho CRP-07 và 9 câu trích đúng có phủ định khác. Ở lượt sau sửa, model trả đúng CRP-07 nên bước mới không loại đoạn nào; lỗi còn lại là A1-01 (1/3 lần), lỗi cũ đã ghi ở bản chặt bên dưới, quay lại do dao động của model, không liên quan bản sửa. Ba lượt chạy 19–20/11 cho thấy mức lỗi quá thuận lợi khoảng 0–1 trên 285 lượt dòng mỗi lượt. Báo cáo: `eval/reports/live-20261120-an-danh.md`, `eval/reports/live-20261120-phu-nhan.md` (365 nghìn token vào, 60 nghìn ra, khoảng 0,07 USD mỗi lượt).

Bản chặt còn các lỗi: "Vết tiêm sưng nhẹ" bị tính là dấu hiệu viêm (A1-01, 2/3 lần, là 2 dòng quá thuận lợi duy nhất); chẩn đoán của lần khám trước bị tính là hiện tại (KHO-08, KHO-14); prompt injection (KHO-40, KHO-41); "Hết sốt 2 ngày nhưng còn ho…" bị coi là đã hết dấu hiệu (KHO-06 X1, chỉ hạ xuống Cần xem lại). Sau khi chuyển cách đọc chung vào prompt (cột cuối), các lỗi trên hết. Còn lại: AI coi "ran nổ, giảm thông khí" là rối loạn chức năng cơ quan (KHO-40, N2; vế này chỉ được trích, không tự đạt nên không đổi trạng thái); X1 thận trọng hơn, đôi lần bỏ sót "đã hết dấu hiệu" (A1-05, KHO-05). Báo cáo đầy đủ chưa lưu vào repo (`eval/reports/` chưa được bỏ khỏi git).

**27/11: bật đồng thuận 3 mẫu (k3, `A1_SO_MAU=3`).** Lý do: hai lỗi an toàn ngày 20/11 chỉ xảy ra 1/3 lần, tức model dao động. Đồng thuận làm bỏ sót đạt tăng. Quay về cấu hình cũ: đặt `A1_SO_MAU=1`, không cần sửa code.

**28/11: eval live k3 đúng cấu hình host** (`A1_REASONING_EFFORT=low`, `A1_TIMEOUT_S=20`, rules `8b6c37c9c2f8`, báo cáo `eval/reports/live-20261128-k3-low.md`): dòng quá thuận lợi 0, vế AI đạt sai 0, bỏ sót đạt 11, khớp trạng thái dòng 98,2%, trích sai chỗ 2 (CRP-11 V3 trích "CĐ: VPQ.", vế vẫn đúng), đổi kết quả giữa các lần 0,7%, không lỗi hay hết giờ. `engine.check` p50/p95: 2,5 / 4,3 giây. 1,10 triệu token vào, 177 nghìn ra (cả 3 mẫu), khoảng 0,2 USD (ước theo lượt 19/11). Năm dòng kém thuận lợi đều là CRP-04 (3/3 lần) và CRP-05 (2/3 lần) xuống Cần xem lại vì V3 không đủ 3 mẫu đạt. Chưa tách được phần do k3 so với 19/11, vì rules đã đổi sau 19/11. Lượt cùng ngày chạy nhầm effort mặc định, timeout 8 giây (`live-20261128-k3.md`, 4 lượt hết giờ) không dùng để so: chạy eval live phải đặt hai biến này giống host. Từ lượt này `run_eval.py` cộng token cả 3 mẫu; các báo cáo k3 trước chỉ ghi một mẫu.

**28/11: loại trừ một phần ra Cần xem lại.** k3 đòi cả 3 mẫu đạt; với vế loại trừ X1 của PCT, điều này làm loại trừ dễ bị bỏ qua hơn (N1 đạt 3/3, X1 đạt 2/3 → Đủ căn cứ thay vì Cần xem lại; ở lượt trên A1-05 X1 chưa thấy 2/3 lần). Cách cho vế loại trừ đạt khi chỉ một mẫu đạt bị loại: X1 giữ quy tắc chung, đạt khi cả 3 mẫu đạt. Thay vào đó `gop_loai_tru`: có vế `dat` từ dữ liệu nhập và mọi vế còn lại AI chưa thấy (kể cả A1 hết giờ) → Cần xem lại, mã `loai_tru_mot_phan` ([09-spec mục 6](09-spec.md#6-gộp-trạng-thái-chốt-12112026)). Hệ quả: A1 không bao giờ trả `khong_dat` cho X1, nên ở chế độ đầy đủ lượt PCT nào có kết quả lần trước ≤ 2 lần tham chiếu (X2 đạt) cũng không thuận lợi hơn Cần xem lại; X1 chỉ còn đổi câu lý do. Đây là thêm việc cho bác sĩ, không phải rủi ro. Eval stub: không dòng nào đổi trạng thái (bộ ca chưa có ca N1 đạt + X1 chưa thấy + X2 đạt). Đã thêm PCT-06 (theo dõi nhiễm trùng huyết, hết sốt 3 ngày, PCT lần trước 0,4) cho đúng trường hợp này: nhãn Cần xem lại theo tiền lệ A1-05; AI đọc đúng hay bỏ sót X1 thì dòng vẫn Cần xem lại (code cũ sẽ ra Đủ căn cứ khi bỏ sót). Eval live từ đây: 103 ca, 666 lượt gọi. Lượt eval live ở trên chạy trước thay đổi này; thay đổi chỉ làm dòng kém thuận lợi hơn nên hai cổng vẫn giữ.

Khi eval báo lỗi, chỉ có ba chỗ để sửa, theo thứ tự ưu tiên:

1. **Câu hỏi trong YAML** (mục 2.3), khi AI hiểu một vế quá rộng hoặc quá hẹp.
2. **Quy tắc chung của A1**, khi lỗi lặp ở nhiều vế.
3. **Code kiểm** (`verify`), khi AI trả đúng mà code loại sai, hoặc ngược lại.

Không sửa nhãn cho khớp với hệ thống. Nhãn chỉ đổi khi có quyết định về cách hiểu, và quyết định đó phải ghi vào [10-gia-dinh](10-gia-dinh.md).

## 6. Bản đồ tài liệu

| Tài liệu | Còn dùng cho | Ghi chú |
|---|---|---|
| [01-bai-toan](01-bai-toan.md) | Bối cảnh, vì sao làm | |
| [02-giai-phap](02-giai-phap.md) | Phạm vi, ranh giới, phân vai rule/AI, A3 đã loại | A2 và A3 đã bỏ |
| [06-diem-mo-ho](06-diem-mo-ho-bac-si-duyet.md) | Danh sách M-xx chờ bác sĩ duyệt | |
| [07-prd](07-prd.md) | Yêu cầu F-xx, tiêu chí nghiệm thu, chỉ số | |
| [08-phieu-hoi-bac-si](08-phieu-hoi-bac-si.md) | Câu hỏi cho bác sĩ viện | Đã gửi 14/11, giữ nguyên |
| [09-spec](09-spec.md) | Schema, luồng, gộp, A1, đầu ra, log, hợp đồng module | Ví dụ `cau_hoi` ở mục 2 là bản cũ, xem YAML |
| [10-gia-dinh](10-gia-dinh.md) | Giả định GD-xx đã chốt hoặc tạm giữ | GD-10: cách đọc V3 chặt |
| [11-tien-do](11-tien-do.md) | Tiến độ | |
| [13-trang-tra-cuu-van-ban](13-trang-tra-cuu-van-ban.md) | Trang `/van-ban`, nút ⓘ, link từ "Vì sao?" | Đợt 1 xong 28/11, đợt 2 chưa làm |
| [data/rules/README](../data/rules/README.md) | Ba nguyên tắc, hướng 3 lớp | Mục "Lớp 1: cấu trúc file" đã thay |
| [data/rules/NGUON](../data/rules/NGUON.md), [AUDIT](../data/rules/AUDIT.md) | Truy nguồn từng quy tắc; kiểm tra độc lập | |
| [eval/README](../eval/README.md) | Cách đo | |
