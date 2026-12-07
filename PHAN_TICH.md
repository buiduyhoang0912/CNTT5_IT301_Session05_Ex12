# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled` | `orders: list[tuple[str, str]]` | `int` (số đơn đã xóa; `orders` được sửa tại chỗ chỉ giữ các đơn không hủy theo đúng thứ tự) | Bẫy 1 (hủy liền nhau): xóa sạch không sót, trả tổng số đơn hủy.<br>Bẫy 2a (không có đơn hủy / list rỗng): trả `0`, giữ nguyên `orders`.<br>Bẫy 2b (toàn bộ hủy): trả `len(orders)` ban đầu, `orders` thành `[]`.<br>Bẫy 4: `same is orders` là `True`.<br>Bẫy 5 (`200.000` đơn): xong trong `< 1s` (`~0.02s`). |
| `keep_last` | `orders: list[Any]`, `k: int` | `int` (số đơn cũ đã bỏ = `len(orders) - k`; `orders` sửa tại chỗ chỉ giữ `k` đơn cuối) | Bẫy 3a (`k >= len(orders)`): trả `0`, giữ nguyên `orders`.<br>Bẫy 3b (`k <= 0`): trả `len(orders)` ban đầu, `orders` thành `[]`.<br>Bẫy 4: `same is orders` là `True`. |
| `cleanup_message` | `orders: list[tuple[str, str]]`, `k: int` | `str` dạng `"Đã xóa {x} đơn hủy, bỏ {y} đơn cũ, còn {z} đơn."` | Kết hợp xử lý đủ 5 bẫy qua `remove_cancelled` và `keep_last`; chuỗi trả về khớp chính xác số đơn đã xóa, đã bỏ và còn lại, đồng thời giữ nguyên tham chiếu `orders`. |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

Xét cách duyệt bản cũ bằng `for o in orders: if is_cancelled(o[1]): orders.remove(o)` trên ví dụ 7 đơn `[GF1(DONE), GF2(CANCELLED), GF3( cancelled ), GF4(DONE), GF5(PENDING), GF6(Cancelled), GF7(DONE)]`:
- `idx = 0`: đọc `GF1` (`DONE`) -> giữ.
- `idx = 1`: đọc `GF2` (`CANCELLED`) -> `orders.remove(GF2)` dồn `GF3..GF7` sang trái 1 ô (**5 tham chiếu phải dịch**). Lúc này `GF3` nằm ở chỉ số `1`.
- `idx = 2`: bộ lặp tăng ngầm chỉ số từ `1` lên `2`, đọc `orders[2]` là `GF4` (`DONE`) -> **bỏ sót `GF3`** vì `GF3` vừa dồn lên vị trí `1` đã đi qua.
- `idx = 3`: đọc `GF5` (`PENDING`) -> giữ.
- `idx = 4`: đọc `GF6` (`Cancelled`) -> `orders.remove(GF6)` dồn `GF7` sang trái (**1 tham chiếu phải dịch**).
- `idx = 5`: hết danh sách, dừng.

Kết quả bản cũ: bỏ sót `GF3`; tổng số tham chiếu dịch ở 2 lần `remove` là `5 + 1 = 6` (nếu viết vòng lặp không bỏ sót để xóa cả `GF3` thì phải dịch thêm `4` tham chiếu nữa, tổng `10`). Ngoài ra mỗi lần `remove` lại quét từ đầu tìm phần tử rồi dồn phần đuôi nên với `n = 200.000` đơn có `~66.667` đơn hủy, chi phí lên tới `O(n^2)` (hàng tỉ phép dịch), vượt xa giới hạn 1 giây.

## 3. Cách dọn một lượt; chạy tay ví dụ

**Cách làm:** Dùng hai chỉ số: `read_idx` (duyệt từ `0` đến `n - 1`) và `write_idx` (vị trí ghi đơn hợp lệ tiếp theo, khởi tạo `0`).
- Mỗi bước đọc `orders[read_idx]`: nếu không phải đơn hủy (`not is_cancelled(orders[read_idx][1])`), ghi `orders[write_idx] = orders[read_idx]` (khi `write_idx != read_idx`) rồi tăng `write_idx += 1`. Nếu là đơn hủy thì bỏ qua.
- Sau vòng lặp, cắt phần thừa ở đuôi bằng `del orders[write_idx:]` và trả về `n - write_idx`.

**Chạy tay trên ví dụ 7 đơn** (`n = 7`):

| Bước | Chỉ số đọc (`read_idx`) | Chỉ số ghi (`write_idx` sau bước) | List (`orders[0..write_idx-1]` / toàn mảng) |
|---|---|---|---|
| 1 | 0 (`GF1`, giữ) | 1 | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 2 | 1 (`GF2`, hủy) | 1 | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 3 | 2 (`GF3`, hủy) | 1 | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 4 | 3 (`GF4`, giữ) | 2 | `[GF1, GF4, GF3, GF4, GF5, GF6, GF7]` |
| 5 | 4 (`GF5`, giữ) | 3 | `[GF1, GF4, GF5, GF4, GF5, GF6, GF7]` |
| 6 | 5 (`GF6`, hủy) | 3 | `[GF1, GF4, GF5, GF4, GF5, GF6, GF7]` |
| 7 | 6 (`GF7`, giữ) | 4 | `[GF1, GF4, GF5, GF7, GF5, GF6, GF7]` |
| Cắt đuôi | - | 4 | `del orders[4:]` -> `[GF1, GF4, GF5, GF7]` (trả `7 - 4 = 3`) |

**Đánh giá đề xuất `orders = [o for o in orders if not is_cancelled(o[1])]`:**
- **Không đáp ứng yêu cầu sửa tại chỗ.** Lệnh gán này tạo một đối tượng `list` mới và chỉ gán lại tên biến cục bộ `orders` bên trong hàm, còn biến bên ngoài giữ danh sách gốc vẫn trỏ về `list` cũ chưa thay đổi.
- Kiểm chứng bằng `is`: với `o_comp = [('GF1', 'DONE'), ('GF2', 'CANCELLED')]`, `same_comp = o_comp`, gọi `res_comp = bad_remove(o_comp)` cho `same_comp is res_comp` là `False` và `o_comp` vẫn còn nguyên `[('GF1', 'DONE'), ('GF2', 'CANCELLED')]`.

**Chi phí lệnh cắt đuôi `del orders[write_idx:]`:**
- Tốn `O(n - write_idx)` thao tác (tương ứng số phần tử thừa ở cuối danh sách bị giải phóng, tối đa `n` phần tử).
- Vì thao tác cắt nằm ở đuôi danh sách nên không phải dịch bất kỳ phần tử nào phía trước. Do vòng lặp duyệt một lượt đã là `O(n)` và `n - write_idx <= n`, tổng thời gian vẫn là `O(n) + O(n - write_idx) = O(n)`, không làm thay đổi Big-O của cả hàm.

## 4. keep_last có ghi đè không

Khi `0 < k < n`, ta cần dời `k` đơn cuối ở chỉ số nguồn `read_idx = (n - k) + write_idx` lên chỉ số đích `write_idx` với `write_idx` chạy từ `0` đến `k - 1`.

**Không bị ghi đè đơn chưa kịp dời.** Vì `n - k > 0` nên tại mọi bước luôn có `write_idx < (n - k) + write_idx = read_idx` (luôn dịch về bên trái). Các phần tử từ `0` đến `n - k - 1` là các đơn cũ cần bỏ nên được phép ghi đè; còn nếu vùng nguồn và vùng đích chồng lấp (`k > n - k`), bất kỳ phần tử nào cần giữ nằm ở chỉ số `i` (`n - k <= i < k`) đều được đọc ở bước `write_idx = i - (n - k) < i`, tức là **luôn được dời sang trái trước khi vòng lặp tăng tới chỉ số `i` để ghi đè lên nó**. Sau đó `del orders[k:]` cắt bỏ `n - k` ô thừa ở cuối.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1 (hủy liền nhau): `[('GF1','DONE'), ('GF2','CANCELLED'), ('GF3',' cancelled '), ('GF4','DONE')]`, `remove_cancelled` | Trả `2`, list còn `[('GF1','DONE'), ('GF4','DONE')]` | `2`, `[('GF1', 'DONE'), ('GF4', 'DONE')]` |
| Bẫy 2a (không có đơn hủy): `[('GF1','DONE'), ('GF2','PENDING')]`, `remove_cancelled` | Trả `0`, list giữ nguyên `[('GF1','DONE'), ('GF2','PENDING')]` | `0`, `[('GF1', 'DONE'), ('GF2', 'PENDING')]` |
| Bẫy 2b (toàn bộ đều hủy): `[('GF1','CANCELLED'), ('GF2','Cancelled')]`, `remove_cancelled` | Trả `2`, list thành `[]` | `2`, `[]` |
| Bẫy 3a (`k >= n`): `[('GF1','DONE'), ('GF2','DONE')]`, `keep_last(o, 5)` | Trả `0`, list giữ nguyên `[('GF1','DONE'), ('GF2','DONE')]` | `0`, `[('GF1', 'DONE'), ('GF2', 'DONE')]` |
| Bẫy 3b (`k <= 0`): `[('GF1','DONE'), ('GF2','DONE')]`, `keep_last(o, 0)` | Trả `2`, list thành `[]` | `2`, `[]` |
| Bẫy 4 (sửa tại chỗ): `o = [('GF1','DONE'), ('GF2','CANCELLED'), ('GF3','DONE'), ('GF4','PENDING')]`, `ref = o`, `cleanup_message(o, 1)` | `"Đã xóa 1 đơn hủy, bỏ 2 đơn cũ, còn 1 đơn."`, `ref is o` là `True`, `[('GF4','PENDING')]` | `"Đã xóa 1 đơn hủy, bỏ 2 đơn cũ, còn 1 đơn."`, `ref is o` là `True`, `[('GF4', 'PENDING')]` |
| Bẫy 5 (`200.000` đơn): `big` với `k % 3 == 0` hủy, `cleanup_message(big, 1000)` | `"Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."`, `big[0][0] == 'GF198500'`, `< 1s` | `"Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."`, `GF198500`, `0.0206s` |

## 6. Độ phức tạp

Gọi `n` là số đơn ban đầu, `k` là số đơn giữ lại trong `keep_last` (với `n` là độ dài list truyền vào `keep_last`).

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ (duyệt + `remove`) | `O(n^2)` (trường hợp xấu nhất nhiều đơn hủy) | `O(1)` |
| `remove_cancelled` | `O(n)` | `O(1)` |
| `keep_last` | `O(1)` nếu `k >= n`; `O(n)` nếu `k <= 0` (cắt `del orders[:]`); `O(k + (n - k)) = O(n)` khi `0 < k < n` (dời `k` phần tử và cắt `n - k` phần tử đuôi) | `O(1)` |
