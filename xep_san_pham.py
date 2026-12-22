"""Xếp sản phẩm theo giá ở Điện Máy Xanh bằng ba thuật toán, đếm phép so sánh và đo thời gian."""
import random
import re
import timeit

ALGORITHMS = ["selection", "bubble", "insertion"]
_CODE_PATTERN = re.compile(r"^DMX\d{3}$")
_INT_PATTERN = re.compile(r"^[+-]?\d+$")


def make_products():
    """Có sẵn. Dữ liệu mẫu: list [mã, tên, giá (nghìn đồng)] theo thứ tự nhập."""
    return [
        ["DMX104", "Nồi cơm điện", 1290],
        ["DMX101", "Quạt đứng", 690],
        ["DMX107", "Máy xay sinh tố", 890],
        ["DMX102", "Bàn ủi hơi nước", 690],
        ["DMX110", "Lò vi sóng", 2190],
    ]


def add_product(products, code, name, price_text):
    """Thêm sản phẩm; mã DMX + 3 chữ số, không trùng; giá nguyên từ 10 đến 100000; trả mã."""
    normalized_code = (code or "").strip().upper()
    if not _CODE_PATTERN.fullmatch(normalized_code):
        raise ValueError("Mã phải có dạng DMX và 3 chữ số")

    for item in products:
        if str(item[0]).strip().upper() == normalized_code:
            raise ValueError(f"Mã đã có: {normalized_code}")

    cleaned_name = (name or "").strip()
    if not cleaned_name:
        raise ValueError("Tên sản phẩm không được để trống")

    price_str = (price_text or "").strip()
    if not _INT_PATTERN.fullmatch(price_str):
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")

    price = int(price_str)
    if price < 10 or price > 100000:
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")

    products.append([normalized_code, cleaned_name, price])
    return normalized_code


def _compare_products(left, right):
    """So sánh theo (giá tăng dần, mã tăng dần): trả -1, 0, hoặc 1."""
    left_key = (left[2], left[0])
    right_key = (right[2], right[0])
    if left_key < right_key:
        return -1
    if left_key > right_key:
        return 1
    return 0


def sort_products(products, algorithm):
    """(list MỚI xếp giá tăng dần, số phép so sánh hai sản phẩm) theo thuật toán đã chọn; không sửa products."""
    if algorithm not in ALGORITHMS:
        raise ValueError("Thuật toán phải là selection, bubble hoặc insertion")

    items = [row[:] for row in products]
    n = len(items)
    comparisons = 0

    if n <= 1:
        return items, 0

    if algorithm == "selection":
        for i in range(n - 1):
            min_idx = i
            for j in range(i + 1, n):
                comparisons += 1
                if _compare_products(items[j], items[min_idx]) < 0:
                    min_idx = j
            if min_idx != i:
                items[i], items[min_idx] = items[min_idx], items[i]

    elif algorithm == "bubble":
        for i in range(n - 1):
            swapped = False
            for j in range(n - 1 - i):
                comparisons += 1
                if _compare_products(items[j], items[j + 1]) > 0:
                    items[j], items[j + 1] = items[j + 1], items[j]
                    swapped = True
            if not swapped:
                break

    elif algorithm == "insertion":
        for i in range(1, n):
            current = items[i]
            j = i - 1
            while j >= 0:
                comparisons += 1
                if _compare_products(items[j], current) > 0:
                    items[j + 1] = items[j]
                    j -= 1
                else:
                    break
            items[j + 1] = current

    return items, comparisons


def _generate_random_products(n, rng):
    """Dựng n sản phẩm ngẫu nhiên ngoài phần tính giờ."""
    return [
        [f"SP{idx:05d}", f"Sản phẩm {idx}", rng.randint(10, 100000)]
        for idx in range(n)
    ]


def bench(sizes):
    """Mỗi n trong sizes một dòng (n, ms selection, ms bubble, ms insertion): xếp n sản phẩm ngẫu nhiên (hạt giống 5), mỗi cách 1 lần."""
    rng = random.Random(5)
    results = []

    for n in sizes:
        base_data = _generate_random_products(n, rng)
        timings_ms = []
        for alg in ALGORITHMS:
            sample = [row[:] for row in base_data]
            start = timeit.default_timer()
            sort_products(sample, alg)
            elapsed_ms = (timeit.default_timer() - start) * 1000.0
            timings_ms.append(elapsed_ms)

        results.append([n, timings_ms[0], timings_ms[1], timings_ms[2]])

    return results
