# 13. Trang tra cứu văn bản gốc (TT 35/2016 hợp nhất)

*Thiết kế 21/11/2026. Trạng thái: đợt 1 đã làm 28/11/2026, chạy ở máy; lên Vercel do anh Giang quyết (buổi đo Before/After chưa bắt đầu tính tới 28/11). Đợt 2 chưa làm. Chỗ làm khác thiết kế: mục 8.*

## 1. Để làm gì

Bác sĩ đang chỉ định, mở mục "Vì sao?" của một dòng, thấy căn cứ "TT 35/2016/TT-BYT, sửa đổi bởi TT 39/2024/TT-BYT, Danh mục 1 STT 7, tr. 8". Hiện dòng này chỉ là chữ. Bác sĩ muốn **bấm vào để đọc chính thông tư đó dưới dạng chữ sạch**, không phải mở và lật bản PDF scan.

Người dùng: bác sĩ. Việc họ làm trên trang: đọc mục của dịch vụ đang xem trong bối cảnh của thông tư (tiêu đề cột, tỷ lệ thanh toán, các mục bên cạnh, các điều chung ở phần thân).

## 2. Mục tiêu, không làm, thất bại nếu

**Mục tiêu**
- Một trang `/van-ban` chứa toàn văn TT 35/2016 theo bản hợp nhất VBHN 17/VBHN-BYT (31/12/2024): phần thân, Danh mục 1, Danh mục 2, Danh mục 3.
- Căn cứ thuộc TT 35 trong mục "Vì sao?" bấm được, mở trang này ở tab mới và nhảy đúng mục.
- Mỗi mục ghi chữ lấy từ đâu và có link sang PDF gốc đúng trang để đối chiếu.

**Không làm**
- Không tách điều kiện thành nhánh/vế trên trang này (bảng "Kiểm tra từng điều kiện" trong "Vì sao?" đã làm việc đó).
- Không thêm cách hiểu của nhóm, M-xx hay giải thích. Trang chỉ có chữ của văn bản.
- Không chép toàn văn TT 23/2024 Phụ lục 01 (624 trang), QĐ 4750 hay văn bản khác.
- Không có ô tìm kiếm (Ctrl+F của trình duyệt đủ dùng), không lưu lịch sử các bản sửa đổi cũ.

**Thất bại nếu** (kể cả khi chạy được)
- Có một chữ sai so với văn bản mà vẫn hiện như "nguyên văn". Đây là rủi ro chính.
- Hiện một mục chưa được soát lần hai.
- Bấm link làm mất các chỉ định bác sĩ đang nhập trên màn chỉ định.

## 3. Ràng buộc

- **Nguồn chữ:**
  - VBHN 17 (52 trang): lớp chữ là OCR. Phần thân (trang 1–19) đọc được nhưng lác đác lỗi. Bảng Danh mục 1–2 (trang 20–51) **không dùng được**: mất cột trái, chữ vỡ. Danh mục 3 (trang 52) tốt.
  - Phụ lục TT 39/2024 (22 trang): chữ thật, trích được đúng dấu bằng `pdftotext -enc UTF-8`. Gồm 8 mục Danh mục 1 (STT theo TT 35: 1, 2, 4, 5, 7, 10, 11, 12) và 48 mục Danh mục 2, mỗi mục có hai cột STT (STT phụ lục, STT theo TT 35).
  - TT 39 bãi bỏ mục 14 Danh mục 1 và các mục 12, 37, 50 Danh mục 2.
  - TT 35 gốc là bản scan, không có chữ.
- **Chép đúng chữ, kể cả lỗi in của bản gốc** ("ô nhiễm trùng", "36°c"), cùng quy ước với `dieu-kien.yaml` và [data/rules/NGUON.md](../data/rules/NGUON.md).
- **Bản host (Vercel):** `.vercelignore` bỏ `data/van-ban/` (PDF, khoảng 150 MB). File chữ của trang phải nằm ngoài thư mục đó. Link PDF trỏ ra bản trên chinhphu.vn.
- **Đăng nhập:** middleware `_bat_dang_nhap` trong [src/app.py](../src/app.py) chỉ chuyển `/` sang `/dang-nhap`, các đường khác trả JSON 401. Trang này là HTML, nên chưa đăng nhập cũng phải được chuyển sang `/dang-nhap`.
- **Phiên bản rule:** mọi thay đổi trong `data/rules/` đổi `phien_ban_rule` (băm cả thư mục). Thêm trường ở `dieu-kien.yaml` là chấp nhận được. Không sửa prompt hay `cau_hoi`, nên không cần eval live.
- **Buổi đo Before/After** (`src/do_luong.py`, bs01–bs04, mỗi người làm lượt tự tra trước rồi mới dùng công cụ): **chưa bắt đầu** (người dùng xác nhận 21/11). Đợt 1 phải lên Vercel trước buổi đo đầu tiên, để cả 4 người được đo trên cùng một bản. Không cần chặn trang theo tài khoản: link chỉ hiện ở màn công cụ, mà lượt tự tra luôn làm trước.

## 4. Các cách đã cân nhắc

**Phạm vi chữ** (người dùng chọn C):
- A. Chỉ các mục app đang dùng. Gần trùng với "Vì sao?", ít giá trị thêm.
- B. Toàn bộ phụ lục TT 39 (56 mục, chữ thật). Vừa phải, nhưng thiếu phần thân và các mục TT 39 không sửa.
- **C. Toàn văn TT 35 hợp nhất (VBHN 17).** Đầy đủ nhất. Khoảng 68 mục và phần thân phải đọc lại từ ảnh trang, nên khoảng 3–4 giờ, gấp 3 lần B. Chia 2 đợt (mục 6.6) để có giá trị sớm.

**Cách lưu** (người dùng chọn YAML):
- **YAML có cấu trúc.** Link theo STT dễ, và có test bắt nguyên văn trong `dieu-kien.yaml` phải khớp từng chữ với mục ở đây, nên hai nơi không lệch nhau.
- Markdown: dễ đọc, nhưng ô bảng nhiều dòng khó viết, phải thêm thư viện, khó tự kiểm tra.
- HTML viết tay: chữ bị khóa trong HTML, không kiểm tra tự động được.

## 5. Đã chốt

| Quyết định | Ai chốt |
|---|---|
| Người bấm là bác sĩ; mục đích là đọc chữ thay vì xem scan | Người dùng |
| Phạm vi C, chia 2 đợt | Người dùng |
| Lưu bằng YAML | Người dùng |
| Mở ở tab mới (màn chỉ định giữ dữ liệu đang nhập trong bộ nhớ) | Đề xuất của Claude |
| Link PDF sang chinhphu.vn, không đưa PDF lên Vercel | Đề xuất của Claude |
| Căn cứ TT 23 PL01 ngoài phạm vi: giữ chữ như hiện nay, thêm link PDF đúng trang | Đề xuất của Claude |
| Bỏ phần luồng nhánh/vế khỏi trang | Đề xuất của Claude |
| Chỉ hiện mục đã qua 2 lượt soát; mục chưa chép hiện "chưa chép, xem PDF trang N" | Đề xuất của Claude |
| Dòng ghi chú đầu trang: "Bản hợp nhất của Bộ Y tế; khi có khác biệt, áp dụng văn bản gốc." | Đề xuất của Claude |
| Đợt 1 lên host trước buổi đo Before/After; không chặn trang theo tài khoản | Người dùng |
| Đợt 2 lên lúc nào cũng được, kể cả giữa buổi đo: chỉ thêm chữ cho các mục ngoài 4 dịch vụ của ca đo, không đổi link | Đề xuất của Claude |
| Soát chữ thấy `nguyen_van` trong `dieu-kien.yaml` lệch văn bản → dừng, hỏi người dùng, không tự sửa chữ của rule | Đề xuất của Claude |

## 6. Thiết kế

### 6.1. File dữ liệu `data/tra-cuu/vbhn-17-2024.yaml`

Đặt ngoài `data/rules/` để không đổi `phien_ban_rule` mỗi lần thêm chữ, và ngoài `data/van-ban/` để được đưa lên Vercel.

```yaml
van_ban:
  so_hieu: "VBHN 17/VBHN-BYT"
  ngay: "31/12/2024"
  ten: "Thông tư ban hành Danh mục và tỷ lệ, điều kiện thanh toán đối với dịch vụ kỹ thuật y tế thuộc phạm vi được hưởng của người tham gia bảo hiểm y tế"
  hop_nhat: ["TT 35/2016/TT-BYT", "TT 50/2017/TT-BYT", "TT 13/2020/TT-BYT", "TT 39/2024/TT-BYT"]
  pdf:          # khóa = tên ngắn dùng trong mục `nguon`
    vbhn17: { file: data/van-ban/01-dvkt-va-co-so-phap-ly/2024_VBHN-17-2024-BYT_hop-nhat-TT35-2016-DVKT-BHYT.pdf,
              url: "https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/01/17-vbhn-byt.pdf" }
    tt39_pl:  { file: data/van-ban/01-dvkt-va-co-so-phap-ly/2024_TT-39-2024-TT-BYT_phu-luc-danh-muc-1-2_dieu-kien-thanh-toan.pdf,
              url: "https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/11/39-byt-kem.pdf" }

than:                         # phần thân, theo thứ tự trong VBHN 17
  - id: dieu-4                # neo HTML
    tieu_de: "Điều 4. Hướng dẫn thanh toán bảo hiểm y tế"
    noi_dung: |               # giữ xuống dòng ở khoản, điểm
      1. Nguyên tắc thanh toán.
      a) ...
    chu_thich: ["Điểm này được sửa đổi theo quy định tại khoản 1 Điều 1 Thông tư số 13/2020/TT-BYT..."]  # chú thích cuối trang của VBHN
    nguon: { pdf: vbhn17, trang: [5, 6] }

danh_muc:
  - id: dm1
    tieu_de: "DANH MỤC 1. DỊCH VỤ KỸ THUẬT Y TẾ (DVKT) CÓ QUY ĐỊNH CỤ THỂ ĐIỀU KIỆN, TỶ LỆ VÀ MỨC GIÁ THANH TOÁN"
    cot: ["STT", "DVKT/Nhóm DVKT", "Điều kiện thanh toán", "Tỷ lệ, mức giá thanh toán"]
    muc:
      - id: dm1-11            # dm<số danh mục>-<STT theo TT 35>
        stt: 11               # STT theo TT 35 (cột 1 của VBHN 17)
        stt_tt39: 7           # chỉ có khi mục nằm trong phụ lục TT 39
        ten: "Định lượng CRP/CRP hs [Máu]"
        dieu_kien: |
          Chẩn đoán, theo dõi một trong các trường hợp sau đây:
          a) Nghi ngờ có ổ nhiễm trùng, ...
        ty_le: "Thanh toán bằng giá DVKT"   # chỉ Danh mục 1
        sua_doi_boi: "TT 39/2024/TT-BYT"     # văn bản sửa mục này gần nhất, nếu có
        nguon: { pdf: tt39_pl, trang: [8, 9] }   # nơi chép chữ; link PDF trỏ vào đây
        trang_vbhn: [27]                         # vị trí trong VBHN 17
      - id: dm1-14
        stt: 14
        bai_bo: "TT 39/2024/TT-BYT"   # mục bãi bỏ: không có ten/dieu_kien
    chua_chep: { trang_vbhn: [20, 29] }   # đợt 1: còn mục chưa chép → trang hiện một dòng trỏ PDF
  - id: dm2
    ...
  - id: dm3
    muc: [{ id: dm3-1, stt: 1, ten: "HIV genotype giải trình tự gene" }, ...]
ghi_chu: |                    # phần "Ghi chú" cuối Danh mục 2
  1. Đối với dịch vụ kỹ thuật có quy định nhiều điều kiện thanh toán ...
```

Các trường trên là khung. Người làm được thêm hoặc đổi tên khi đọc văn bản thấy cần, miễn là test ở mục 6.5 vẫn chạy được.

### 6.2. Chép và soát chữ

Mỗi mục đi qua hai lượt **độc lập**. Chỉ mục qua cả hai lượt mới được vào file, nên file không cần cờ "đã soát".

1. **Chép.**
   - Mục có trong phụ lục TT 39: lấy từ lớp chữ (`pdftotext -enc UTF-8 -layout`). Bảng 3 cột bị đan dòng khi trích, nên phải ghép lại theo cột rồi so với ảnh trang (`pdftoppm -r 150 -f N -l N`).
   - Phần thân và các mục còn lại của VBHN 17: đọc từ ảnh trang. Chữ OCR chỉ dùng làm gợi ý.
2. **Soát.** Một người đọc khác (phiên agent mới, không thấy lượt 1) so từng mục với ảnh trang, từng chữ. Chỗ lệch thì xem ảnh lần ba để chốt. Chỗ không chốt được thì bỏ mục đó khỏi file, mục đó vẫn ở trạng thái "chưa chép".

Nếu lượt soát thấy `nguyen_van` của 4 dịch vụ trong `dieu-kien.yaml` lệch văn bản: dừng, hỏi người dùng. Không tự sửa chữ của rule, vì sửa sẽ đổi `phien_ban_rule` và đổi thứ bác sĩ đang thấy là "nguyên văn". Lượt đọc thử 21/11 đã thấy mục 11, 104, 109 khớp từng chữ với phụ lục TT 39.

Quy ước chữ: giữ lỗi in của bản gốc. Giữ xuống dòng ở đầu điểm a), b), gạch đầu dòng "-" và "+". Các dòng bị ngắt giữa câu thì gộp lại. Không sửa chính tả, không thêm chữ.

### 6.3. Trang `/van-ban`

- `GET /van-ban` trả HTML, dựng từ YAML ở server (Python, `html.escape`). Neo `id` là HTML thật, nên `/van-ban#dm1-11` nhảy đúng mục mà không cần JS. Mục đang được trỏ tới thì tô nổi bằng CSS `:target`, kèm `scroll-margin-top`.
- **Bố cục:**
  - Đầu trang: số hiệu, tên, các văn bản được hợp nhất, dòng ghi chú về bản hợp nhất.
  - Mục lục: Phần thân · Danh mục 1 · Danh mục 2 · Danh mục 3 · Ghi chú.
  - Phần thân: theo Điều. Chú thích hiện chữ nhỏ ngay dưới Điều.
  - Danh mục 1–2: mỗi mục là một khối. Tiêu đề "Mục 11 (phụ lục TT 39: STT 7) · Định lượng CRP/CRP hs [Máu]". Thân: điều kiện (giữ xuống dòng) và tỷ lệ. Chân: "Sửa đổi bởi TT 39/2024 · Chữ lấy từ phụ lục TT 39/2024, trang 8–9 · [PDF gốc ↗]". Mục bãi bỏ chỉ có một dòng "Đã bãi bỏ bởi TT 39/2024/TT-BYT".
  - Danh mục 3: một bảng STT, tên.
- Link PDF là `url#page=N` (N là trang đầu), mở tab mới.
- Giao diện cùng tông với `web/index.html` (màu, font). Không có header web, không có nút không làm gì (theo quy ước giao diện của dự án).
- Middleware: `/van-ban` chưa đăng nhập thì chuyển sang `/dang-nhap` như `/`.

### 6.4. Link từ màn chỉ định

- Trong `dieu-kien.yaml`, thêm vào mỗi phần tử `can_cu` trường `muc_tra_cuu: dm1-11`. Hiện có 5 dịch vụ:
  - CRP: `dm1-11`
  - PCT: `dm1-12`
  - Doppler tim: `dm2-109`
  - Lập trình máy tạo nhịp: `dm2-104`
  - HbA1c: `dm2-84`

  Engine đã chuyển nguyên các trường của `can_cu` ra (`_can_cu` trong [src/engine.py](../src/engine.py)), nên không phải sửa engine.
- Trong `web/index.html`, hàm `canCu()` và chỗ vẽ `<cite>`:
  - có `muc_tra_cuu` → thêm link "Đọc văn bản ↗" tới `/van-ban#<muc_tra_cuu>`, `target="_blank" rel="noopener"`;
  - căn cứ TT 23 PL01 (có `file`, `trang`) → thêm link "PDF gốc tr. N ↗" sang bản trên chinhphu.vn (`https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/10/23-byt-kem.pdf`).
  - Cách gắn URL cho TT 23 (thêm trường vào YAML, hay bảng tra theo `file` trong JS) để người làm chọn.
- Căn cứ của lời nhắc (QĐ 4750) giữ nguyên.
- **Nút ⓘ** (thêm 28/11 theo yêu cầu người dùng): nút tròn 14px cạnh tên dịch vụ trong danh sách gợi ý khi gõ và trong lưới nhóm. Bấm mở hộp thông tin chung: trạng thái danh mục, "Điều kiện thanh toán: TT 35/2016 (hợp nhất), Danh mục X, mục Y · Đọc văn bản ↗", các căn cứ kèm "PDF gốc tr. N ↗", và dòng "Thông tin chung của dịch vụ, chưa phải kết quả kiểm tra cho bệnh nhân này". Bấm ⓘ không thêm dịch vụ, không tích ô, không đóng danh sách gợi ý. Ẩn trong buổi đo (`body.dang-do`). Dữ liệu lấy từ `GET /danh-muc` (thêm `bhyt`, `nguon`, `diem_mo_ho`, `can_cu`, `muc_tra_cuu`).

### 6.5. Kiểm tra

Thêm `tests/test_tra_cuu.py`:
1. YAML đọc được, `id` không trùng, mỗi `nguon.pdf` có trong `van_ban.pdf`.
2. Mọi `muc_tra_cuu` trong `dieu-kien.yaml` trỏ tới một mục có trong file.
3. **Khớp chữ:** `nguyen_van` của 4 dịch vụ trong `dieu-kien.yaml` bằng `dieu_kien` (và `ty_le` nếu có) của mục tương ứng, sau khi gộp khoảng trắng. `nguyen_van` của PCT có hai đoạn đánh dấu "[Cột Điều kiện thanh toán]" và "[Cột Tỷ lệ, mức giá thanh toán]", phải tách theo các đánh dấu này rồi so từng phần.
4. `GET /van-ban` (đã đăng nhập) trả 200 và có `id="dm1-11"`. Chưa đăng nhập thì chuyển sang `/dang-nhap`.

Trước khi giao: `pytest -q`, `check_rules.py`, eval stub, kiểm cú pháp JS (các lệnh trong CLAUDE.md).

### 6.6. Hai đợt

| Đợt | Nội dung | Xong khi |
|---|---|---|
| 1 | Trang, link, test. Chữ của 56 mục trong phụ lục TT 39 (8 ở Danh mục 1, 48 ở Danh mục 2), mục bãi bỏ, phần thân (VBHN 17 trang 1–19), Danh mục 3, Ghi chú. Mục chưa chép hiện "chưa chép, xem PDF trang N" | Test qua; 4 link từ "Vì sao?" mở đúng mục; mọi chữ đã qua 2 lượt soát; **đã lên Vercel trước buổi đo Before/After** |
| 2 | Khoảng 68 mục còn lại của Danh mục 1–2, đọc từ ảnh VBHN 17 trang 20–51; bỏ dòng `chua_chep` | Danh mục 1 đủ 15 mục, Danh mục 2 đủ 109 mục (tính cả mục bãi bỏ) |

Sau mỗi đợt, cập nhật [docs/12-luong-xu-ly.md](12-luong-xu-ly.md) (một dòng về trang tra cứu) và bảng "File quan trọng" ở README và CLAUDE.md (sửa cả hai bên).

## 7. Để người làm tự quyết

- Tên trường YAML ngoài các trường test dùng; cách đánh dấu chú thích trong phần thân.
- CSS và bố cục chi tiết, trong khuôn khổ mục 6.3.
- Cách gắn URL PDF cho căn cứ TT 23.
- Có viết thêm bước tự so mục TT 39 với lớp chữ PDF hay không (ví dụ so tập từ). Nên làm nếu rẻ.
- Trang đầu và trang cuối chính xác của từng phần trong VBHN 17 (Danh mục 2 bắt đầu ở trang nào chưa xác định).
- Kiểm tra số trang file trên chinhphu.vn có khớp file trong `data/van-ban/` không. Nếu không khớp thì dùng số trang của file trên chinhphu.vn cho link.

## 8. Đã làm đợt 1 (28/11/2026), chỗ khác thiết kế

- **Danh mục 1 lưu theo hàng con:** `hang: [{dieu_kien, ty_le}]` thay cho hai trường `dieu_kien`, `ty_le`. Bảng gốc ghép từng điểm với tỷ lệ riêng (mục 4, 5, 7 có 3–4 cặp), gộp lại sẽ mất cặp nào đi với cặp nào. Trang hiện Danh mục 1 thành bảng hai cột như văn bản.
- **Chép phụ lục TT 39:** tách theo tọa độ dòng của lớp chữ PDF (PyMuPDF) và đường kẻ bảng, không dùng `pdftotext -layout`. Xuống đoạn theo: ký hiệu điểm (a), 1., gạch đầu dòng chữ hoa), dòng hết câu mà dừng sớm so với lề phải, hoặc sang hàng con. Lượt soát so từng mục với ảnh trang.
- **Lỗi in giữ nguyên:** "Bộ Y tể" (VBHN 17 tr. 3), "DVKTcho", "ác tínhHodgkin", "thanh toán bàng giá", dấu chấm thừa có gạch ngang trong bản gốc. Hai chỗ sửa vì lớp chữ PDF làm sai, không phải văn bản sai: "PCR- SSP" → "PCR-SSP" (gạch nối cuối dòng), "131I" → "¹³¹I" (chữ nhỏ trên bị mất).
- **`chua_chep`** là danh sách STT (DM1: 6 mục, DM2: 58 mục). Chưa xác định được trang của từng mục trong VBHN 17, nên dòng "chưa chép" trỏ cả khoảng trang của danh mục (tr. 20–30, 31–51).
- **Khớp chữ rule:** so *chứa* sau khi gộp khoảng trắng, không so bằng, vì điện tim chỉ trích một câu của mục 104.
- **Bản chép và script** nằm ở `data/tra-cuu/chep/` (không lên Vercel):
  - `than/A`, `than/B`: hai lượt chép độc lập trang 1–19, 51, 52 của VBHN 17 theo `than/QUY-UOC.md` (một lượt có OCR làm gợi ý, một lượt chỉ xem ảnh); `ocr/`: lớp OCR làm phiếu thứ ba. So hai lượt: `python data/tra-cuu/chep/so_ab.py data/tra-cuu/chep 1 2 3`.
  - Chỗ hai lượt khác nhau đã chốt bằng ảnh nằm trong `SUA` của `dung_yaml.py`.
  - `tach_tt39.py` (cần PyMuPDF) tách phụ lục TT 39 ra `tt39.json`. Dựng lại YAML: `python -X utf8 data/tra-cuu/chep/dung_yaml.py`; bản dựng lại 28/11 khớp từng byte phần dữ liệu.
  - Đợt 2 chép tiếp vào đây theo cùng quy ước.
- Số trang file trên chinhphu.vn trùng file trong `data/van-ban/` (cùng SHA-256), link dùng số trang của file.
