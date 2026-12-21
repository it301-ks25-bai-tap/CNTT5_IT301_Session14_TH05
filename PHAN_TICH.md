# Phân tích và thiết kế: Hệ thống kiểm tra tài khoản cảnh báo VietinBank

## 1. Input / Output và các bẫy dữ liệu

| Chức năng / Hàm | Đầu vào (thường & bẫy) | Đầu ra / Thông báo |
|---|---|---|
| **`normalize_account(text)`** | Thường: `"1903 5566 7788"`, `"108-869-123-456"` | Chuỗi chỉ gồm 9–14 chữ số (`"190355667788"`) |
| | Bẫy 2 (sai định dạng): `< 9` hoặc `> 14` số, có chữ cái, rỗng | `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")` |
| **1. `check_transfer`** | Thường (bị chặn): `"1903 5566 7788"`, `"500000"` | `CHẶN: tài khoản 190355667788 nằm trong danh sách cảnh báo` |
| | Thường (hợp lệ): `"0071000123457"`, `"2000000"` | `Cho phép chuyển 2.000.000đ tới 0071000123457` |
| | Bẫy 2 (số tiền sai): `< 10000`, âm, thập phân, chữ, rỗng | `ValueError("Số tiền phải là số nguyên từ 10000 trở lên")` |
| **2. `add_to_blacklist`** | Thường: `"0071 0001 23457"` | Thêm vào `index`, trả `"0071000123457"`; CLI in `Đã thêm 0071000123457. Danh sách có 7 tài khoản.` |
| | Bẫy 3 (trùng): số đã có (dù viết khác kiểu) | `ValueError("Tài khoản đã có trong danh sách cảnh báo")` |
| **3. `screen_batch`** | Chuỗi cách nhau dấu phẩy (vd `"123456789, 0071000123456,555566667777"`) | Trả `(số_chặn, tổng, list_chặn)`; CLI in `Chặn 2/3: 123456789, 0071000123456` |
| **4. `bench`** | `sizes = (10000, 20000, 40000)`, `queries = 2000` | Bảng `n \| list (ms) \| set (ms)` |

## 2. Luồng chương trình (`main.py`)

1. Khởi tạo `index = build_index(make_blacklist())` một lần ở đầu chương trình.
2. Lặp vô hạn: in menu `1–5`, đọc lựa chọn.
3. Mỗi thao tác bọc `try ... except ValueError as err: print(f"Lỗi: {err}")` để không dừng chương trình khi nhập sai.
4. Chọn `5` thì in `Đã đóng công cụ kiểm tra. Tạm biệt!` và thoát.

## 3. Độ phức tạp (Big-O)

Gọi $n$ là số tài khoản trong danh sách cảnh báo, $q$ là số lần tra cứu:
- **Tra `x in list`:** mỗi lần duyệt tuyến tính mất **$O(n)$** $\Rightarrow$ tra $q$ số tốn **$O(q \cdot n)$**.
- **Tra `x in set`:** bảng băm tra cứu **$O(1)$ trung bình** $\Rightarrow$ tra $q$ số tốn **$O(q)$** trung bình (không phụ thuộc vào độ lớn $n$ của danh sách đen).
- **`build_index`:** $O(n)$ trung bình (tạo 1 lần duy nhất).

## 4. Số đo thực tế trên máy (`bench((10000, 20000, 40000), queries=2000)`)

| `n` | `list` (ms) | `set` (ms) | Nhận xét khi `n` tăng gấp đôi |
|---:|---:|---:|---|
| `10000` | `72.8` | `0.32` | Mốc cơ sở |
| `20000` | `124.0` | `0.30` | `list` tăng ~`1.7x`; `set` giữ nguyên ~`0.3ms` |
| `40000` | `161.2` | `0.44` | `list` tăng tuyến tính theo $n$; `set` vẫn dưới `0.5ms` |

- **Kết luận gửi ban quản lý:** Đổi từ `list` sang `set` giúp tốc độ tra cứu nhanh hơn **hàng trăm lần** (từ `161.2 ms` xuống `0.44 ms` ở `n = 40.000`) và giữ nguyên tốc độ $O(1)$ khi danh sách cảnh báo mở rộng lên hàng trăm nghìn tài khoản.
