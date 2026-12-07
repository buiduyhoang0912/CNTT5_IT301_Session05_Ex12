"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    total = len(orders)
    write_idx = 0
    # Duyệt đúng 1 lượt O(n) bằng hai con trỏ đọc/ghi để dồn đơn hợp lệ tại chỗ.
    for read_idx in range(total):
        if not is_cancelled(orders[read_idx][1]):
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
            write_idx += 1
    # Cắt bỏ phần tham chiếu thừa ở cuối danh sách tại chỗ.
    del orders[write_idx:]
    return total - write_idx


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    total = len(orders)
    if k >= total:
        return 0
    if k <= 0:
        del orders[:]
        return total
    drop_count = total - k
    # Dời k đơn cuối sang đầu list tại chỗ theo thứ tự từ trái sang phải (O(k)).
    for write_idx in range(k):
        orders[write_idx] = orders[drop_count + write_idx]
    del orders[k:]
    return drop_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    removed_count = remove_cancelled(orders)
    dropped_count = keep_last(orders, k)
    return f"Đã xóa {removed_count} đơn hủy, bỏ {dropped_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])
