# Báo cáo tổng hợp 27/11/2026: BHXH Việt Nam so với Trung Quốc, và kiến trúc "sinh rồi lọc"

*Hai câu hỏi: (1) cách vận hành BHXH Việt Nam có giống mô hình Trung Quốc để học hỏi không; (2) kiến trúc generate-then-filter vì sao phù hợp, có xuất hiện ở thị trường Trung Quốc không, Trung Quốc dùng model gì.*

*Cách đọc nhãn nguồn: **[V]** = người nghiên cứu đã mở và đọc trang; **[S]** = chỉ thấy trong đoạn trích kết quả tìm kiếm, chưa mở được trang; **[nội bộ]** = ghi chú trong repo; **[suy luận]** = nhận định của người soạn. Phần Trung Quốc là nghiên cứu mới trong ngày, trước đó repo không có ghi chú nào về Trung Quốc. Danh sách nguồn đầy đủ ở Phụ lục.*

---

## Phần 1. BHXH Việt Nam có "giống" mô hình Trung Quốc không?

### Kết luận: giống một phần. Giả định "giống nên áp dụng rộng rãi" chưa được bằng chứng ủng hộ ở mức đó.

Điều học được từ Trung Quốc **không phụ thuộc** vào việc hai hệ thống giống nhau. Nó nằm ở một điểm: Trung Quốc đã có cảnh báo ngay lúc kê chỉ định và đang chủ trương đẩy kiểm tra từ khâu sau lên khâu trước. Đó là tiền lệ gần nhất cho việc A1 đang làm.

### Bảng so sánh

| Khía cạnh | Trung Quốc | Việt Nam | Đánh giá |
|---|---|---|---|
| **Cách thanh toán** | 91,8% lượt xuất viện nội trú thanh toán theo bệnh (DRG/DIP) năm 2025 [V] | Chủ yếu trả theo dịch vụ; DRG chưa triển khai toàn quốc [V, bài bình luận, không phải văn bản chính thức] | **Không giống.** Khác biệt lớn |
| **Chuẩn dữ liệu quốc gia** | "15 chuẩn mã" bắt buộc từ 3/2021 + bảng kê thanh toán quỹ [V] | XML theo QĐ 130/QĐ-BYT (18/1/2023), sửa bởi QĐ 4750, gửi cổng BHXH [V] | **Giống một phần.** Cả hai có chuẩn quốc gia; phạm vi chuẩn của Trung Quốc rộng hơn |
| **Kiểm tra sau khi gửi hồ sơ** | Thẩm định "trong sự kiện" của cơ quan bảo hiểm + thanh tra đột xuất (飞行检查) [V] | Giám định tự động theo rule + giám định chủ động tại chỗ [nội bộ] | **Giống** ở dạng chung |
| **Độ trễ phản hồi** | Bệnh viện phàn nàn phản hồi trễ 4–5 tháng [S, Yicai] | Khoảng 1–5 tháng qua quyết toán quý [nội bộ, suy luận] | **Giống**, nhưng nguồn Trung Quốc ở mức đoạn trích |
| **Cảnh báo lúc kê chỉ định** | Có, chính thức, nền tảng quốc gia, miễn phí cho cơ sở khám chữa bệnh, công bố tỷ lệ kết nối [V] | **Chưa tìm thấy nguồn** (tìm "cảnh báo" chỉ ra cảnh báo an toàn thuốc). Chưa thấy bằng chứng, chưa phải đã chứng minh là không có | **Không có bằng chứng ủng hộ** |
| **Nguồn điều kiện thanh toán** | Danh mục thuốc thống nhất toàn quốc; danh mục dịch vụ kỹ thuật **khác nhau theo tỉnh**, danh mục dịch vụ quốc gia đầu tiên mới dự thảo [V] | Một danh mục quốc gia kèm điều kiện (TT 35/2016, được nhóm mã hóa trong `data/rules/` [nội bộ]; việc TT 39/2024 sửa gì chưa đọc được, chỉ [S]) | **Khác.** Phía Việt Nam có thể dễ mã hóa hơn [suy luận] |
| **Cấu trúc đơn vị chi trả** | Hai quỹ chính (người lao động; dân cư thành thị-nông thôn), thống nhất cấp địa cấp thị; Cục Bảo hiểm Y tế Quốc gia giám sát [S] | Chưa kiểm chứng trong đợt này | **Chưa đủ dữ liệu để so** |

### Về phía Việt Nam (từ ghi chú trong repo, `research_notes/Đối thủ BHYT tại Việt Nam/bhxh-giam-dinh.md`)

- Giám định điện tử từ 2017; cổng XML từ 24/6/2016. Số rule tự động: "hơn 300" (2022) và "175" (một đoạn trích) mâu thuẫn nhau, chưa đối chiếu được [nội bộ].
- 2018 đến giữa 2022: giám định giảm chi 5.922 tỷ đồng, trong đó giám định tự động chỉ ~17%, giám định chủ động (người làm) ~83% [nội bộ, đã kiểm].
- Rule tự động chủ yếu kiểm cấu trúc và danh mục (thẻ, mức hưởng, danh mục, giá, trùng lặp, số lượng). Phù hợp lâm sàng do giám định viên đánh giá [nội bộ, suy luận].
- CV 4040/BYT-BH (25/6/2025): gửi dữ liệu theo thời gian thực sau mỗi lượt khám hoặc xuất viện, có thí điểm ký số [nội bộ, đã kiểm]. Việc này rút ngắn khoảng trễ dữ liệu nhưng chưa phải cảnh báo lúc kê.
- Một phòng khám tư ở Đắk Lắk (2024): 92,7% số tiền bị xuất toán đến từ chỉ định kỹ thuật sai quy định [nội bộ, đã kiểm].
- Dữ liệu Việt Nam mà agent tra được trong đợt này là của 2017 (96 rule, 19,2% hồ sơ bị từ chối). Đã cũ; dùng số trong ghi chú nội bộ thay vì số 2017.

### Điều đáng học từ Trung Quốc

1. **Chiến lược "ba lớp phòng thủ"**: nhắc trước (ở bệnh viện), thẩm định trong (ở cơ quan bảo hiểm), giám sát sau (hành chính). Kế hoạch thanh tra 2026–2030 nêu chủ trương đẩy rule đã chín từ khâu sau lên khâu trước [V, gov.cn 13/5/2026].
2. **Cảnh báo lúc "开医嘱" (kê y lệnh)**: kiểm tra điều kiện chi trả (mã dịch vụ so với chẩn đoán, tuổi, kết quả xét nghiệm), liều, đợt dùng, thuốc trùng. Bác sĩ có thể bổ sung căn cứ, chuyển sang tự chi trả, hoặc ghi lý do [V một phần, bài báo ngành 20/10/2026, bị chặn một phần]. Đây gần như đúng luồng của app: Phù hợp / Đủ căn cứ · bác sĩ xác nhận / Cần xem lại.
3. **Rule cho trẻ em đã nằm trong lô rule công khai đầu tiên** (23–26/5/2025): có loại "thuốc và dịch vụ chỉ dành cho trẻ em" cùng loại theo giới tính, hơn 10.000 điểm tri thức [V]. Đây là ví dụ xác thực về điều kiện tuổi được mã hóa thành rule, sát với phạm vi Nhi.
4. **Cho phép triển khai rule tại chỗ**: bệnh viện có năng lực CNTT mạnh được triển khai kho rule trong HIS của mình thay vì dùng nền tảng quốc gia [V].
5. **Cẩn trọng về dương tính giả**: bài báo ngành cảnh báo rule địa phương bị áp nhầm cho bệnh nhân khác tỉnh. Coi kết quả là gợi ý, bác sĩ quyết định [V một phần].

Số liệu về quy mô Trung Quốc (để hình dung, không phải để so trực tiếp): cảnh báo trước đang kết nối 71% cơ sở đến 30/6/2026 (92% bệnh viện hạng ba, 64% tuyến cơ sở); nửa đầu 2026 có 56,05 triệu lượt cảnh báo liên quan 12,9 tỷ nhân dân tệ; kho rule 2025 khoảng 250.000 rule và điểm tri thức [V, gmw.cn 20/7/2026]. Thanh tra đột xuất nửa đầu 2026 thu hồi 16,35 tỷ nhân dân tệ [S].

### Cảnh báo trước (事前提醒) vận hành thế nào ở kỹ thuật (tra bổ sung 27/11/2026)

Không tìm thấy đặc tả giao diện chi tiết (tên trường), con số độ trễ, hay NLP/LLM ở bước cảnh báo. Các nguồn quốc gia chỉ mô tả kiến trúc ở mức chính sách. Mô tả kỹ thuật cụ thể duy nhất đọc được là một bài của một bệnh viện Sơn Đông (2024), có trước kho rule quốc gia 2025.

- **Rule chạy ở đâu.** Thông báo thí điểm (23/4/2025) nêu ba cách: (a) bệnh viện sửa giao diện **3101 và 3103** để kết nối hệ thống giám sát thông minh của cơ quan bảo hiểm; (b) tự xây hệ thống nhắc riêng; (c) dùng song song cả hai [V, huining.gov.cn]. Mô-đun nằm trên nền tảng thông tin bảo hiểm y tế, miễn phí; bệnh viện lớn có năng lực CNTT được đặt kho rule tại chỗ và nhúng vào HIS [V, gmw.cn 26/5/2025]. Vân Nam đã triển khai lô rule quốc gia số 19 ngay trong phân hệ của tỉnh [V, phần hiển thị, 16/11/2026].
- **Cách HIS gọi vào.** Đặc tả quốc gia là "định điểm y dược cơ quan: giao diện quy chuẩn" bản V1.1.70 (5/2024). 3101 = phân tích trước theo chi tiết (trả nhắc vi phạm lúc đăng ký/kê đơn) [V, bản xem trước Giang Tô 2022]; 3103 = phản hồi trước/trong sự kiện, ghi bác sĩ tiếp tục hay quay lại sửa [S]. Không mở được tệp đặc tả nào, nên **không có tên trường vào/ra**.
- **Mô tả cụ thể duy nhất (Sơn Đông, 2024) [V]:** Webservice JSON; HIS gói thông tin bệnh nhân, lượt khám, y lệnh, phí thành JSON khi bác sĩ **lưu đơn/y lệnh**; máy chủ trả phán quyết JSON; HIS hiện cửa sổ nổi. Lựa chọn tuân thủ hay không và lý do gửi ngược qua giao diện phản hồi. Bài tự mâu thuẫn về cấu trúc: mục 2.1 nói kho rule nằm ở máy chủ tiền tuyến của bệnh viện, mục 3.3 nói mọi y lệnh đi qua mạng riêng bảo hiểm tới máy chủ giám sát, bác sĩ thấy HIS chậm và mất mạng thì không kê được. Đây là mô hình tiền thân của một bệnh viện, không phải thiết kế quốc gia.
- **Đầu vào.** Giới tính, tuổi, chẩn đoán, kết quả xét nghiệm, thông tin bảo hiểm, đối chiếu với kho tri thức lâm sàng, bảo hiểm, dược [V, Sơn Đông]. Bài báo ngành 20/10/2026 liệt kê thêm mã, loại thanh toán, cân nặng, chức năng gan thận, tiền sử dị ứng, thuốc dùng kèm, giờ dừng y lệnh gốc [V]; đây là bài giải thích, không phải đặc tả. Các nguồn không thống nhất việc có đọc kết quả xét nghiệm không; nó phụ thuộc HIS gửi gì.
- **Chỉ đọc trường có cấu trúc, bỏ sót ghi chú tự do: có nguồn nói thẳng.** Yicai (16/10/2026) viết hệ thống chỉ đọc trường có cấu trúc và bỏ sót ghi chú; một bác sĩ tim mạch bị cảnh báo lặp lại với thuốc suy tim vì **trường chẩn đoán bị bỏ trống**, dù ghi chú và siêu âm đã hỗ trợ chẩn đoán [V, yicai.com/news/103395988.html]. **Không nguồn nào nhắc NLP hay LLM ở bước này.** Một bài chỉ thấy ở dạng đoạn trích cho rằng chỉ khoảng 60–70% rule tính toán được; rule cần phán đoán lâm sàng chủ quan bị loại [S].
- **Bác sĩ thấy và làm được gì.** Cửa sổ nổi nêu mục vi phạm và lý do; bác sĩ xóa y lệnh hoặc tiếp tục kèm lý do viết tay, không có lý do thì vẫn tính là vi phạm, và kết quả gửi cho thẩm định viên [V, Sơn Đông]. Với mục giới hạn chi trả: bổ sung căn cứ hoặc chuyển tự chi trả; với liều: chỉnh hoặc ghi lý do giữ nguyên [V, bài báo ngành]. Ba mức hành động: nhắc, cảnh báo, chặn [V, nhsa.gov.cn 20/7/2026]; theo Yicai, cục nói cảnh báo không phải chặn cứng và phạm vi chi trả không giới hạn việc dùng thuốc lâm sàng, bệnh nhân có thể tự chi trả [V]. Vân Nam: nếu bác sĩ bỏ qua cảnh báo, phần vượt bị chuyển tự chi trả **lúc quyết toán**, không phải lúc kê (khoảng 2,138 triệu đơn từ 12/2023) [V, phần hiển thị].
- **Dương tính giả và phàn nàn** [V, Yicai]: bác sĩ đoán trước cảnh báo và viết bệnh án sao cho qua; gánh nặng ghi chép lớn; dùng ngoài chỉ định (off-label) thu hẹp; trường chẩn đoán trống gây cảnh báo sai (ở trên). Thông báo thí điểm yêu cầu tránh "nhiễu không cần thiết" và báo số lượt, số tiền, tỷ lệ tuân thủ [V].
- **Cấu trúc kho rule.** Khung 1.0 (15/5/2023): ba phụ lục, đoạn trích nói 79 rule chia 30 chính sách, 28 quản lý, 21 y học [S; không mở được phụ lục]. Lô đầu 2025: 5 loại rule, hơn 10.000 điểm tri thức [V]. Điều kiện giới hạn chi trả (限定支付) được mã hóa thế nào: **không tìm thấy**. Đoạn trích nói rule chỉ định đi kèm phụ lục Excel ghép mã thuốc với điểm tri thức [S]. Không có định nghĩa mã rule.
- **Nhà cung cấp HIS (Wonders, Neusoft, Creative Hispace...): không tìm thấy trang kỹ thuật nào.** Chỉ thấy một đoạn trích về bệnh viện Quảng Châu liệt kê "sửa giao diện cảnh báo trước" thành hạng mục tích hợp HIS.

Hàm ý cho dự án:
- Điều Yicai mô tả (điều kiện có trong ghi chú nhưng không có ở trường có cấu trúc) chính là loại ca A1 nhắm tới. Đây là bằng chứng gián tiếp về nhu cầu, không phải bằng chứng A1 giải được.
- Hai điểm vận hành cần học: lý do tiếp tục phải ghi lại và trở thành dữ liệu; và nên tránh làm bác sĩ phải viết bệnh án "cho qua cảnh báo".
- Độ trễ và gián đoạn mạng là rủi ro có thật khi mọi y lệnh phải đi qua dịch vụ ngoài. A1 hiện gọi một lượt cho mỗi lượt khám, nên cần đo thêm.

### Điều không học được hoặc không chuyển sang được

- Nền tảng quốc gia dùng chung, miễn phí, gắn vào hợp đồng với cơ quan bảo hiểm: Việt Nam chưa có tương đương đã kiểm chứng.
- **Động lực DRG/DIP**: bệnh viện Trung Quốc kiểm tra kỹ vì được trả theo ca bệnh. Việt Nam chủ yếu trả theo dịch vụ nên động lực khác.
- Kho rule và bộ mã Trung Quốc; Việt Nam cần danh mục và mã XML riêng.
- **Bằng chứng về hiệu quả của cảnh báo**: không tìm thấy nghiên cứu đo hiệu quả, chỉ có thông cáo báo chí và một bài báo ngành.
- **Thuốc chiếm phần lớn kho rule của Trung Quốc**; dự án hiện chưa làm thuốc (phase 3).

### Chỗ chưa chắc

- "15 chuẩn" thực ra trang đã đọc chỉ liệt kê 14 hạng mục (6 loại danh mục + 8 loại cơ sở/người/chẩn đoán).
- Số thanh tra đột xuất, số nhóm DRG/DIP 3.0, nội dung TT 39/2024 chỉ ở mức đoạn trích.
- Thời điểm hợp nhất hai quỹ dân cư, các nguồn không thống nhất.

---

## Phần 2. Kiến trúc "sinh rồi lọc"

### 2a. Vì sao phù hợp: phù hợp về thiết kế, chưa chứng minh trên A1

Nền tảng bằng chứng nằm ở mục 1 và 1c của [kien-truc-sinh-roi-loc.md](kien-truc-sinh-roi-loc.md). Phần lập luận cho A1:

| Lập luận | Nguồn | Liên hệ với A1 |
|---|---|---|
| **Lớp kiểm sau extractor nâng precision; rule thuần đã có precision cao, LLM thêm recall** | VERGE 2026: hai lớp verifier (khớp chuỗi, rồi LLM judge) nâng precision của extractor trần từ 0,764 lên 0,849 mà recall giữ ~0,70. Riêng baseline luật medspaCy+ConText (một *extractor* khác, không phải verifier của VERGE) đạt P 0,846, R 0,613. Tức pipeline LLM hơn rule thuần chủ yếu ở recall (0,613 → 0,702). Bài không tách phần đóng góp của lớp xác định khỏi LLM judge | `a1.verify` (khớp nguyên văn, cắt phủ định, so số) tương ứng lớp verifier xác định, nhưng VERGE không chứng minh riêng lớp này giữ được bao nhiêu precision |
| **Tín hiệu kiểm phải đến từ ngoài model** | Huang 2023: tự sửa không có tín hiệu ngoài thường không tăng, có lúc giảm | Critic cùng model là giả thuyết yếu; `verify` bằng code là tín hiệu ngoài |
| **Gắn trích dẫn rồi cắt mục không có căn cứ** | Gero 2023: Evidence + Prune bỏ mục không có căn cứ, tăng precision; Omission tăng recall nhưng giảm precision. Khớp chuỗi chính xác chỉ là cách *chấm* F1; Evidence và Prune do chính LLM làm (tự kiểm) | A1 giữ cấu trúc của Gero nhưng chuyển bước Prune sang code xác định (`a1.verify`). Huang 2023 gợi ý tín hiệu ngoài model là lựa chọn chắc hơn tự kiểm |
| **Lỗi nằm ở khâu trích dẫn, không phải khâu đọc** | Verifiable by Construction 2026 *(tóm tắt)* | Củng cố việc kiểm trích dẫn bằng code |
| **Ép schema ít hại tác vụ phân loại** | Tam 2024: ép JSON hại suy luận nhưng DDXPlus (phân loại) lại được lợi | A1 là đọc và trích, gần phân loại; ít khẩn hơn các thử nghiệm khác |
| **Judge khắt khe, đánh đổi recall** | Merge-conflict judge 2026: precision 100%, recall 64,6% | Cùng triết lý "AI nói không → chưa đủ dữ liệu, không bao giờ Không được chi trả" |

**Giới hạn phải nói rõ:**
- Mọi bằng chứng bằng **tiếng Anh**; không bài nào thử trên văn bản tiếng Việt, và không bài nào có bước "trích dẫn nguyên văn + code kiểm lại" giống `a1.verify` ở dạng đầy đủ.
- Jung 2024 và Merge-conflict 2026 ở miền khác (chat, mã nguồn); chỉ cho ý tưởng, không chứng minh gì cho A1.
- Gero và VERGE gần nhất, nhưng VERGE chỉ có một cơ sở, một lần chạy, một người gán nhãn. Không trích con số "+0,056" của Gero khi chưa mở lại bài (tính từ Bảng 2 ra ≈0,035).
- **Chưa có lần chạy local nào** trên A1. Bộ test 102 ca là dữ liệu nhóm tự dựng, chưa có bác sĩ duyệt nhãn, chỉ khoa Nhi.

### 2b. Có xuất hiện ở thị trường Trung Quốc không?

**Mẫu đầy đủ (LLM trích dẫn nguyên văn từ ghi chú, rồi code xác định kiểm lại từng trích dẫn): không tìm thấy nguồn nào mô tả.** Đây là "không tìm thấy", không phải "không tồn tại".

Đã tìm thấy các mẫu **gần**:

| Mẫu | Ví dụ | Mức bằng chứng | Khác A1 ở đâu |
|---|---|---|---|
| **LLM + rule lai** | Bài ECNU/Wonders (*Displays* tập 91, 1/2026): LLM + rule phát hiện thanh toán ICU bất hợp lý, có "bộ phân biệt đánh giá rule" và "bộ đánh giá tăng độ chính xác" | [V] chỉ tóm tắt, không có số đo | Không nêu cơ chế trích dẫn nguyên văn |
| | Neusoft 添翼: tầng 1 suy luận, tầng 2 đối chiếu đồ thị tri thức và rule kiểm soát chất lượng gồm cả tuân thủ bảo hiểm | [V] bài quảng bá, không có kỹ thuật chi tiết hay kết quả | Không nêu model nền |
| | PKU Third Hospital MRQCS (JMIR Med Inform 2026): rule là chính, LLM bổ trợ, khóa cứng khi xuất viện | [S], hai lần tải đều trống | Kiểm hồ sơ bệnh án, không phải điều kiện bảo hiểm |
| **LLM kiểm LLM** | MMIA (arXiv 2510.07748, Chiết Giang): kiểm toán viên LLM độc lập, lặp với prompt/nhiệt độ/model khác, bất đồng thì chuyển người | [V] | Kiểm bằng LLM, không xác định bằng code |
| **Gắn nguồn khi sinh** | LCDS (arXiv 2507.05319): sinh tóm tắt xuất viện, GPT-4o trả ID câu hỗ trợ, giao diện tô sáng | [V] | Không có code kiểm lại trích dẫn; là tóm tắt, không phải đánh giá bảo hiểm |

Cảnh báo về chất lượng bằng chứng:
- MMIA báo phát hiện lỗi 99,0% so với 78,5% của RAG đơn thuần, nhưng trên **100 ca tổng hợp do GPT-4o sinh có lỗi gài sẵn**, nên rất có thể phóng đại. Con số "giảm 85% token" trong tóm tắt không khớp với số liệu trong bài (khoảng 69%).
- Các sản phẩm quảng cáo "có thể truy vết", "chuỗi chứng cứ" (Unisound, Neusoft, WeDoctor) **không mô tả cơ chế** nên không thể coi là bằng chứng cho mẫu của ta.

**Điểm đối chiếu then chốt:** theo các nguồn đã đọc, nền tảng cảnh báo trước quốc gia chạy bằng rule (các loại rule được liệt kê là giới tính, tuổi, mã dịch vụ so với chẩn đoán) và không có nguồn nào cho thấy nó đọc ghi chú tự do. Yicai (16/10/2026) còn nói thẳng rằng hệ thống chỉ đọc trường có cấu trúc và bỏ sót ghi chú tự do [V]; xem mục "Cảnh báo trước vận hành thế nào ở kỹ thuật" ở Phần 1. Sản phẩm thương mại như Unisound có đọc bệnh án phi cấu trúc và đối chiếu bảng giá, rule thuốc và DRG, nhưng không mô tả cơ chế kiểm trích dẫn. Vậy chỗ A1 làm (điều kiện nằm trong văn bản tự do, kèm trích dẫn kiểm bằng code) chưa thấy được mô tả công khai ở Trung Quốc. Đó là khoảng trống trong nguồn đã đọc, không phải bằng chứng rằng A1 đi đúng hay sai hướng; các hệ thống bên đó có thể đơn giản là chưa công bố.

### 2c. Thị trường Trung Quốc dùng model gì?

| Đối tượng | Model / nhà cung cấp | Nguồn, mức tin cậy |
|---|---|---|
| **Bệnh viện (hạ tầng chung)** | **DeepSeek mã nguồn mở, tự triển khai tại viện**, chiếm ưu thế. Ca đầu ~7–10/2/2025. Ước tính hơn 1.000 bệnh viện trong ~3 tháng | [V] Huxiu 3/6/2025: báo chí, trích dẫn CIO giấu tên. Các con số khác (90 viện hạng ba, 300+ viện, 100+ viện ở 20+ tỉnh) đều [S] |
| | Khảo sát 17 bệnh viện: "tất cả ưu tiên triển khai tại chỗ" | [V] tóm tắt (sciopen, 21/6/2026); bảng phân chia 10 viện cộng lại chỉ ra 9 |
| **Thẩm định bảo hiểm (nhà cung cấp)** | Unisound 山海知医慧保: thắng dự án model bảo hiểm của Giang Tô đầu 2026, **model nền không công bố**. Kết quả (≈450 viện, 2,6 triệu hồ sơ, kiểm soát ≈20% chi phí) là **tự báo của hãng** | [V] qbitai 7/5/2026 |
| | Wonders (卫宁) WiNGPT, dựa trên DeepSeek-R1-32B | [S] báo cáo môi giới; [V] tóm tắt bài ECNU/Wonders |
| | WeDoctor (微医): "agent giám sát", có "model phân tích và kiểm soát rủi ro chi phí" | [V] kết quả là báo cáo của hãng hoặc đối tác; Thiên Tân chưa rõ có phải LLM |
| | Neusoft 东软 添翼 | [V] không nêu model nền |
| **Kiểm soát chất lượng bệnh án** | Huimei (惠每): LLM trên nền ChatGLM, "triển khai riêng, dữ liệu không ra khỏi viện"; tự báo tỷ lệ hồ sơ loại A 75% → 95%, độ chính xác mã trang bìa 78% → 97% | [V] qbitai 26/6/2024; số là **tự báo** |
| **Cơ quan quản lý** | Cục Bảo hiểm Y tế Quốc gia: tài sản chính là kho rule và kho tri thức (~250.000 mục). Không có nguồn nào cho thấy cục dùng LLM để thẩm định. Thông báo 11/2025 về thí điểm thẩm định toàn quy trình nhắc "trí tuệ nhân tạo" và "kho mô hình", không nhắc LLM | [V] gov.cn, huanqiu; năm của thông báo là suy ra |
| **Không tìm thấy** | Qwen cho thẩm định bảo hiểm hay kiểm soát chất lượng (chỉ có hướng dẫn triển khai chung); 医渡; 创业慧康 (chỉ quảng bá) | Ghi rõ là tìm không ra |

**Cỡ model và phần cứng ở bệnh viện Trung Quốc:**
- Ngân sách mua sắm khoảng 400 nghìn đến 1 triệu nhân dân tệ; **32B và 70B phổ biến nhất**; model 671B dành cho bệnh viện đầu ngành [V, Huxiu, trích Lenovo].
- Một CIO bệnh viện hạng ba mua 671B trên H100 (~3 triệu nhân dân tệ) và cho biết bác sĩ "không dám dùng", chủ yếu dùng cho văn bản hành chính [V, giấu tên].
- Cỡ 32B–671B **vượt xa** laptop 6 GB VRAM của ta, nên đây không phải chỉ dẫn chọn model cho đợt thử này. Chúng cho thấy hướng "tự lưu trữ" là thực tế, và cỡ model cần cho phase 3 có thể lớn hơn máy thử.

**Quy định quản lý:**
- Văn bản (通知) của Ủy ban Y tế Quốc gia và các bộ, **国卫办规划发〔2025〕30号** (20/10/2025): yêu cầu "推动医疗卫生领域大模型规范备案" (đăng ký/lưu hồ sơ model y tế), lập danh sách âm tính về an toàn dữ liệu và thông tin cá nhân, giám sát xuyên suốt. Không nhắc triển khai riêng, ảo giác hay truy vết đầu ra [V].
- **Không tìm thấy quy định bắt buộc triển khai tại chỗ.** "Dữ liệu không ra khỏi viện" là thực tiễn và điểm bán hàng của nhà cung cấp, chưa kiểm chứng là yêu cầu pháp lý. Quy định riêng của Cục Không gian mạng (CAC) chưa kiểm.

### Kết luận Phần 2

1. Kiến trúc có cơ sở thiết kế khá tốt từ các bài tiếng Anh; chưa có bằng chứng trên tiếng Việt hay trên A1.
2. Ở Trung Quốc có **mẫu lai LLM + rule** và **LLM kiểm LLM**; **mẫu trích dẫn nguyên văn + kiểm bằng code thì không tìm thấy**. Đừng nói với bên ngoài rằng "Trung Quốc đã dùng kiến trúc này".
3. Model: DeepSeek mã nguồn mở triển khai tại viện là chủ đạo; cơ quan bảo hiểm dùng rule, chưa thấy LLM.

---

## Việc tiếp theo

- **Một lần gọi model local thật** (Ollama, 1 ca) để biết có ép `json_schema` không, có nhận `store`, có bật "thinking" không. Chưa có lần chạy local nào và chưa cài Ollama.
- Thuốc chiếm phần lớn kho rule của Trung Quốc, và dự án để thuốc sang phase 3.
- Nếu muốn dùng Phần 1 ở bên ngoài: kiểm lại các mục **[S]** bằng cách mở nguồn gốc, đặc biệt TT 39/2024 và các số thanh tra.

---

## Phụ lục: nguồn

**Trung Quốc: tổ chức và vận hành**
- [V] 2025 bulletin, 1,331 tỷ người tham gia, 1,0334 triệu cơ sở: https://m.gmw.cn/2026-07/16/content_1304533263.htm (16/7/2026)
- [V] Lệnh số 2 của Cục Bảo hiểm Y tế Quốc gia về hợp đồng định điểm: https://www.gov.cn/zhengce/zhengceku/2021-01/12/content_5579285.htm (12/1/2021)
- [V] Danh mục dịch vụ khám chữa bệnh phân tán theo tỉnh: https://www.chinanews.com.cn/gn/2026/05-28/10630512.shtml (28/5/2026)
- [V] Thông báo 医保办发〔2020〕51号 về "15 chuẩn" (trang chỉ liệt kê 14): https://www.waizi.org.cn/doc/95126.html (20/11/2020)
- [V] 医保发〔2019〕55号: https://www.gov.cn/zhengce/zhengceku/2019-10/08/content_5456436.htm (23/9/2019)
- [V] Diễn giải kế hoạch thanh tra 2026–2030, ba lớp phòng thủ: https://www.gov.cn/zhengce/202605/content_7068653.htm (13/5/2026)
- [V] Giám sát thông minh toàn quốc cuối 2023/2025: https://www.gov.cn/zhengce/202311/content_6915544.htm (16/11/2023)
- [V] Lô rule công khai đầu tiên (5 loại, gồm thuốc và dịch vụ chỉ dành cho trẻ em): https://m.gmw.cn/2025-05/26/content_1304044521.htm (26/5/2025); xác nhận ngày công bố 23/5/2025: https://www.gov.cn/lianbo/bumen/202505/content_7025092.htm
- [V] Cảnh báo trước, tỷ lệ kết nối 71%, 56,05 triệu lượt: https://m.gmw.cn/2026-07/20/content_1304535446.htm (20/7/2026)
- [V một phần] Bài báo ngành về cảnh báo ở bước 开医嘱: https://www.cn-healthcare.com/articlewm/20261020/content-1679012.html (20/10/2026)
- [V] 91,8% DRG/DIP, chi phí nội trú giảm 4,73% / 0,94%: https://www.chinanews.com.cn/jk/2026/09-03/10689518.shtml (3/9/2026)
- [V] Tổng quan hệ thống 2020 về DRG ở Trung Quốc: https://pmc.ncbi.nlm.nih.gov/articles/PMC7017558/ (12/2/2020)
- [S] Phản hồi trễ 4–5 tháng: https://www.yicai.com/news/103387132.html
- [S] Thanh tra đột xuất: https://www.thepaper.cn/newsDetail_forward_31241594 (7/2025); https://www.nbd.com.cn/articles/2026-07-12/4468547.html (12/7/2026)
- [S] DRG/DIP 3.0: https://www.news.cn/fortune/20260907/c15f9a76f9454934aaff69b95c3368bf/c.html (7/9/2026)

**Việt Nam**
- [nội bộ] `research/research_notes/Đối thủ BHYT tại Việt Nam/bhxh-giam-dinh.md` và `quoc-te.md`
- [V] QĐ 130/QĐ-BYT: https://luatvietnam.vn/y-te/quyet-dinh-130-qd-byt-241607-d1.html (18/1/2023; tình trạng hiệu lực cần kiểm trên nguồn chính thức)
- [V] BHXH 2017 (cũ): https://baohiemxahoi.gov.vn/tintuc/Pages/chuyen-doi-so.aspx?CateID=0&ItemID=8761 (12/7/2017)
- [V, bình luận] Cải cách thanh toán ở Việt Nam: https://www.peah.it/2026/05/healthcare-provider-payment-reform-in-vietnam-current-policy-directions-and-potential-solutions/ (25/5/2026)
- Không đọc được: trang TT 39/2024 (403)

**Trung Quốc: kỹ thuật cảnh báo trước (tra bổ sung)**
- [V] Thông báo thí điểm, 3 cách kết nối, giao diện 3101/3103 (23/4/2025): https://www.huining.gov.cn/xxgk/bmxxgk/ylbzj/fdzdgknr/ghjh/art/2025/art_67d13e0297a74d90b216ad0a45cb715a.html
- [V] Trang Cục Bảo hiểm Y tế Quốc gia (20/7/2026): http://www.nhsa.gov.cn/art/2026/7/20/art_14_21497.html
- [V] Bài Sơn Đông về hệ thống tiền thân (Hou, Xiao, Modern Hospital Management, 10/2024): https://cjournal.hep.com.cn/1672-4232/CN/PDF/1160128324761739264
- [V] Yicai, chỉ đọc trường có cấu trúc, phàn nàn của bác sĩ (16/10/2026): https://www.yicai.com/news/103395988.html
- [V, phần hiển thị] Vân Nam, lô rule số 19 (16/11/2026): https://www.cn-healthcare.com/article/20261116/content-788779.html
- [V] Bản xem trước đặc tả Giang Tô, giao diện 3101 (2022): https://max.book118.com/html/2022/0510/6121041031004144.shtm
- [V, chỉ trang bìa] Khung 1.0 (15/5/2023): https://www.gov.cn/govweb/zhengce/zhengceku/202305/content_6874196.htm
- Không mở được: PDF đặc tả giao diện quốc gia, hai PDF Trùng Khánh, Huxiu, tiêu chuẩn T/CIIA 046-2024, phụ lục khung 1.0

**Trung Quốc: AI và model**
- [V] DeepSeek tại bệnh viện (Huxiu): https://m.huxiu.com/article/4420438.html (3/6/2025)
- [V] Khảo sát 17 bệnh viện: https://www.sciopen.com/article/10.1002/hcs2.70068 (21/6/2026)
- [V] Unisound: https://www.qbitai.com/2026/05/413782.html (7/5/2026)
- [V] WeDoctor: https://www.tmtpost.com/7941316.html (3/4/2026)
- [V] Huimei: https://www.qbitai.com/2024/06/158552.html (26/6/2024)
- [V] Neusoft: https://cn.chinadaily.com.cn/a/202605/15/WS6a06b227a310942cc49ac632.html (15/5/2026)
- [V] Văn bản 国卫办规划发〔2025〕30号: https://www.gov.cn/zhengce/zhengceku/202511/content_7047018.htm (20/10/2025)
- [V] "AI+giám sát bảo hiểm" trong kế hoạch 15 năm: https://www.gov.cn/zhengce/202608/content_7078574.htm (19/8/2026)
- [V] ECNU/Wonders (chỉ tóm tắt): https://pure.ecnu.edu.cn/en/publications/rule-augmented-llm-framework-for-detecting-unreasonableness-in-ic/
- [V] MMIA: https://arxiv.org/html/2510.07748v1
- [V] LCDS: https://arxiv.org/html/2507.05319v1
- [V] Baichuan-M2 Plus (hãng tự báo): https://tech.ifeng.com/c/8neuxEpbppl (22/10/2025)
- [S] Wonders WiNGPT: https://pdf.dfcfw.com/pdf/H2_AN202504271663444622_1.pdf
- [S] PKU3 MRQCS (JMIR Med Inform 2026;14:e97456)
- Không mở được: trang PubMed 40272650 (cookie), arXiv 2502.16732, hai trang JMIR

**Bài báo khoa học dùng cho Phần 2:** xem 12 PDF trong [papers/](papers/) và bảng ở [kien-truc-sinh-roi-loc.md](kien-truc-sinh-roi-loc.md), mục 1c.
