# PHÂN TÍCH - VNPost EMS Tracker CLI

## 1. Thiết kế dữ liệu

- `codes`: list các số hiệu đã chuẩn hóa, không trùng, luôn xếp tăng dần.
- `code_set`: set chứa đúng các phần tử trong `codes`.
- Bất biến sau mỗi thao tác: `set(codes) == code_set` và `codes` tăng dần.
- Số hiệu được bỏ khoảng trắng hai đầu và chuyển thành chữ hoa. Mẫu hợp lệ: `EE` + đúng 9 chữ số ASCII + `VN`.

## 2. Input / Output theo chức năng

| Chức năng | Input | Output thành công | Trường hợp lỗi / biên |
|---|---|---|---|
| 1. Xem kho | Không | Mỗi dòng `vị trí. số hiệu`, vị trí từ 0 | Kho rỗng: thông báo kho không có bưu gửi |
| 2. Nhận | Một số hiệu | `Đã nhận CODE ở vị trí i` | Sai định dạng: lỗi định dạng; trùng: `Số hiệu đã có: CODE`; nhỏ nhất chèn vị trí 0; lớn nhất chèn cuối |
| 3. Phát | Một số hiệu | `Đã phát CODE` | Sai định dạng; không tồn tại: `Không có số hiệu: CODE`; không thay đổi cấu trúc |
| 4. Kiểm tra hàng loạt | Số hiệu cách nhau bằng dấu phẩy / khoảng trắng | `Có k/n số hiệu trong kho`; nếu thiếu in danh sách | Một mã sai định dạng làm cả lượt báo lỗi; rỗng báo `Chưa nhập số hiệu nào` |
| 5. Đo | Không | Bảng thời gian (ms) và kích thước (KB) cho 100k, 200k, 400k | Máy thiếu bộ nhớ có thể không thực hiện được mức 400k |
| 6. Thoát | Lựa chọn 6 | `Kho còn x bưu gửi. Tạm biệt!` | Lựa chọn ngoài 1-6 báo không hợp lệ, menu tiếp tục |

## 3. Luồng chương trình

1. Khởi tạo `Tracker(make_codes())`.
2. In menu, đọc lựa chọn.
3. Gọi đúng phương thức nghiệp vụ. Các phương thức chỉ xử lý dữ liệu, không nhập hoặc in.
4. Bắt `ValueError` ở menu, in tiền tố `Lỗi:`, sau đó quay lại menu.
5. Chọn 6 thì in số bưu gửi còn lại và kết thúc.

## 4. Giải thuật tìm kiếm nhị phân và nhận

### has_list(code)

1. Chuẩn hóa và kiểm tra định dạng mã.
2. Đặt `low = 0`, `high = len(codes) - 1`.
3. Khi `low <= high`, lấy `mid = (low + high) // 2`.
4. Nếu `codes[mid] == code`, trả về có.
5. Nếu mã nhỏ hơn phần tử giữa, tìm nửa trái; ngược lại tìm nửa phải.
6. Nếu khoảng tìm kiếm rỗng, trả về không có.

Chạy tay với kho `[EE100200301VN, EE100200315VN, EE100200342VN]`:
- Tìm `EE100200315VN`: low=0, high=2, mid=1. Phần tử giữa bằng mã cần tìm, kết quả có.
- Tìm mã lớn hơn mọi phần tử `EE999999999VN`: mid=1, mã lớn hơn nên low=2; mid=2, mã lớn hơn nên low=3. Khi low=3 > high=2, kết quả không có. Không truy cập chỉ số 3.

### add(text)

1. Chuẩn hóa và xác thực mã.
2. Kiểm tra trùng bằng set. Nếu có, báo lỗi và không sửa dữ liệu.
3. Tự tìm vị trí chèn bằng tìm kiếm nhị phân lower-bound.
4. Chèn vào list tại vị trí đó và thêm vào set.
5. Trả mã và vị trí.

Hai đầu: mã nhỏ hơn mọi mã được chèn ở vị trí 0; mã lớn hơn mọi mã được chèn ở vị trí len(codes).

### deliver(text)

1. Chuẩn hóa và xác thực mã.
2. Tìm vị trí bằng tìm kiếm nhị phân.
3. Nếu vị trí -1, báo lỗi, không sửa dữ liệu.
4. Xóa đúng vị trí khỏi list và xóa mã khỏi set.
5. Trả mã đã phát.

## 5. Độ phức tạp

Gọi n là số mã trong kho, k là số mã cần kiểm tra hàng loạt.

| Thao tác | List xếp sẵn | Set |
|---|---:|---:|
| Tra cứu | O(log n) | O(1) trung bình |
| Nhận / thêm | O(n) do dịch phần tử khi chèn | O(1) trung bình |
| Phát / xóa | O(n) do dịch phần tử khi xóa | O(1) trung bình |
| In theo thứ tự | O(n) | Cần thêm bước sắp xếp O(n log n) |

Với lớp Tracker, kiểm tra có/không trong set trung bình O(1); tuy nhiên cập nhật đồng thời list vẫn tốn O(n). Hàng loạt k mã dùng set tốn O(k) trung bình; dùng list nhị phân tốn O(k log n).

## 6. Đo thời gian và bộ nhớ

Chức năng 5 tự đo trên máy đang chạy bằng `timeit` và `sys.getsizeof`. Kết quả phụ thuộc phiên bản Python, hệ điều hành và phần cứng. Chạy `python main.py`, chọn 5 để lấy số liệu thực tế và ghi lại phiên bản Python bằng `python --version`.

Bảng tham khảo từ ví dụ đề bài (Python 3.13.18, không phải số đo trên máy người nộp):

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---:|---:|---:|---:|---:|
| 100000 | 13.3 | 3.3 | 782 | 4096 |
| 200000 | 18.8 | 3.9 | 1585 | 8192 |
| 400000 | 28.8 | 5.5 | 3215 | 16384 |

`sys.getsizeof` đo kích thước vùng chứa list/set, không cộng đầy đủ bộ nhớ của các đối tượng chuỗi nằm bên trong.

## 7. Đề xuất cho bưu cục

Chọn set làm cấu trúc chính nếu ưu tiên tốc độ tra cứu liên tục. Tuy nhiên vẫn nên giữ list xếp sẵn khi nhân viên cần in danh sách theo thứ tự, duyệt theo mã kế tiếp, hoặc khi cần cấu trúc gọn hơn về bộ nhớ. Với nghiệp vụ bưu cục vừa tra cứu nhanh vừa cần danh sách có thứ tự, duy trì cả hai cấu trúc là phương án cân bằng; mọi thao tác thêm/xóa phải cập nhật cả hai như Tracker.
