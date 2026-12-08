# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `choice` (`str`, kỳ vọng `"1"`–`"5"`) | Chuyển sang xử lý chức năng tương ứng | Nhập ngoài `"1"`–`"5"` (Bẫy 5): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem sao kê gần nhất | Số giao dịch `k` (`str` chuyển sang `int`, yêu cầu nguyên dương `k >= 1`) | In tối đa `k` giao dịch gần nhất (mới nhất trước), mỗi dòng dạng `<mã> \| <nội dung> \| <+/-tiền>`.<br>- **Bẫy 1 (`k > len(txs)`):** in toàn bộ lịch sử từ mới nhất đến cũ nhất.<br>- **Bẫy 1 (lịch sử rỗng):** không in dòng giao dịch nào.<br>- **Bẫy 4 (`n = 300.000`):** trả kết quả trong dưới 1 giây. | Nhập `k` không phải số nguyên dương (`0`, số âm, số thực, chữ, rỗng — Bẫy 5): `Lỗi: Số giao dịch phải là số nguyên dương` |
| 2. Ghi giao dịch | Nội dung `content` (`str`, không rỗng sau khi `strip`) và số tiền `amount_text` (`str` biểu diễn số nguyên khác `0`, có thể có dấu `+` hoặc `-`) | Thêm `[mã, nội dung, số tiền]` vào cuối lịch sử (mã tự sinh `MB001`, `MB002`, ..., tối thiểu 3 chữ số) và in `Đã ghi <mã>: <+/-tiền>.` | - Nội dung trống / chỉ gồm khoảng trắng (Bẫy 2): `Lỗi: Nội dung không được để trống` (lịch sử giữ nguyên).<br>- Số tiền là `0`, `-0`, `1.5`, chữ, rỗng, chỉ có dấu `-`/`+` (Bẫy 2): `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` (lịch sử giữ nguyên). |
| 3. Quan sát dung lượng list | Số phần tử `n` (`str` chuyển sang `int`, nguyên trong đoạn `1..100`) | In tiêu đề `số phần tử \| getsizeof (byte)` và các mốc `(số phần tử, sys.getsizeof)` lúc bắt đầu (`0`) và mỗi khi dung lượng bộ nhớ trên máy đang chạy thay đổi (Bẫy 3). | Nhập `n` không phải số nguyên trong `1..100` (`0`, âm, `> 100`, chữ, rỗng — Bẫy 5): `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` |
| 4. Đo bản cũ và bản mới | Không yêu cầu nhập thêm (dùng cố định `SIZES = (20000, 40000, 80000)`) | In tiêu đề `n \| insert(0) (ms) \| đọc từ cuối (ms)` và thời gian chạy trung bình (ms) của `statement_slow` so với `latest_first` cho từng cỡ `n`. | Không có đầu vào lỗi; dùng `make_big_txs(n)` độc lập nên không ảnh hưởng lịch sử giao dịch hiện tại. |
| 5. Thoát | Lựa chọn `"5"` (hoặc `EOFError` / `KeyboardInterrupt`) | In `Cảm ơn quý khách đã sử dụng MB Bank!` và kết thúc chương trình an toàn. | Không có lỗi làm dừng đột ngột chương trình. |

## 2. Luồng chương trình

### Thiết kế tách module
- `sao_ke.py` (tầng nghiệp vụ, không gọi `input()`/`print()`): quản lý dữ liệu mẫu (`make_txs`, `make_big_txs`), định dạng tiền (`money`), dựng sao kê bản cũ (`statement_slow`), ghi giao dịch (`add_tx`), lấy `k` giao dịch gần nhất từ cuối (`latest_first`), đo các mốc dung lượng (`capacity_steps`) và đo hiệu năng (`benchmark`).
- `main.py` (tầng giao diện dòng lệnh): hiển thị menu, đọc và kiểm tra dữ liệu nhập, gọi hàm trong `sao_ke.py`, bắt `ValueError` để in `Lỗi: <thông báo>` mà không làm dừng chương trình.

### Mã giả luồng chính (`main.py`)
```text
KHỞI TẠO txs = make_txs()

LẶP VÔ HẠN:
    Gọi show_menu()
    Đọc choice từ người dùng (nếu EOFError/KeyboardInterrupt -> in lời chào tạm biệt, THOÁT)

    NẾU choice == "1":
        Đọc raw_k
        Nếu raw_k không phải số nguyên dương -> in "Lỗi: Số giao dịch phải là số nguyên dương"
        Ngược lại:
            Gọi records = latest_first(txs, k)
            Với mỗi [mã, nội dung, số tiền] trong records:
                In "<mã> | <nội dung> | <money(số tiền)>"

    NGƯỢC LẠI NẾU choice == "2":
        Đọc content và amount_text
        Thử gọi new_tx = add_tx(txs, content, amount_text):
            Thành công -> in "Đã ghi <mã>: <money(số tiền)>."
            Bắt ValueError e -> in "Lỗi: <e>"

    NGƯỢC LẠI NẾU choice == "3":
        Đọc raw_n
        Nếu raw_n không phải số nguyên trong [1..100]:
            In "Lỗi: Số phần tử phải là số nguyên từ 1 đến 100"
        Ngược lại:
            In "số phần tử | getsizeof (byte)"
            Với mỗi (số_phần_tử, kích_thước) trong capacity_steps(n):
                In "<số_phần_tử> | <kích_thước>"

    NGƯỢC LẠI NẾU choice == "4":
        In "n | insert(0) (ms) | đọc từ cuối (ms)"
        Với mỗi (n, slow_ms, fast_ms) trong benchmark((20000, 40000, 80000)):
            In "<n> | <slow_ms:.1f> | <fast_ms:.2f>"

    NGƯỢC LẠI NẾU choice == "5":
        In "Cảm ơn quý khách đã sử dụng MB Bank!"
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

### Luồng thuật toán `latest_first(txs, k)`
1. Đặt `total = len(txs)`. Nếu `k <= 0` hoặc `total == 0`, trả về `[]`.
2. Tính số giao dịch cần lấy: `count = min(k, total)`.
3. Khởi tạo `result = []`.
4. Duyệt chỉ số `index` giảm dần từ `total - 1` xuống `total - count` (bước `-1`), mỗi bước gọi `result.append(txs[index])`.
5. Trả về `result` (không dùng `insert`, `reverse`, `[::-1]`, `reversed`, và không làm thay đổi `txs`).

## 3. insert(0) và đọc từ cuối

### Số phần tử bị dịch khi `statement_slow` dựng sao kê $n$ giao dịch
- Danh sách `list` trong Python lưu mảng con trỏ liên tiếp trong bộ nhớ.
- Ở bước thêm giao dịch thứ $i$ ($i = 0, 1, \dots, n - 1$), danh sách `result` đang có sẵn $i$ phần tử. Lệnh `result.insert(0, tx)` phải dịch toàn bộ $i$ phần tử hiện có sang phải 1 ô để lấy chỗ ở vị trí `0`.
- Tổng số lượt dịch phần tử cho toàn bộ $n$ giao dịch là:
  $$0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$$
  - Với $n = 20.000$: $\frac{20.000 \times 19.999}{2} = 199.990.000$ lượt dịch ($\approx 200$ triệu).
  - Với $n = 40.000$: $799.980.000$ lượt dịch ($\approx 800$ triệu, gấp 4 lần).
  - Với $n = 80.000$: $3.199.960.000$ lượt dịch ($\approx 3,2$ tỷ, gấp 4 lần nữa).

### So sánh độ phức tạp (Big-O)
- **`statement_slow` (dùng `insert(0)`):**
  - Thời gian: $O(n^2)$ do tổng số phép dịch tỉ lệ với $\frac{n(n - 1)}{2}$.
  - Bộ nhớ phụ: $O(n)$ cho danh sách kết quả.
- **`latest_first(txs, k)` (đọc theo chỉ số từ cuối + `append`):**
  - Truy cập `txs[index]` có chi phí $O(1)$; `result.append(...)` có chi phí trung bình (amortized) $O(1)$.
  - Thời gian: $O(\min(k, n))$, khi dựng toàn bộ sao kê ($k = n$) là $O(n)$.
  - Bộ nhớ phụ: $O(\min(k, n))$.

### Bảng số đo thực tế (Chức năng 4, `number = 3`)

Phiên bản Python, máy đo: **Python 3.14.5 (64-bit, AMD64)** trên **Windows 11 (10.0.26300)**, CPU **Intel64 (64-bit)**.

| n | insert(0) (ms) | Đọc từ cuối (ms) | Tỉ lệ tăng `insert(0)` so với cỡ trước | Tỉ lệ tăng đọc từ cuối so với cỡ trước |
|---|---:|---:|---:|---:|
| 20.000 | 46.1 | 0.56 | — | — |
| 40.000 | 184.8 | 1.33 | 4.01 lần | 2.36 lần |
| 80.000 | 804.0 | 2.43 | 4.35 lần | 1.83 lần |

**Nhận xét khi `n` gấp đôi:**
- Với **`insert(0)`**: khi `n` tăng gấp 2 lần ($20.000 \to 40.000 \to 80.000$), thời gian tăng xấp xỉ **$2^2 = 4$ lần** (đo thực tế lần lượt **4.01 lần** và **4.35 lần**; phần vượt nhẹ 4 lần ở mức 80.000 đến từ áp lực bộ nhớ đệm CPU cache khi mảng lớn hơn). Khi `n` tăng 4 lần ($20.000 \to 80.000$), thời gian tăng **17.43 lần** (xấp xỉ $4^2 = 16$).
- Với **đọc từ cuối + `append`**: khi `n` tăng gấp 2 lần, thời gian chỉ tăng khoảng **2 lần** (đo thực tế **2.36 lần** và **1.83 lần**; từ 20.000 lên 80.000 tăng **4.32 lần**, đúng quy luật tuyến tính $O(n)$).
- Tại $n = 80.000$, bản mới nhanh hơn bản cũ khoảng **331 lần** ($804.0 / 2.43 \approx 331$), nhờ đó xử lý 300.000 giao dịch hoàn toàn nằm gọn dưới 1 giây.

## 4. Mốc dung lượng list (n = 40)

Kết quả đo `capacity_steps(40)` trên **Python 3.14.5 (64-bit)** (phần tiêu đề `list` rỗng chiếm **56 byte**, mỗi ô con trỏ chiếm **8 byte**):

| Số phần tử | getsizeof (byte) | Tăng thêm | Sức chứa (số ô con trỏ) |
|---:|---:|---:|---:|
| 0 | 56 | — (ban đầu) | 0 |
| 1 | 88 | +32 byte (+4 ô) | 4 |
| 5 | 120 | +32 byte (+4 ô) | 8 |
| 9 | 184 | +64 byte (+8 ô) | 16 |
| 17 | 248 | +64 byte (+8 ô) | 24 |
| 25 | 312 | +64 byte (+8 ô) | 32 |
| 33 | 376 | +64 byte (+8 ô) | 40 |

**Các mốc thay đổi:** dung lượng bộ nhớ của `list` tăng tại các số phần tử **1, 5, 9, 17, 25, 33**. Hai lần mở rộng đầu tiên tăng mỗi lần **+32 byte** (thêm 4 ô con trỏ); bốn lần mở rộng tiếp theo tăng mỗi lần **+64 byte** (thêm 8 ô con trỏ). Trong suốt 40 lần `append`, danh sách chỉ phải cấp phát lại vùng nhớ **6 lần**.

**Vì sao `append` tính trung bình vẫn nhanh:**
- Thay vì mỗi lần `append` chỉ cấp thêm đúng 1 ô (khiến lần nào cũng phải cấp phát vùng nhớ mới và sao chép toàn bộ mảng — tốn $O(n^2)$ cho $n$ lần thêm), CPython áp dụng chiến lược **cấp phát dư theo tỉ lệ hình học (over-allocation)** (công thức xấp xỉ tăng thêm $\sim \frac{1}{8}$ tức 12,5% kích thước hiện tại, cộng hằng số nhỏ và làm tròn theo bội 4).
- Khi danh sách đã có sức chứa $C$ đầy, lần `append` kế tiếp tốn $O(C)$ để cấp phát mảng mới lớn hơn và sao chép $C$ con trỏ sang. Tuy nhiên, ngay sau đó ta có thêm $\Omega(C)$ ô trống liên tiếp, nên hàng loạt lần `append` tiếp theo chỉ cần ghi trực tiếp vào ô trống cuối mảng với chi phí $O(1)$ mà không phải cấp phát hay dịch chuyển gì.
- Nếu tính gộp toàn bộ chi phí sao chép cho $n$ lần `append` liên tiếp, tổng số lượt sao chép chỉ tạo thành một tổng cấp số nhân giới hạn bởi $c \cdot n = O(n)$ (ví dụ với $n = 40$ ở bảng trên, tổng số con trỏ phải sao chép qua cả 6 lần mở rộng chỉ là $0 + 4 + 8 + 16 + 24 + 32 = 84$, trung bình ~2,1 thao tác/phần tử). Khi chia đều cho $n$ thao tác, chi phí trung bình (amortized) của mỗi lần `append` vẫn là **$O(1)$**.
