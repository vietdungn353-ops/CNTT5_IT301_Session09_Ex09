# Phân tích và thiết kế: công thức giá hậu tố

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Lỗi / trả về trong các bẫy |
|---|---|---|---|
| `evaluate` | `formula`: `str` | `int` — giá trị số nguyên của biểu thức hậu tố | Báo `ValueError` với thông báo: `"Công thức rỗng"`, `"Thiếu số cho phép tính <op>"`, `"Thừa số, công thức chưa hoàn chỉnh"`, `"Chia cho 0"`, hoặc `"Ký hiệu không hợp lệ: <token>"` |
| `price_message` | `formula`: `str` | `str` — chuỗi định dạng `"Giá: <số có dấu chấm>đ"` | Trả về `str` dạng `"Lỗi công thức: <thông báo lỗi>"` khi `evaluate` báo `ValueError`; với các bẫy số âm/chia lấy phần nguyên/khoảng trắng hợp lệ thì trả về `"Giá: ...đ"` |

## 2. Chạy tay `500000 500000 10 * 100 / -`

Biểu thức tương đương trung tố: `500000 - ((500000 * 10) // 100) = 450000`.

| Phần tử | Ngăn xếp sau phần tử |
|---|---|
| `500000` | `[500000]` |
| `500000` | `[500000, 500000]` |
| `10` | `[500000, 500000, 10]` |
| `*` | `[500000, 5000000]` (`right = 10`, `left = 500000`, push `5000000`) |
| `100` | `[500000, 5000000, 100]` |
| `/` | `[500000, 50000]` (`right = 100`, `left = 5000000`, push `50000`) |
| `-` | `[450000]` (`right = 50000`, `left = 500000`, push `450000`) |

Kết quả cuối cùng: `450000`.

## 3. Vị trí phát hiện từng loại lỗi

- **Công thức rỗng:** Kiểm tra ngay đầu `evaluate(formula)` sau khi `formula.strip()` rỗng (hoặc chuỗi không phải `str`).
- **Ký hiệu không hợp lệ:** Khi duyệt từng `token` không thuộc `OPS` (`+-*/`), kiểm tra xem có phải số nguyên hợp lệ (`-?\\d+`) hay không; nếu sai (như `x`, `12a`, `1.5`, `^`, `-abc`) thì báo `ValueError("Ký hiệu không hợp lệ: <token>")` ngay tại bước đó.
- **Thiếu số cho phép tính:** Khi gặp `token in OPS`, kiểm tra `len(stack) < 2` trước khi `pop`; nếu không đủ 2 toán hạng thì báo `ValueError(f"Thiếu số cho phép tính {token}")`.
- **Chia cho 0:** Khi gặp phép `/` và `pop` được `right == 0`, báo `ValueError("Chia cho 0")` ngay trước khi thực hiện phép chia.
- **Thừa số, công thức chưa hoàn chỉnh:** Sau khi duyệt hết toàn bộ `tokens`, kiểm tra `len(stack) > 1`; nếu còn nhiều hơn 1 phần tử trên ngăn xếp thì báo `ValueError("Thừa số, công thức chưa hoàn chỉnh")`.

## 4. Thứ tự hai số

- **Vì sao số lấy ra trước là số bên phải?** Trong ngăn xếp LIFO (Last-In, First-Out), phần tử được `push` vào sau cùng nằm ở đỉnh ngăn xếp. Ở biểu thức hậu tố `A B op`, `A` được đẩy vào trước rồi đến `B`, nên khi gặp `op`, `pop()` đầu tiên lấy ra `B` (số bên phải) và `pop()` tiếp theo lấy ra `A` (số bên trái).
- **Điều gì xảy ra với phép trừ và chia nếu nhầm thứ tự?** Phép trừ và phép chia không có tính giao hoán. Nếu nhầm `left` và `right` (ví dụ tính `right - left` thay vì `left - right`, hoặc `right // left` thay vì `left // right`), kết quả sẽ sai dấu hoặc sai giá trị (ví dụ `10 3 -` bị tính thành `3 - 10 = -7` thay vì `7`; `10 3 /` bị tính thành `3 // 10 = 0` thay vì `3`; hoặc `100000 0 /` có `right = 0` nhưng `left = 100000` nếu đảo ngược sẽ không bắt được chia cho 0 đúng chỗ).

## 5. Bộ dữ liệu thử

Biểu thức trung tố `(120000 - 15000) * 2` chuyển sang dạng hậu tố là:
`120000 15000 - 2 *` (kết quả: `210000`, hiển thị: `Giá: 210.000đ`).

| Công thức | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `120000 15000 - 2 *` | `210000` (`Giá: 210.000đ`) | `210000` (`Giá: 210.000đ`) |
| `10 3 -` | `7` (`Giá: 7đ`) | `7` (`Giá: 7đ`) |
| `   7   -2   * ` | `-14` (`Giá: -14đ`) | `-14` (`Giá: -14đ`) |
| `120000 * 2` | `ValueError: Thiếu số cho phép tính *` | `ValueError: Thiếu số cho phép tính *` |
| `120000 2 3 *` | `ValueError: Thừa số, công thức chưa hoàn chỉnh` | `ValueError: Thừa số, công thức chưa hoàn chỉnh` |
| `100000 0 /` | `ValueError: Chia cho 0` | `ValueError: Chia cho 0` |
| `120000 2 x` | `ValueError: Ký hiệu không hợp lệ: x` | `ValueError: Ký hiệu không hợp lệ: x` |
| `   ` | `ValueError: Công thức rỗng` | `ValueError: Công thức rỗng` |

## 6. Độ phức tạp

Gọi $n$ là số phần tử (*token*) của công thức:

- **Thời gian:** $O(n)$ — mỗi phần tử được tách, kiểm tra, đẩy vào ngăn xếp tối đa một lần và lấy ra tối đa một lần; mỗi phép toán tốn $O(1)$.
- **Bộ nhớ phụ:** $O(n)$ — danh sách `tokens` lưu tối đa $n$ phần tử và ngăn xếp `stack` trong trường hợp xấu nhất (ví dụ toàn số đứng đầu như `1 1 1 ... + + ...`) có chiều cao tối đa là $O(n)$.