# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch | Không có | Các lịch theo thứ tự `HH:MM`, rồi mã hẹn; ví dụ `1. 07:45 \| VM1002` | Lịch rỗng: `Lịch hẹn trống.` |
| 2. Thêm lịch | Mã `VM` + 4 chữ số và giờ `HH:MM` | Chuẩn hóa mã thành chữ hoa; thêm đúng thứ tự rồi in vị trí bắt đầu từ 1 | Mã sai: `Mã hẹn phải có dạng VM và 4 chữ số`; mã đang có: `Mã hẹn đã có: <mã>`; giờ ngoài 07:00–17:00 hoặc sai dạng: `Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi tiếp theo | Không có | Lấy và in lịch sớm nhất theo giờ, sau đó theo mã | Lịch rỗng: `Không còn lịch hẹn` |
| 4. Chọn giải pháp | `1` hoặc `2` ở menu phụ | Đổi cách lưu/xử lý, giữ nguyên các lịch hiện tại | Lựa chọn khác: `Giải pháp phải là 1 hoặc 2`; mã đã có trong lịch vẫn bị từ chối sau khi đổi |
| 5. Đo | Không có; chạy với n = 100, 200, 400 | Bảng thời gian thêm n lịch bằng hai giải pháp, đơn vị ms | Không thay đổi lịch đang dùng |
| 6. Thoát | Không có | In `Tạm biệt!` và kết thúc | — |
| Menu chính | Một lựa chọn từ 1 đến 6 | Thực hiện chức năng tương ứng | Khác 1–6: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Các bẫy cần lưu ý: nếu cùng giờ thì mã nhỏ hơn đứng trước, kể cả khi thêm vào giữa nhóm; V1 và V2 cho cùng vị trí, lịch và thông báo lỗi. Mã đã được dùng không thể thêm lại, kể cả sau khi gọi bệnh nhân hoặc đổi giải pháp. Giải pháp 2 tìm vị trí bằng tìm kiếm nhị phân, đáp ứng mục tiêu 5.000 lần thêm trong dưới 2 giây trên máy kiểm tra. Menu phụ chỉ chấp nhận `1` hoặc `2`.

## 2. Luồng chương trình

1. Tạo lịch mẫu bằng `make_schedule()`; bắt đầu với `ScheduleV2`.
2. Lặp menu đến khi chọn thoát. Mỗi thao tác thêm kiểm tra mã, mã trùng và giờ trước khi cập nhật lịch.
3. Hai lớp dùng chung thứ tự khóa `(giờ, mã)`. Mã được chuẩn hóa chữ hoa; giờ được kiểm tra theo định dạng và khoảng cho phép.
4. Khi đổi giải pháp, `switch()` tạo đối tượng lớp mới từ bản chụp lịch đang có nên danh sách và tập mã đang dùng không bị mất.
5. Phép đo tạo dữ liệu riêng và đo thời gian thêm; không ảnh hưởng lịch của người dùng.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

**Giải pháp 1 — `ScheduleV1`:** giữ lịch trong danh sách. Mỗi lần thêm, nối lịch hẹn vào cuối rồi sắp xếp toàn bộ danh sách theo `(giờ, mã)`. Dễ hiểu, nhưng luôn làm lại công việc sắp xếp và tốn thời gian khi lịch dài.

**Giải pháp 2 — `ScheduleV2`:** danh sách luôn được sắp thứ tự. Tìm vị trí bằng tìm kiếm nhị phân, sau đó chèn tại vị trí đó; không sắp xếp lại toàn bộ danh sách. Chèn vào mảng Python vẫn cần dịch chuyển phần tử.

Với lịch mẫu sau khi thêm `VM1005` lúc `07:00`, cả hai cho cùng lịch:

```text
1. 07:00 | VM1005
2. 07:45 | VM1002
3. 08:30 | VM1001
4. 08:30 | VM1004
5. 10:15 | VM1003
```

Mã giả:

```text
V1.add(code, time):
    kiểm tra/chuẩn hóa code và time; từ chối code trùng
    thêm (time, code) vào cuối danh sách
    sắp xếp danh sách theo (time, code)
    trả vị trí của (time, code), đếm từ 1

V2.add(code, time):
    kiểm tra/chuẩn hóa code và time; từ chối code trùng
    dùng tìm kiếm nhị phân tìm vị trí đầu tiên có khóa >= (time, code)
    chèn tại vị trí đó; ghi nhận code
    trả vị trí + 1
```

## 4. Số phép so sánh mỗi lần thêm

Gọi `n` là số lịch hẹn trước khi thêm. Với V1, sắp xếp `n + 1` phần tử cần tối đa bậc `O(n log n)` phép so sánh với thuật toán sắp xếp tổng quát (và có thể gần `O(n)` khi dữ liệu gần có thứ tự). Vị trí trả về được tìm bằng một lượt tuyến tính. Với V2, tìm vị trí cần tối đa `ceil(log2(n + 1))` phép so sánh khóa; bước dịch chuyển để chèn có thể mất `O(n)` thời gian nhưng không so sánh lại toàn lịch.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ thêm | Sắp xếp lại danh sách; tăng chậm hơn khi lịch lớn | Tìm vị trí nhanh; dịch chuyển phần tử nhưng không sắp xếp lại |
| Bộ nhớ | O(n), cộng vùng làm việc của sort | O(n); danh sách và tập mã |
| Độ dễ đọc | Rất dễ hiểu | Cần hiểu tìm kiếm nhị phân |
| Dễ bảo trì | Đơn giản, ít logic | Vẫn dễ bảo trì; cần giữ bất biến danh sách đã sắp |
| Phù hợp bối cảnh | Tốt cho danh sách nhỏ, ít lần thêm | Phù hợp tổng đài/app thêm liên tục và lịch lớn |

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 100 | 0.4 | 0.2 |
| 200 | 1.0 | 0.4 |
| 400 | 3.6 | 0.9 |

Phiên bản Python: 3.11.9. Đo trên môi trường làm bài bằng chức năng 5; thời gian thực tế có thể dao động theo máy và mức tải.

## 6. Lựa chọn

Chọn giải pháp 2 cho lịch hẹn hoạt động thực tế: lịch được thêm liên tục và có thể lên đến hàng nghìn lượt. Cách này không sắp xếp lại toàn bộ lịch ở mỗi lần thêm, vẫn giữ cùng thứ tự và thông báo như giải pháp 1, đồng thời đáp ứng yêu cầu hiệu năng. Giải pháp 1 được giữ lại để đối chiếu và làm mốc đo.
