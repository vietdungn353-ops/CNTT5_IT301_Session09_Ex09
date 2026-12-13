"""Tính giá khuyến mãi theo công thức hậu tố của bộ phận marketing Tiki."""


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 225000 thành "225.000"."""
    sign = "-" if amount < 0 else ""
    return sign + f"{abs(amount):,}".replace(",", ".")


OPS = "+-*/"


def _parse_int(token):
    """Chuyển token thành số nguyên hợp lệ (hỗ trợ số âm có dấu '-' liền trước), nếu sai trả về None."""
    if not token:
        return None
    if token.startswith("-"):
        digits = token[1:]
        if digits.isdigit():
            return int(token)
        return None
    if token.isdigit():
        return int(token)
    return None


def _apply_op(op, left, right):
    """Thực hiện phép toán hai ngôi theo đúng thứ tự (left <op> right)."""
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "/":
        if right == 0:
            raise ValueError("Chia cho 0")
        # Chia lấy phần nguyên, làm tròn xuống theo quy tắc phép chia // của Python
        return left // right
    raise ValueError(f"Ký hiệu không hợp lệ: {op}")


def evaluate(formula):
    """Giá trị số nguyên của công thức hậu tố; công thức sai báo ValueError với thông báo đúng đặc tả."""
    if not isinstance(formula, str) or not formula.strip():
        raise ValueError("Công thức rỗng")

    tokens = formula.strip().split()
    # Ngăn xếp lưu các toán hạng số nguyên; tối đa n phần tử trong trường hợp xấu nhất (O(n))
    stack = []

    for token in tokens:
        if token in OPS:
            if len(stack) < 2:
                raise ValueError(f"Thiếu số cho phép tính {token}")
            # Lấy ra trước là số bên phải, lấy ra sau là số bên trái
            right = stack.pop()
            left = stack.pop()
            stack.append(_apply_op(token, left, right))
        else:
            num = _parse_int(token)
            if num is None:
                raise ValueError(f"Ký hiệu không hợp lệ: {token}")
            stack.append(num)

    if len(stack) > 1:
        raise ValueError("Thừa số, công thức chưa hoàn chỉnh")

    return stack[0]


def price_message(formula):
    """Dòng hiển thị cho người duyệt khuyến mãi."""
    try:
        value = evaluate(formula)
    except ValueError as exc:
        return f"Lỗi công thức: {exc}"
    return f"Giá: {money(value)}đ"


if __name__ == "__main__":
    for formula in ("120000 2 * 15000 -", "500000 500000 10 * 100 / -", "  99000   ",
                    "120000 * 2", "120000 2 3 *", "100000 0 /", "120000 2 x", "", "5000 8000 -"):
        print(f"{formula!r:32} -> {price_message(formula)}")
