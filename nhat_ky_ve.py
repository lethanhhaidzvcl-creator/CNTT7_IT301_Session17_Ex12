"""Hợp nhất nhật ký giao dịch vé từ hai máy chủ FUTA."""


def merge_logs(log_a, log_b):
    """Trộn hai nhật ký đã xếp theo thời điểm; cùng thời điểm thì bản ghi máy chủ A trước; bỏ bản ghi trùng mã giao dịch. Trả (list mới, số bản bỏ)."""
    merged = []
    seen_ids = set()
    dropped = 0
    i = 0
    j = 0
    n = len(log_a)
    m = len(log_b)

    while i < n and j < m:
        # Điều kiện chọn bên: cùng thời điểm thì bản ghi máy chủ A trước (<=)
        if log_a[i][0] <= log_b[j][0]:
            record = log_a[i]
            i += 1
        else:
            record = log_b[j]
            j += 1

        # Bỏ trùng mã giao dịch bằng set để kiểm tra trong O(1) trung bình
        tx_id = record[1]
        if tx_id in seen_ids:
            dropped += 1
        else:
            seen_ids.add(tx_id)
            merged.append(record)

    # Xử lý phần còn lại của máy chủ A (vẫn phải qua bước bỏ trùng)
    while i < n:
        record = log_a[i]
        i += 1
        tx_id = record[1]
        if tx_id in seen_ids:
            dropped += 1
        else:
            seen_ids.add(tx_id)
            merged.append(record)

    # Xử lý phần còn lại của máy chủ B (vẫn phải qua bước bỏ trùng)
    while j < m:
        record = log_b[j]
        j += 1
        tx_id = record[1]
        if tx_id in seen_ids:
            dropped += 1
        else:
            seen_ids.add(tx_id)
            merged.append(record)

    return merged, dropped


def valid_tickets(log):
    """Duyệt nhật ký đã hợp nhất; trả (list mã vé còn hiệu lực theo thứ tự bán, list cảnh báo)."""
    # Dùng dict (Python 3.7+ giữ thứ tự chèn) để vừa giữ thứ tự bán, vừa tra cứu/xóa trong O(1)
    active_tickets = {}
    warnings = []

    for time_str, tx_id, tx_type, ticket_id in log:
        if tx_type == "bán":
            if ticket_id in active_tickets:
                warnings.append(f"{time_str} {tx_id}: vé {ticket_id} đã bán")
            else:
                active_tickets[ticket_id] = True
        elif tx_type == "hủy":
            if ticket_id not in active_tickets:
                warnings.append(f"{time_str} {tx_id}: hủy vé {ticket_id} chưa bán")
            else:
                del active_tickets[ticket_id]
        else:
            warnings.append(f"{time_str} {tx_id}: loại giao dịch lạ {tx_type}")

    return list(active_tickets.keys()), warnings


def report(log_a, log_b):
    """Các dòng báo cáo cuối ngày."""
    merged, dropped = merge_logs(log_a, log_b)
    active, warnings = valid_tickets(merged)
    lines = [
        f"Giao dịch: {len(merged)} | Bỏ trùng: {dropped} | Vé còn hiệu lực: {len(active)}"
    ]
    for warning in warnings:
        lines.append(f"Cảnh báo {warning}")
    return lines


if __name__ == "__main__":
    log_a = [("07:00:05", "G01", "bán", "V101"), ("07:00:09", "G02", "bán", "V102"),
             ("07:02:00", "G04", "hủy", "V101"), ("07:05:30", "G06", "hủy", "V109")]
    log_b = [("07:00:05", "G01", "bán", "V101"), ("07:00:09", "G03", "bán", "V103"),
             ("07:02:00", "G04", "hủy", "V101"), ("07:03:10", "G05", "bán", "V102"), ("07:07:00", "G07", "đổi", "V103")]
    merged, dropped = merge_logs(log_a, log_b)
    print("Thứ tự:", ", ".join(r[1] for r in merged), "| bỏ", dropped)
    print("\n".join(report(log_a, log_b)))
    print(report([], []))
