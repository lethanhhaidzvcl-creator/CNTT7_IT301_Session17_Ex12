# Phân tích và thiết kế: xếp sản phẩm Điện Máy Xanh

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sản phẩm theo giá | `choice="1"`, menu phụ `1..3` (`str`) | Danh sách `MA | TEN | GIA nghìn` + `Số phép so sánh: <k>` | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3.` |
| 2. Thêm sản phẩm | `code`, `name`, `price_text` (`str`) | `Đã thêm <MA>` (chuẩn hóa hoa) | `Lỗi: Mã phải có dạng DMX và 3 chữ số`; `Lỗi: Mã đã có: <MA>`; `Lỗi: Tên sản phẩm không được để trống`; `Lỗi: Giá phải là số nguyên từ 10 đến 100000` |
| 3. Đo thời gian ba thuật toán | `sizes = [500, 1000, 2000]` | Bảng `n | selection (ms) | bubble (ms) | insertion (ms)` | Không dừng khi đo; dữ liệu tạo trước khi bấm giờ |
| 4. Thoát | `choice="4"` (`str`) | `Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo `products = make_products()`.
2. Vào vòng lặp `while True`: in menu chính, đọc `choice`.
3. Nếu `choice == "1"`: in menu phụ `1..3`, đọc `alg_choice`. Nếu không hợp lệ thì báo lỗi và `continue`; ngược lại gọi `sort_products(products, algorithm)` (làm việc trên bản sao), in danh sách và số phép so sánh.
4. Nếu `choice == "2"`: đọc `code`, `name`, `price_text`, gọi `add_product`. Bắt `ValueError` để in `Lỗi: <thông báo>` mà không đổi danh sách.
5. Nếu `choice == "3"`: gọi `bench([500, 1000, 2000])` và in bảng thời gian (ms).
6. Nếu `choice == "4"`: in `Tạm biệt!` và thoát vòng lặp.
7. Trường hợp khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Chạy tay ba thuật toán trên 5 sản phẩm

Danh sách ban đầu:
- `0`: `DMX104` (1290)
- `1`: `DMX101` (690)
- `2`: `DMX107` (890)
- `3`: `DMX102` (690)
- `4`: `DMX110` (2190)

- **Selection sort (10 phép so sánh):** Luôn quét phần chưa xếp (`4 + 3 + 2 + 1 = 10`), chọn phần tử nhỏ nhất theo `(giá, mã)` nên giữ ổn định khi cùng giá (`DMX101` trước `DMX102`).
- **Bubble sort có cờ dừng sớm (9 phép so sánh):** Lượt 1 có 4 lần so sánh (đổi chỗ 3 cặp); lượt 2 có 3 lần so sánh (đổi chỗ 1 cặp); lượt 3 có 2 lần so sánh, không đổi chỗ nên dừng sớm (`4 + 3 + 2 = 9`).
- **Insertion sort (7 phép so sánh):** `i=1` (1), `i=2` (2), `i=3` (2), `i=4` (1), cộng tổng `7` lần so sánh (với cách đếm dừng khi gặp phần tử không lớn hơn).

## 4. Bảng số đo trên máy của bạn

| n | selection (ms) | bubble (ms) | insertion (ms) |
|---|---|---|---|
| 500 | *(chạy `python main.py` chọn 3 để điền)* | *(điền theo máy)* | *(điền theo máy)* |
| 1000 | *(điền theo máy)* | *(điền theo máy)* | *(điền theo máy)* |
| 2000 | *(điền theo máy)* | *(điền theo máy)* | *(điền theo máy)* |

Phiên bản Python, máy đo: *(điền output của `python --version` và cấu hình CPU/RAM máy bạn — tham khảo đề bài dùng Python 3.13.18)*.

## 5. Nhận xét

- Khi `n` gấp đôi ở các thuật toán bậc $O(n^2)$ trên dữ liệu ngẫu nhiên, số phép so sánh/thao tác tăng xấp xỉ **3,5–4 lần** (do $rac{(2n)^2}{n^2} = 4$).
- **Số phép so sánh** là thước đo tốt hơn thời gian thực để so thuật toán vì không phụ thuộc tốc độ CPU, tiết kiệm năng lượng, tải nền hệ điều hành, bộ nhớ cache hay bộ định thời `timeit`.
