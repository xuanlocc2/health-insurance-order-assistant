"""Chọn tài khoản cho đợt thử (MVP, dữ liệu giả): không mật khẩu, bác sĩ bấm nút ở góc phải rồi chọn bs01–bs04 (hoặc bs05, BS Trung).
Không chọn thì là khách ("chung"): không có lịch đo, nên không ghi vào số đo của bs01–bs04.
Cookie chỉ nhớ lựa chọn, không phải bằng chứng danh tính; ai biết tên tài khoản đều chọn được (Giang chấp nhận 28/11)."""

TAI_KHOAN = ("bs01", "bs02", "bs03", "bs04", "bs05")
CHON_DUOC = TAI_KHOAN  # bs05 (BS Trung xem và duyệt ca) chọn được nhưng không có lịch đo, không tính vào số đo
KHACH = "chung"  # trùng luu_tru.TAI_KHOAN_TAM
COOKIE = "tk"
THOI_HAN_S = 2 * 24 * 3600  # Giang chọn 2 ngày (28/11)


def tai_khoan_tu_cookie(gia_tri):
    """Tên tài khoản trong cookie nếu hợp lệ, ngược lại là khách."""
    return gia_tri if gia_tri in TAI_KHOAN else KHACH
