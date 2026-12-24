# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

- **Input**:
  - Danh sách lịch hẹn ban đầu (hoặc rỗng), mỗi lịch hẹn là tuple `(gio, ma)` với `gio` dạng `"HH:MM"` (`00:00` đến `23:59`) và `ma` là mã bệnh nhân (chuỗi, tự chuẩn hóa bỏ khoảng trắng và viết hoa).
  - Các thao tác từ người dùng qua CLI: xem lịch hiện tại, thêm lịch mới `(gio, ma)`, chuyển giữa hai phương án cài đặt (`V1` hoặc `V2`), chạy đo thời gian `benchmark`, thoát.
- **Output**:
  - Danh sách lịch hẹn luôn được giữ theo thứ tự `gio` tăng dần (cùng giờ thì giữ thứ tự thêm trước đứng trước - ổn định).
  - Thông báo kết quả từng thao tác trên CLI và bảng số đo thời gian thực thi (ms) giữa `ScheduleV1` và `ScheduleV2` với các cỡ `n = 100, 200, 400`.

## 2. Luồng chương trình

1. Khởi tạo lịch hẹn mặc định bằng `ScheduleV1` (cách 1) hoặc `ScheduleV2` (cách 2) thông qua bộ điều phối `switch`.
2. Hiển thị menu 6 chức năng trong `main.py` và đọc lựa chọn của người dùng.
3. Thực hiện chức năng tương ứng:
   - Xem lịch: in danh sách `(gio, ma)` theo thứ tự hiện có.
   - Thêm lịch: gọi `add(gio, ma)` để chèn đúng vị trí theo giờ.
   - Đổi phương án: chuyển đổi dữ liệu hiện có sang `ScheduleV1` hoặc `ScheduleV2`.
   - Đo benchmark: sinh dữ liệu ngẫu nhiên kích thước `100, 200, 400`, đo tổng thời gian `add` tất cả phần tử của `V1` và `V2` bằng `time.perf_counter()`.
4. Lặp lại cho đến khi người dùng chọn thoát.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 (`ScheduleV1` - Thêm cuối rồi sắp xếp lại)
- **Ý tưởng**: Mỗi lần thêm lịch mới, nối thẳng `(gio, ma)` vào cuối danh sách `self._ds`, sau đó chạy lại thuật toán sắp xếp chọn (Selection Sort) trên toàn bộ danh sách để đưa các phần tử về đúng thứ tự giờ tăng dần. Để giữ ổn định khi cùng giờ, khi tìm phần tử nhỏ nhất ở bước `i`, chỉ cập nhật `min_idx = j` nếu `ds[j][0] < ds[min_idx][0]` (hoặc dùng Insertion Sort / Bubble Sort ổn định; ở đây `ScheduleV1` dùng thuật toán sắp xếp trên toàn mảng sau mỗi lần `append`).
- **Hình minh họa sau khi thêm `("07:00", "VM1005")` vào danh sách `[("08:00", "VM1001"), ("09:30", "VM1002")]`**:
  ```text
  Bước 1 (append vào cuối):
    [("08:00", "VM1001"), ("09:30", "VM1002"), ("07:00", "VM1005")]
  Bước 2 (sắp xếp lại toàn bộ danh sách):
    [("07:00", "VM1005"), ("08:00", "VM1001"), ("09:30", "VM1002")]
  ```
- **Mã giả `ScheduleV1.add(gio, ma)`**:
  ```text
  them (gio, ma) vao cuoi ds
  lap i tu 0 den len(ds) - 2:
      min_idx = i
      lap j tu i + 1 den len(ds) - 1:
          neu ds[j].gio < ds[min_idx].gio:
              min_idx = j
      neu min_idx != i:
          doi cho (hoac chen giu thu tu on dinh)
  ```

### Giải pháp 2 (`ScheduleV2` - Giữ danh sách luôn có thứ tự khi chèn)
- **Ý tưởng**: Luôn duy trì bất biến rằng `self._ds` đã được sắp theo `gio` tăng dần trước khi thêm phần tử mới. Khi có `(gio, ma)` mới, thêm một ô trống ở cuối rồi dời các phần tử có `gio` lớn hơn hẳn phần tử mới (`ds[j][0] > gio`) sang phải 1 vị trí (giống 1 bước của Insertion Sort) để chèn đúng chỗ mà vẫn giữ ổn định cho các lịch cùng giờ.
- **Hình minh họa sau khi thêm `("07:00", "VM1005")` vào `[("08:00", "VM1001"), ("09:30", "VM1002")]`**:
  ```text
  Ban đầu:   [("08:00", "VM1001"), ("09:30", "VM1002"), None]
  Dời 09:30: [("08:00", "VM1001"), None, ("09:30", "VM1002")]
  Dời 08:00: [None, ("08:00", "VM1001"), ("09:30", "VM1002")]
  Chèn 07:00:[("07:00", "VM1005"), ("08:00", "VM1001"), ("09:30", "VM1002")]
  ```
- **Mã giả `ScheduleV2.add(gio, ma)`**:
  ```text
  j = len(ds) - 1
  them (gio, ma) vao cuoi ds
  trong khi j >= 0 va ds[j].gio > gio:
      ds[j + 1] = ds[j]
      j = j - 1
  ds[j + 1] = (gio, ma)
  ```

## 4. Số phép so sánh mỗi lần thêm

Giả sử hiện đã có $k$ lịch hẹn trong danh sách ($k$ chạy từ $0$ đến $n - 1$):
- **`ScheduleV1.add`**: Sau khi nối phần tử thứ $k+1$ vào cuối, danh sách có độ dài $m = k + 1$. Nếu chạy lại toàn bộ sắp xếp bậc hai ($O(m^2)$), số phép so sánh trong 1 lần `add` là khoảng $\frac{m(m-1)}{2} = \Theta(k^2)$ dù phần tử mới đứng đầu hay cuối. Tổng số phép so sánh cho $n$ lần thêm là $\sum_{k=1}^{n} \Theta(k^2) = \Theta(n^3)$.
- **`ScheduleV2.add`**: Chỉ duyệt ngược từ cuối về vị trí chèn:
  - Tốt nhất (giờ mới $\ge$ giờ cuối cùng): chỉ tốn **1** phép so sánh (`O(1)`).
  - Xấu nhất (giờ mới nhỏ hơn tất cả, chèn đầu danh sách): tốn $k$ phép so sánh (`O(k)`).
  - Trung bình: tốn khoảng $\frac{k}{2}$ phép so sánh (`O(k)`). Tổng cho $n$ lần thêm là $\Theta(n^2)$.

## 5. So sánh 5 tiêu chí và số đo

### Bảng so sánh 5 tiêu chí
| Tiêu chí | `ScheduleV1` (Thêm cuối + Sắp xếp lại) | `ScheduleV2` (Chèn giữ thứ tự) |
| :--- | :--- | :--- |
| 1. Độ phức tạp mỗi lần `add` | $O(n^2)$ | $O(n)$ (tốt nhất $O(1)$) |
| 2. Độ phức tạp cho $n$ lần `add` | $O(n^3)$ | $O(n^2)$ |
| 3. Bộ nhớ phụ | $O(1)$ (sắp xếp tại chỗ) | $O(1)$ (dịch chuyển tại chỗ) |
| 4. Tính ổn định (cùng giờ) | Cần cẩn thận khi đổi chỗ (hoặc dùng chèn) | Tự nhiên ổn định nhờ điều kiện `>` |
| 5. Tận dụng dữ liệu đã sắp sẵn | Không, luôn lặp lại toàn bộ | Có, dừng ngay khi gặp phần tử $\le$ giờ mới |

### Bảng số đo thực tế trên máy
Môi trường đo: Python 3.14.2 (AMD64) trên Windows, chạy `lich_hen.benchmark((100, 200, 400))`:

| Số lượng lịch ($n$) | `ScheduleV1` (ms) | `ScheduleV2` (ms) | Tỉ lệ (`V1 / V2`) |
| :---: | :---: | :---: | :---: |
| 100 | 26.07 | 0.88 | ~29.6x |
| 200 | 347.37 | 4.78 | ~72.6x |
| 400 | 3108.94 | 18.17 | ~171.1x |

Nhận xét: Khi $n$ tăng gấp đôi (200 lên 400), thời gian `V1` tăng gần $2^3 = 8.9$ lần (từ 347.4 ms lên 3108.9 ms), khớp với độ phức tạp $O(n^3)$. Trong khi đó `V2` tăng khoảng $2^2 = 3.8$ lần (từ 4.8 ms lên 18.2 ms), khớp với $O(n^2)$.

## 6. Lựa chọn

Chọn **`ScheduleV2`** cho hệ thống quản lý lịch hẹn Vinmec vì:
- Tốc độ vượt trội rõ rệt (nhanh hơn ~171 lần ở $n=400$), tránh treo giao diện khi lượng đặt lịch trong ngày tăng cao.
- Tận dụng được tính chất danh sách đã sắp sẵn ở các bước trước đó và đảm bảo giữ nguyên thứ tự đặt lịch trước/sau khi trùng giờ.
- Không tốn thêm bộ nhớ phụ ngoài danh sách đang lưu.
