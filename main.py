"""Chương trình menu dòng lệnh xếp sản phẩm Điện Máy Xanh. Chạy: python main.py"""
from xep_san_pham import make_products, add_product, sort_products, bench, ALGORITHMS


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ĐIỆN MÁY XANH - XẾP SẢN PHẨM THEO GIÁ =====")
    print("1. Xem sản phẩm theo giá")
    print("2. Thêm sản phẩm")
    print("3. Đo thời gian ba thuật toán")
    print("4. Thoát")


def _show_sub_menu():
    """In menu phụ chọn thuật toán."""
    print("1. Selection sort")
    print("2. Bubble sort")
    print("3. Insertion sort")


def main():
    """Vòng lặp menu; chức năng 1 có menu phụ chọn thuật toán; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    products = make_products()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()

        if choice == "1":
            _show_sub_menu()
            alg_choice = input("Chọn thuật toán (1-3): ").strip()
            if alg_choice not in ("1", "2", "3"):
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3.")
                continue

            algorithm = ALGORITHMS[int(alg_choice) - 1]
            sorted_products, comparisons = sort_products(products, algorithm)
            for code, name, price in sorted_products:
                print(f"{code} | {name} | {price} nghìn")
            print(f"Số phép so sánh: {comparisons}")

        elif choice == "2":
            code = input("Mã sản phẩm: ")
            name = input("Tên sản phẩm: ")
            price_text = input("Giá (nghìn đồng): ")
            try:
                added_code = add_product(products, code, name, price_text)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                print(f"Đã thêm {added_code}")

        elif choice == "3":
            rows = bench([500, 1000, 2000])
            print("n | selection (ms) | bubble (ms) | insertion (ms)")
            for n, sel_ms, bub_ms, ins_ms in rows:
                print(f"{n} | {sel_ms:.1f} | {bub_ms:.1f} | {ins_ms:.1f}")

        elif choice == "4":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
