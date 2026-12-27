"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def check_office(offices, office_text):
    """Số bưu cục (đếm từ 1) hợp lệ thì trả chỉ số (đếm từ 0); sai thì ValueError."""
    message = "Bưu cục phải từ 1 đến %d" % len(offices)
    try:
        number = int(office_text)
    except (TypeError, ValueError):
        raise ValueError(message) from None
    if number < 1 or number > len(offices):
        raise ValueError(message)
    return number - 1


def check_code(offices, code):
    """Mã dạng VP và 4 chữ số (không phân biệt hoa thường), chưa có ở bưu cục nào; trả mã viết hoa."""
    clean_code = code.strip().upper()
    digits = clean_code[2:]
    is_valid = len(clean_code) == 6 and clean_code[:2] == "VP"
    for char in digits:
        if char not in "0123456789":
            is_valid = False
    if not is_valid:
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    # Mã không được trùng ở MỌI bưu cục, không chỉ bưu cục đang nhận
    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code == clean_code:
                raise ValueError("Mã bưu phẩm đã có: " + clean_code)
    return clean_code


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    office_index = check_office(offices, office_text)
    clean_code = check_code(offices, code)
    time = check_time(time_text)
    office_name, parcels = offices[office_index]
    # Giờ dạng HH:MM nên so sánh chuỗi cũng là so sánh thời gian
    if len(parcels) > 0 and time < parcels[-1][0]:
        raise ValueError("Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (%s)" % parcels[-1][0])
    # Mọi kiểm tra đã qua mới thêm, nên lỗi không làm đổi dữ liệu và bưu cục luôn giữ thứ tự giờ
    parcels.append((time, clean_code))
    return (clean_code, office_name)


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    comparisons = 0
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        # Dấu <= : cùng giờ thì lấy bên left trước
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    # Một bên đã hết: chép phần còn lại của bên kia, không cần so sánh
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return (merged, comparisons)


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    result = []
    total_comparisons = 0
    for _, parcels in offices:
        # Kết quả đang có luôn ở bên left để bưu cục đứng trước được ưu tiên khi cùng giờ
        result, comparisons = merge_two(result, parcels)
        total_comparisons += comparisons
    return (result, total_comparisons)


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start = check_time(start_text)
    end = check_time(end_text)
    if start > end:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    selected = []
    for row in rows:
        if start <= row[0] <= end:
            selected.append(row)
    return selected