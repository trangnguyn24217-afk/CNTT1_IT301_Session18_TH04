# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Không nhập | Mỗi bưu cục một dòng `k. <tên>: <n> bưu phẩm` | Bưu cục rỗng in `0 bưu phẩm` |
| 2. Nhận bưu phẩm | Số bưu cục (chuỗi số), mã (chuỗi), giờ (chuỗi `HH:MM`) | `Đã nhận <MÃ> tại bưu cục <tên>`; bưu phẩm nằm cuối danh sách bưu cục đó, mã lưu dạng viết hoa | Kiểm tra đúng thứ tự (**Bẫy 4**): `Lỗi: Bưu cục phải từ 1 đến <k>` → `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số` → `Lỗi: Mã bưu phẩm đã có: <MÃ>` → `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00` → `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`. Nhập bưu cục `9`, mã `bad`, giờ `99:99` chỉ báo lỗi bưu cục. Mọi lỗi đều không đổi dữ liệu. |
| 3. Xem bảng kê chung | Không nhập | Các dòng `k. <giờ> \| <mã>` theo giờ tăng dần, rồi `Tổng <n> bưu phẩm, <c> phép so sánh` | **Bẫy 1:** `VP1001` in trước `VP1002` (cùng 07:10). **Bẫy 2:** không bưu cục hoặc mọi bưu cục rỗng thì chỉ in `Tổng 0 bưu phẩm, 0 phép so sánh`. **Bẫy 3:** danh sách từng bưu cục giữ nguyên sau khi in. |
| 4. Khung giờ | Giờ bắt đầu, giờ kết thúc (chuỗi `HH:MM`) | Các bưu phẩm có giờ trong đoạn, tính cả hai đầu, theo thứ tự bảng kê chung | Giờ sai dạng: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`. Khung ngược: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`. Không có bưu phẩm: `Không có bưu phẩm trong khung giờ này`. |
| 5. Thoát | Không nhập | `Tạm biệt!` | — |
| Menu | Lựa chọn (chuỗi) | Chạy chức năng tương ứng | Khác 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Các hàm trộn:

| Hàm | Input | Output |
|---|---|---|
| `merge_two(left, right)` | Hai list `(giờ, mã)` đã xếp theo giờ | `(list mới, số phép so sánh)`; cùng giờ lấy `left` trước |
| `merge_all(offices)` | List `(tên bưu cục, list bưu phẩm)` | `(list mới, tổng số phép so sánh)` |
| `merge_all` với một bưu cục (**Bẫy 2**) | `[("Cầu Giấy", [...])]` | List mới cùng nội dung, không phải chính list của bưu cục; 0 phép so sánh |
| `merge_all` với 20 bưu cục, 40.000 bưu phẩm (**Bẫy 5**) | — | Xong dưới 3 giây (đo thực tế khoảng 0,1–0,2 giây) |

## 2. Luồng chương trình

```
offices = make_offices()
LẶP mãi:
    in menu
    THỬ:
        choice = đọc lựa chọn, bỏ khoảng trắng
        NẾU choice == "1": in từng bưu cục và số bưu phẩm
        NẾU choice == "2": đọc số bưu cục, mã, giờ -> add_parcel -> in "Đã nhận ..."
        NẾU choice == "3": rows, c = merge_all(offices) -> in rows -> in "Tổng n bưu phẩm, c phép so sánh"
        NẾU choice == "4": đọc giờ bắt đầu, giờ kết thúc -> in_window
                           rỗng thì in "Không có bưu phẩm trong khung giờ này", không thì in các dòng
        NẾU choice == "5": in "Tạm biệt!" -> THOÁT vòng lặp
        CÒN LẠI: in "Lựa chọn không hợp lệ, ..."
    BẮT ValueError e: in "Lỗi: " + e        # quay lại menu, không dừng
```

`add_parcel` kiểm tra lần lượt:

```
1. số bưu cục là số nguyên từ 1 đến k           sai -> "Bưu cục phải từ 1 đến k"
2. mã (bỏ khoảng trắng, viết hoa) là VP + 4 số  sai -> "Mã bưu phẩm phải có dạng VP và 4 chữ số"
3. mã chưa có ở bưu cục nào                     sai -> "Mã bưu phẩm đã có: <MÃ>"
4. giờ qua check_time                           sai -> "Giờ phải có dạng HH:MM từ 06:00 đến 21:00"
5. giờ >= giờ bưu phẩm cuối của bưu cục         sai -> "Giờ nhận không được sớm hơn ... (<giờ>)"
6. thêm (giờ, mã) vào cuối bưu cục; trả (mã, tên bưu cục)
```

`main.py` đọc đủ ba ô nhập rồi mới gọi `add_parcel`, nên thứ tự báo lỗi do một chỗ duy nhất quyết định. `bang_ke.py` không gọi `input()`/`print()`, chỉ `raise ValueError(<thông báo>)`. Bước 5 bảo đảm danh sách của mỗi bưu cục luôn đã xếp, là điều kiện để phép trộn đúng.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### 3.1. Giải thuật

`merge_two(left, right)`:

- **B1:** `merged = []`, `comparisons = 0`, `i = 0`, `j = 0`.
- **B2:** khi cả hai bên còn phần tử: tăng `comparisons` thêm 1; nếu `left[i].giờ <= right[j].giờ` thì đưa `left[i]` vào `merged` và tăng `i`, ngược lại đưa `right[j]` và tăng `j`.
- **B3:** một bên đã hết: chép phần còn lại của bên kia (không tốn phép so sánh).
- **B4:** trả `(merged, comparisons)`.

`merge_all(offices)`:

- **B1:** `result = []`, `total = 0`.
- **B2:** với từng bưu cục theo thứ tự trong danh sách: `result, c = merge_two(result, bưu phẩm của bưu cục)`; `total += c`.
- **B3:** trả `(result, total)`.

`merge_two` luôn tạo list mới và chỉ đọc hai list đầu vào, nên dữ liệu bưu cục không bị sửa, và trường hợp một bưu cục cũng trả list mới (trộn `[]` với bưu cục đó, 0 phép so sánh).

### 3.2. Lưu đồ

```mermaid
flowchart TD
    A([merge_all offices]) --> B[result = rỗng, total = 0]
    B --> C{Còn bưu cục chưa trộn?}
    C -- Không --> Z[/Trả result, total/]
    C -- Có --> D[right = bưu phẩm của bưu cục kế tiếp, left = result]
    D --> E[merged = rỗng, c = 0, i = 0, j = 0]
    E --> F{i < len left VÀ j < len right?}
    F -- Đúng --> G[c tăng 1]
    G --> H{giờ left i <= giờ right j?}
    H -- Đúng --> I[thêm left i vào merged, i tăng 1]
    H -- Sai --> J[thêm right j vào merged, j tăng 1]
    I --> F
    J --> F
    F -- Sai --> K[chép phần còn lại của left và right vào merged]
    K --> L[result = merged, total = total + c]
    L --> C
```

### 3.3. Chạy tay trên dữ liệu mẫu

**Lần 1 — trộn `[]` với Cầu Giấy.** Bên trái rỗng nên không so sánh, chép cả ba bưu phẩm.

- Kết quả: `07:10 VP1001, 08:40 VP1004, 10:05 VP1007`
- Phép so sánh lần này: 0. **Tổng: 0.**

**Lần 2 — trộn kết quả với Hà Đông** `[07:10 VP1002, 09:00 VP1005]`.

| # | left[i] | right[j] | `<=`? | Lấy |
|---|---|---|---|---|
| 1 | 07:10 VP1001 | 07:10 VP1002 | Đúng (cùng giờ) | VP1001 |
| 2 | 08:40 VP1004 | 07:10 VP1002 | Sai | VP1002 |
| 3 | 08:40 VP1004 | 09:00 VP1005 | Đúng | VP1004 |
| 4 | 10:05 VP1007 | 09:00 VP1005 | Sai | VP1005 |
| — | right hết | | | chép VP1007 |

- Kết quả: `07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 09:00 VP1005, 10:05 VP1007`
- Phép so sánh lần này: 4. **Tổng: 4.**

**Lần 3 — trộn kết quả với Long Biên** `[06:55 VP1003, 08:40 VP1006, 11:30 VP1008]`.

| # | left[i] | right[j] | `<=`? | Lấy |
|---|---|---|---|---|
| 1 | 07:10 VP1001 | 06:55 VP1003 | Sai | VP1003 |
| 2 | 07:10 VP1001 | 08:40 VP1006 | Đúng | VP1001 |
| 3 | 07:10 VP1002 | 08:40 VP1006 | Đúng | VP1002 |
| 4 | 08:40 VP1004 | 08:40 VP1006 | Đúng (cùng giờ) | VP1004 |
| 5 | 09:00 VP1005 | 08:40 VP1006 | Sai | VP1006 |
| 6 | 09:00 VP1005 | 11:30 VP1008 | Đúng | VP1005 |
| 7 | 10:05 VP1007 | 11:30 VP1008 | Đúng | VP1007 |
| — | left hết | | | chép VP1008 |

- Kết quả: `06:55 VP1003, 07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 08:40 VP1006, 09:00 VP1005, 10:05 VP1007, 11:30 VP1008`
- Phép so sánh lần này: 7. **Tổng: 11.**

Màn hình in `Tổng 8 bưu phẩm, 11 phép so sánh`.

## 4. Quy định cùng giờ

Quy định: cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Hai điều kết hợp lại bảo đảm quy định này:

1. **Thứ tự trộn.** `merge_all` luôn đặt kết quả đang có vào `left` và bưu cục mới vào `right`. Kết quả đang có chỉ gồm bưu phẩm của các bưu cục đứng trước, nên mọi phần tử của `left` đều thuộc bưu cục đứng trước mọi phần tử của `right`.
2. **Điều kiện `<=`.** Khi `left[i]` và `right[j]` cùng giờ, `<=` đúng nên lấy `left[i]` trước. `right[j]` chỉ được lấy khi giờ của nó nhỏ hơn hẳn. Vì vậy một bưu phẩm của bưu cục sau không bao giờ vượt lên trước bưu phẩm cùng giờ của bưu cục trước.

Phép trộn cũng không đảo thứ tự bên trong từng list (chỉ số `i`, `j` chỉ tăng), nên thứ tự cùng giờ đã đúng ở các lần trộn trước được giữ nguyên ở lần sau, và các bưu phẩm cùng giờ trong một bưu cục giữ thứ tự ghi nhận.

Nếu viết `<` thay cho `<=`: ở phép so sánh đầu của lần 2, `07:10 < 07:10` sai nên `VP1002` (Hà Đông) sẽ đi trước `VP1001` (Cầu Giấy), sai quy định. Nếu đổi chỗ thành `merge_two(bưu cục mới, result)` thì cũng sai tương tự. Kết quả hoàn toàn xác định bởi dữ liệu, nên lần in nào cũng như nhau, khác với bản thử nghiệm.

## 5. Chi phí khi có k bưu cục

Với k bưu cục, mỗi bưu cục m bưu phẩm, lần trộn thứ i tạo ra list mới có i·m phần tử (chép lại toàn bộ kết quả cũ cộng bưu cục mới):

```
Tổng số phần tử được chép = m + 2m + 3m + ... + k·m = m · k(k+1)/2 ≈ k²·m/2
```

Bưu phẩm của bưu cục đầu tiên bị chép k lần, của bưu cục cuối chỉ 1 lần. Số phép so sánh cũng cùng cỡ O(k²·m). Tính theo tổng số bưu phẩm n = k·m thì chi phí là O(n·k).

Ví dụ Bẫy 5 (k = 20, m = 2.000, n = 40.000): 2.000 × 20 × 21 / 2 = 420.000 lần chép, trong khi chỉ có 40.000 bưu phẩm. Vẫn nhanh với k = 20, nhưng nếu k tăng gấp đôi (cùng m) thì chi phí tăng gấp bốn.

**Cách trộn tốn ít hơn (chỉ mô tả):**

- **Trộn theo cặp (kiểu giải đấu).** Mỗi vòng trộn các bưu cục liền kề thành từng cặp: (1 với 2), (3 với 4), ...; vòng sau trộn tiếp các kết quả liền kề, đến khi còn một list. Có khoảng log₂k vòng, mỗi vòng chép mỗi bưu phẩm đúng một lần, nên tổng số lần chép khoảng k·m·log₂k. Với k = 20, m = 2.000: 5 vòng × 40.000 = 200.000 lần chép, và khoảng cách càng lớn khi k càng lớn. Vì chỉ trộn các list liền kề và giữ list đứng trước ở `left`, quy định cùng giờ vẫn đúng. Đây chính là bước trộn của Merge sort áp dụng lên k list đã xếp.
- **Trộn k đường bằng hàng đợi ưu tiên (min-heap).** Giữ phần tử đầu của mỗi bưu cục trong một heap có khóa (giờ, số thứ tự bưu cục); mỗi lần lấy phần tử nhỏ nhất ra rồi đưa phần tử kế tiếp của bưu cục đó vào. Mỗi bưu phẩm chỉ chép một lần, tốn O(log k) phép so sánh, tổng O(k·m·log k). Số thứ tự bưu cục trong khóa bảo đảm quy định cùng giờ.