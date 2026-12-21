"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    account = text.replace(" ", "").replace("-", "")
    if not account.isdigit() or not (9 <= len(account) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return account


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(acc) for acc in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    amt_str = amount_text.strip()
    if not amt_str.isdigit() or int(amt_str) < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    amount = int(amt_str)
    # Tra cứu O(1) trung bình trên set
    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    parts = batch_text.split(",")
    blocked_list = []
    for part in parts:
        account = normalize_account(part)
        if account in index:
            blocked_list.append(account)
    return len(blocked_list), len(parts), blocked_list


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    rows = []
    for n in sizes:
        ds_list = [str(100000000 + i) for i in range(n)]
        ds_set = set(ds_list)
        targets = [str(100000000 + (i * 7) % n) for i in range(queries)]
        ms_list = timeit.timeit(lambda: [x in ds_list for x in targets], number=1) * 1000
        ms_set = timeit.timeit(lambda: [x in ds_set for x in targets], number=1) * 1000
        rows.append((n, round(ms_list, 1), round(ms_set, 2)))
    return rows
