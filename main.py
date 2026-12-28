"""Menu CLI tra cứu bưu gửi EMS VNPost."""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Chạy menu liên tục; lỗi nghiệp vụ không làm dừng chương trình."""
    tracker = Tracker(make_codes())
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
            break

        if choice == "1":
            if not tracker.codes:
                print("Kho hiện không có bưu gửi.")
            else:
                for index, code in enumerate(tracker.codes):
                    print(f"{index}. {code}")
        elif choice == "2":
            try:
                code, position = tracker.add(input("Số hiệu: "))
                print(f"Đã nhận {code} ở vị trí {position}")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN")
        elif choice == "3":
            try:
                code = tracker.deliver(input("Số hiệu: "))
                print(f"Đã phát {code}")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN")
        elif choice == "4":
            try:
                found, missing = tracker.batch(input("Nhập các số hiệu: "))
                total = len(found) + len(missing)
                print(f"Có {len(found)}/{total} số hiệu trong kho")
                if missing:
                    print("Không có: " + ", ".join(missing))
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Chưa nhập số hiệu nào")
        elif choice == "5":
            print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
            try:
                for n, list_ms, set_ms, list_kb, set_kb in benchmark():
                    print(f"{n} | {list_ms:.1f} | {set_ms:.1f} | {list_kb:.0f} | {set_kb:.0f}")
            except (MemoryError, OverflowError) as error:
                print(f"Lỗi: Không đủ tài nguyên để đo: {error}")
        elif choice == "6":
            print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
