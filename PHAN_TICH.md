# Phân tích và thiết kế: hồ sơ bồi thường trùng Bảo Việt

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem số hồ sơ | Lựa chọn `"1"` (`str`) | `Đang có <n> hồ sơ.` | Danh sách rỗng: `Đang có 0 hồ sơ.` |
| 2. Nhận hồ sơ mới | Lựa chọn `"2"` (`str`), Chuỗi `CCCD;ngày;số tiền` (`str`) | Cấp mã `HSxxxx` tăng dần, thêm vào `claims` và in:<br>`Đã nhận hồ sơ <mã>.` | **Bẫy 4 (nhập sai)**:<br>- Thiếu/thừa phần: `Lỗi: Hồ sơ phải có dạng CCCD;ngày;số tiền`<br>- CCCD khác 12 chữ số: `Lỗi: CCCD phải gồm 12 chữ số`<br>- Ngày sai `YYYY-MM-DD`: `Lỗi: Ngày khám phải có dạng YYYY-MM-DD`<br>- Tiền $\le 0$ hoặc không nguyên: `Lỗi: Số tiền phải là số nguyên dương`<br>(không làm tăng mã hồ sơ) |
| 3. Danh sách hồ sơ trùng | Lựa chọn `"3"` (`str`), gọi `duplicates_fast(claims)` | Từng dòng `<mã_trùng> trùng <mã_gốc>` | - **Bẫy 1**: khớp bản cũ trên 300 bộ ngẫu nhiên<br>- **Bẫy 2**: hồ sơ thứ 3 cùng bộ ba vẫn trỏ về hồ sơ gốc đầu tiên<br>- **Bẫy 3**: khác 1 trong 3 thông tin thì không trùng<br>- Không có trùng: `Không có hồ sơ trùng.` |
| 4. Đo bản cũ và bản mới | Lựa chọn `"4"` (`str`) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` cho `n = 1000, 2000, 4000` | **Bẫy 5 (`300.000` hồ sơ)**: `duplicates_fast` chạy trong `~33,2 ms` (< 2 giây) |
| 5. Thoát | Lựa chọn `"5"` (`str`) | In `Đã chuyển danh sách cho bộ phận thẩm định. Tạm biệt!` và kết thúc | **Bẫy 5 (menu sai)**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
1. Khởi tạo claims <- make_claims()   // 6 hồ sơ mẫu
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu)
   b. Đọc choice <- input("Chọn chức năng (1-5): ").strip()
   c. NẾU choice == "1": in "Đang có <len(claims)> hồ sơ."
      NGƯỢC LẠI NẾU choice == "2": đọc chuỗi -> gọi add_claim(claims, text); lỗi -> "Lỗi: <error>"
      NGƯỢC LẠI NẾU choice == "3": gọi dups <- duplicates_fast(claims); in từng cặp hoặc "Không có hồ sơ trùng."
      NGƯỢC LẠI NẾU choice == "4": gọi benchmark((1000, 2000, 4000)) và in bảng
      NGƯỢC LẠI NẾU choice == "5": in "Đã chuyển danh sách cho bộ phận thẩm định. Tạm biệt!" và THOÁT
      NGƯỢC LẠI: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Số đo trên máy của bạn

Phiên bản Python và máy đo: `Python 3.14.6`, `Apple M3 Pro`, `macOS 26.7.3`.

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| 1.000 | 25.9 | 0.10 |
| 2.000 | 105.5 | 0.17 |
| 4.000 | 421.6 | 0.33 |

*(Đo bổ sung `duplicates_fast(workload(300000))`: **`33.2 ms` $\approx 0.0332$ giây**.)*

## 4. Phân tích duplicates_slow

- **Số phép so sánh trong trường hợp xấu nhất (không có hồ sơ trùng):** Với mỗi hồ sơ `j` từ `0` đến `n - 1`, vòng lặp trong so sánh với tất cả `j` hồ sơ đứng trước (`0..j-1`) và không bao giờ `break`. Tổng số phép so sánh là:
  $$0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$$
- **Big-O:** Thời gian **$O(n^2)$**, bộ nhớ phụ $O(1)$ (ngoài list kết quả).
- **Với `300.000` hồ sơ (không trùng):** $\frac{300.000 \times 299.999}{2} \approx \mathbf{4{,}5 \times 10^{10}}$ (**45 tỷ** phép so sánh), chạy mất hàng chục phút đến hàng giờ.

## 5. Thiết kế duplicates_fast

- **Ý tưởng:** Dùng `dict` `seen = {}` ánh xạ từ bộ ba `(cccd, ngày_khám, số_tiền)` sang `mã_hồ_sơ_gốc`. Duyệt `claims` một lượt: nếu `key` đã có trong `seen` thì thêm `(code, seen[key])` vào `result` (không ghi đè `seen[key]`, nên mọi hồ sơ trùng thứ 3, thứ 4... vẫn trỏ về hồ sơ gốc đầu tiên — Bẫy 2); nếu chưa có thì lưu `seen[key] = code`.
- **Vì sao khóa là `tuple`:** Trong Python, `tuple` chứa các giá trị bất biến (`str`, `int`) là **bất biến (immutable) và băm được (hashable)**, nên dùng làm khóa `dict` trực tiếp được (khác với `list` không băm được).
- **Trạng thái `seen` sau từng hồ sơ mẫu:**
  - `HS0001`: `seen = {("001203004567","2026-11-02",1250000): "HS0001"}`
  - `HS0002`: `seen = {..., ("079204001234","2026-11-02",800000): "HS0002"}`
  - `HS0003`: trùng khóa `HS0001` → `result = [("HS0003", "HS0001")]`
  - `HS0004`: khác ngày (`2026-11-03`) → thêm vào `seen` với `"HS0004"`
  - `HS0005`: trùng khóa `HS0002` → `result = [..., ("HS0005", "HS0002")]`
  - `HS0006`: trùng khóa `HS0001` → `result = [..., ("HS0006", "HS0001")]`
- **Big-O `duplicates_fast`:** Thời gian **$O(n)$ trung bình**, bộ nhớ phụ **$O(n)$**.

## 6. Nghiên cứu mở rộng

Cài đặt `dict` trong CPython (compact dict + open addressing) vs `HashTable` chaining:
- Từ Python 3.6+, `dict` dùng **bảng địa chỉ mở (open addressing)** kết hợp **mảng chỉ mục gọn (compact dict)**: một mảng chỉ số thưa kích thước $2^k$ lưu chỉ số trỏ vào một mảng dày đặc các cặp `(hash, key, value)`. Cách này vừa giữ thứ tự chèn, vừa tiết kiệm ~20–25% RAM so với bảng băm địa chỉ mở truyền thống, và tự động gấp đôi kích thước khi hệ số tải đạt khoảng **$2/3$**.
- So với `HashTable` chaining (Session 13): chaining lưu mỗi ô một `list` con (tốn thêm con trỏ và cấp phát nhiều `list` nhỏ), còn `dict` của CPython lưu liền mạch trong C nên tận dụng CPU cache tốt hơn và tra cứu nhanh hơn.

Kết quả chạy `python3 nghien_cuu.py` (thêm 200 khóa vào `dict`):
- `0` khóa: `64 bytes`
- Khóa thứ `1`: `64 -> 184 bytes` (cấp bảng 8 ô)
- Khóa thứ `6`: `184 -> 272 bytes` (vượt `5/8 = 0.625` → 16 ô)
- Khóa thứ `11`: `272 -> 464 bytes` (vượt `10/16 = 0.625` → 32 ô)
- Khóa thứ `22`: `464 -> 832 bytes` (vượt `21/32 ≈ 0.656` → 64 ô)
- Khóa thứ `43`: `832 -> 1584 bytes` (vượt `42/64 ≈ 0.656` → 128 ô)
- Khóa thứ `86`: `1584 -> 3328 bytes` (vượt `85/128 ≈ 0.664` → 256 ô)
- Khóa thứ `171`: `3328 -> 6576 bytes` (vượt `170/256 ≈ 0.664` → 512 ô)
- **Nhận xét:** Các mốc đổi kích thước (`6, 11, 22, 43, 86, 171`) xảy ra đúng lúc hệ số tải chạm ngưỡng **$\approx 2/3$ (`0.625`–`0.664`)**, gấp đôi số ô mỗi lần để giữ dò địa chỉ mở luôn nhanh $O(1)$.

Nguồn đã đọc:

1. Tài liệu chính thức Python — *`sys.getsizeof`* và thiết kế Compact Dict (PEP 412 / CPython `dictobject.c`): https://docs.python.org/3/library/sys.html#sys.getsizeof
2. Trao đổi với trợ lý AI để tìm hiểu kiến trúc compact dict trong CPython và tự kiểm chứng các mốc đổi kích thước bằng `nghien_cuu.py`.
