# Phân tích và thiết kế: hợp nhất nhật ký giao dịch vé

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_logs` | `log_a`: `list[tuple[str, str, str, str]]`<br>`log_b`: `list[tuple[str, str, str, str]]`<br>Mỗi bản ghi có dạng `(thời_điểm, mã_giao_dịch, loại, mã_vé)`, đã sắp xếp theo thời điểm. | `tuple[list[tuple], int]` gồm `(merged, dropped)`: danh sách giao dịch mới đã trộn theo thời điểm (không trùng mã giao dịch) và số lượng bản ghi bị bỏ. | - **Bẫy 1 (Bản trùng):** Chỉ giữ 1 bản đầu tiên, các bản sau trùng mã giao dịch không thêm vào `merged` mà tăng `dropped`.<br>- **Bẫy 2 (Cùng thời điểm, khác mã):** Giữ cả hai, bản ghi của `log_a` đứng trước `log_b`.<br>- **Bẫy 3 (Một/cả hai rỗng hoặc hết trước):** Không lỗi; cả hai rỗng trả `([], 0)`; phần còn lại của bên kia vẫn được lọc trùng.<br>- **Bẫy 5 (Không sửa đầu vào, hiệu năng):** `log_a`, `log_b` giữ nguyên; với ~48.000 bản ghi mỗi bên chạy dưới 2 giây. |
| `valid_tickets` | `log`: `list[tuple[str, str, str, str]]`<br>Nhật ký giao dịch đã được hợp nhất theo thời điểm. | `tuple[list[str], list[str]]` gồm `(active_tickets, warnings)`: danh sách mã vé còn hiệu lực theo thứ tự bán và danh sách chuỗi cảnh báo. | - **Bẫy 4 (Giao dịch bất thường):** Bán vé đang hiệu lực -> thêm cảnh báo `"{t} {tx}: vé {v} đã bán"`; hủy vé chưa bán -> thêm cảnh báo `"{t} {tx}: hủy vé {v} chưa bán"`; loại lạ -> thêm cảnh báo `"{t} {tx}: loại giao dịch lạ {loại}"`. Tất cả đều không làm thay đổi danh sách vé hiệu lực.<br>- **Nhật ký rỗng:** Trả `([], [])`. |
| `report` | `log_a`, `log_b`: `list[tuple[str, str, str, str]]`<br>Hai nhật ký gốc từ máy chủ A và B. | `list[str]` gồm dòng tổng `Giao dịch: {x} | Bỏ trùng: {y} | Vé còn hiệu lực: {z}` và các dòng cảnh báo bắt đầu bằng `"Cảnh báo "`. | - **Cả hai rỗng:** Trả `["Giao dịch: 0 | Bỏ trùng: 0 | Vé còn hiệu lực: 0"]`.<br>- **Có bẫy 1–4:** Phản ánh đúng số lượng sau khi bỏ trùng và liệt kê đủ cảnh báo theo thứ tự xuất hiện.<br>- **Bẫy 5:** Không làm biến đổi `log_a`, `log_b`. |

## 2. Giải thuật merge_logs, cách bỏ trùng và lưu đồ

### Giải thuật từng bước
- **B1:** Khởi tạo `merged = []`, `seen_ids = set()`, `dropped = 0`, hai chỉ số `i = 0`, `j = 0`, cùng `n = len(log_a)`, `m = len(log_b)`.
- **B2:** Trong khi `i < n` và `j < m`:
  - So sánh thời điểm `log_a[i][0]` và `log_b[j][0]`.
  - Nếu `log_a[i][0] <= log_b[j][0]` (dùng `<=` để ưu tiên A khi bằng thời điểm), chọn `record = log_a[i]` và tăng `i` lên 1.
  - Ngược lại, chọn `record = log_b[j]` và tăng `j` lên 1.
  - Kiểm tra `record[1]` (mã giao dịch) có trong `seen_ids` chưa:
    - Nếu có: tăng `dropped` lên 1 (bỏ bản ghi).
    - Nếu chưa: thêm `record[1]` vào `seen_ids` và nối `record` vào `merged`.
- **B3:** Duyệt phần còn lại của `log_a` (khi `i < n`): với mỗi bản ghi, vẫn kiểm tra `record[1]` trong `seen_ids`; nếu trùng thì tăng `dropped`, chưa trùng thì thêm vào `seen_ids` và `merged`, rồi tăng `i`.
- **B4:** Duyệt phần còn lại của `log_b` (khi `j < m`): làm tương tự B3 để lọc trùng cho phần dư của B, rồi tăng `j`.
- **B5:** Trả về `(merged, dropped)`.

### Cách bỏ trùng và vì sao không thể chỉ so với bản ghi đứng ngay trước nó
- **Cách bỏ trùng:** Dùng `seen_ids` kiểu `set` để lưu tất cả mã giao dịch đã xuất hiện. Phép kiểm tra `tx_id in seen_ids` và thêm `seen_ids.add(tx_id)` có độ phức tạp thời gian trung bình $O(1)$.
- **Lý do không thể chỉ so với bản ghi đứng ngay trước:** Khi nhiều giao dịch xảy ra cùng một giây (ví dụ `07:00:05`), thứ tự trộn có thể xen kẽ như: `G01 (từ A)`, `G02 (từ A)`, `G01 (từ B)`. Nếu chỉ so bản ghi hiện tại với bản ghi ngay trước (`G02`), thuật toán sẽ không phát hiện ra `G01` đã xuất hiện trước đó và bỏ sót bản trùng. Ngoài ra, nếu một giao dịch bị ghi lệch giây hoặc trùng ngay trong cùng một máy chủ ở hai thời điểm khác nhau, việc chỉ so phần tử kề trước cũng hoàn toàn thất bại.

### Lưu đồ (Flowchart)
```text
[Bắt đầu]
   |
   v
Khởi tạo merged=[], seen_ids=set(), dropped=0, i=0, j=0
   |
   v
< i < n và j < m ? > --(Sai)--> [Duyệt phần còn lại của A & B (vẫn lọc trùng qua seen_ids)] --> [Trả (merged, dropped)] --> [Kết thúc]
   | (Đúng)
   v
< log_a[i][0] <= log_b[j][0] ? >
   | (Đúng)                        | (Sai)
   v                               v
record = log_a[i]; i += 1       record = log_b[j]; j += 1
   \_______________________________/
                   |
                   v
       < record[1] in seen_ids ? >
          | (Đúng)          | (Sai)
          v                 v
     dropped += 1     seen_ids.add(record[1])
                      merged.append(record)
          \_________________/
                   |
                   +---> (Quay lại vòng lặp while i < n và j < m)
```

## 3. Chạy tay merge_logs

Dữ liệu kịch bản:
- `A`: `[("07:00:05","G01",...), ("07:00:09","G02",...), ("07:02:00","G04",...), ("07:05:30","G06",...)]`
- `B`: `[("07:00:05","G01",...), ("07:00:09","G03",...), ("07:02:00","G04",...), ("07:03:10","G05",...), ("07:07:00","G07",...)]`

| i | j | Bản ghi lấy | Giữ / bỏ |
|---|---|---|---|
| 0 | 0 | `A[0]`: `("07:00:05", "G01", "bán", "V101")` (bằng thời điểm, ưu tiên A) | **Giữ** (`seen_ids = {G01}`, `i -> 1`) |
| 1 | 0 | `B[0]`: `("07:00:05", "G01", "bán", "V101")` (`07:00:05 < 07:00:09`) | **Bỏ** (`G01` đã có, `dropped = 1`, `j -> 1`) |
| 1 | 1 | `A[1]`: `("07:00:09", "G02", "bán", "V102")` (bằng thời điểm, ưu tiên A) | **Giữ** (`seen_ids = {G01, G02}`, `i -> 2`) |
| 2 | 1 | `B[1]`: `("07:00:09", "G03", "bán", "V103")` (`07:00:09 < 07:02:00`) | **Giữ** (`seen_ids = {G01, G02, G03}`, `j -> 2`) |
| 2 | 2 | `A[2]`: `("07:02:00", "G04", "hủy", "V101")` (bằng thời điểm, ưu tiên A) | **Giữ** (`seen_ids = {G01..G04}`, `i -> 3`) |
| 3 | 2 | `B[2]`: `("07:02:00", "G04", "hủy", "V101")` (`07:02:00 < 07:05:30`) | **Bỏ** (`G04` đã có, `dropped = 2`, `j -> 3`) |
| 3 | 3 | `B[3]`: `("07:03:10", "G05", "bán", "V102")` (`07:03:10 < 07:05:30`) | **Giữ** (`seen_ids = {G01..G05}`, `j -> 4`) |
| 3 | 4 | `A[3]`: `("07:05:30", "G06", "hủy", "V109")` (`07:05:30 < 07:07:00`) | **Giữ** (`seen_ids = {G01..G06}`, `i -> 4` - hết A) |
| 4 | 4 | `B[4]`: `("07:07:00", "G07", "đổi", "V103")` (phần còn lại của B) | **Giữ** (`seen_ids = {G01..G07}`, `j -> 5` - hết B) |

Kết quả: `merged` gồm `G01, G02, G03, G04, G05, G06, G07`, `dropped = 2`.

## 4. Bộ dữ liệu thử

| STT | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| 1 | **Bẫy 1 (Bản trùng):** `A` và `B` như kịch bản chuẩn (`G01`, `G04` trùng) | Thứ tự: `G01, G02, G03, G04, G05, G06, G07`, bỏ `2` | Đúng như mong đợi (Pass `test_tron_bo_trung_cung_thoi_diem_a_truoc`) |
| 2 | **Bẫy 2 (Cùng thời điểm):** `A=[("07:00:09","G02","bán","V102")]`, `B=[("07:00:09","G03","bán","V103")]` | Giữ cả hai, thứ tự `G02, G03`, bỏ `0` | Đúng như mong đợi (`[G02, G03], 0`) |
| 3 | **Bẫy 3a (Cả hai rỗng):** `report([], [])` | `["Giao dịch: 0 | Bỏ trùng: 0 | Vé còn hiệu lực: 0"]` | Đúng như mong đợi (Pass `test_bao_cao_va_rong`) |
| 4 | **Bẫy 3b (Một bên rỗng, bên kia có dữ liệu trùng):** `A=[]`, `B=[("07:00:01","G1","bán","V1"), ("07:00:02","G1","bán","V1")]` | Giữ `[("07:00:01","G1","bán","V1")]`, bỏ `1` | Đúng như mong đợi |
| 5 | **Bẫy 4 (Giao dịch bất thường):** `merged` của kịch bản chuẩn đưa vào `valid_tickets` | Vé hiệu lực `["V102", "V103"]`; 3 cảnh báo: bán trùng `V102`, hủy `V109` chưa bán, loại lạ `đổi` | Đúng như mong đợi (Pass `test_ve_hieu_luc_va_canh_bao`) |
| 6 | **Bẫy 5 (Không sửa đầu vào & hiệu năng ~48.000 bản ghi/bên):** Test `test_khong_sua_dau_vao` và `test_100000_ban_ghi` | `a == A`, `b == B`; thời gian chạy `< 2` giây, tổng giữ + bỏ == len(a) + len(b) | Đúng như mong đợi (Pass cả 2 test, chạy ~0.04s) |

## 5. Độ phức tạp

- **`merge_logs(log_a, log_b)`** (với $n = |log\_a|$, $m = |log\_b|$):
  - **Thời gian:** $O(n + m)$ trung bình, vì mỗi bản ghi ở cả hai danh sách chỉ được duyệt đúng một lần và các thao tác tra cứu/thêm trên `set` (`seen_ids`) mất trung bình $O(1)$.
  - **Bộ nhớ phụ:** $O(n + m)$ để lưu danh sách kết quả `merged` và tập `seen_ids` (tối đa $n + m$ mã giao dịch duy nhất).
  - **So sánh với cách nối hai nhật ký rồi gọi `sorted()`:** Cách nối rồi sắp xếp lại mất $O((n+m)\log(n+m))$ thời gian (tốn chi phí sắp xếp lại dù hai đầu vào đã có thứ tự sẵn). Với dữ liệu lớn (~100.000 bản ghi), cách trộn hai con trỏ + `set` nhanh hơn rõ rệt và tận dụng triệt để tính chất đã sắp xếp của đầu vào.
- **`valid_tickets(log)`** (với $k = |log|$):
  - Nếu dùng `list` thông thường để lưu vé đang hiệu lực, thao tác kiểm tra `in` và xóa `remove()` đều mất $O(k)$, dẫn đến tổng thời gian $O(k^2)$ (rất chậm khi có 100.000 vé).
  - **Cách chọn tối ưu đã triển khai:** Dùng `dict` (`active_tickets = {}`). Kể từ Python 3.7+, `dict` bảo toàn thứ tự chèn, nên `list(active_tickets.keys())` trả về đúng thứ tự bán, đồng thời các thao tác kiểm tra `in`, thêm mới và `del` đều đạt trung bình **$O(1)$**. Do đó toàn bộ `valid_tickets` chạy trong **$O(k)$ thời gian** và **$O(k)$ bộ nhớ phụ**.
