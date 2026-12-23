"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            print("Tạm biệt!")
            return

        if choice == "1":
            appointments = schedule.snapshot()
            if not appointments:
                print("Lịch hẹn trống.")
            for position, (time_text, code) in enumerate(appointments, start=1):
                print(f"{position}. {time_text} | {code}")
        elif choice == "2":
            try:
                code = input("Mã hẹn: ")
                time_text = input("Giờ khám (HH:MM): ")
                position = schedule.add(code, time_text)
                print(f"Đã thêm, đứng thứ {position} trong lịch")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Tạm biệt!")
                return
        elif choice == "3":
            try:
                time_text, code = schedule.pop_next()
                print(f"Mời bệnh nhân {code} (hẹn {time_text})")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            print("1. Giải pháp 1")
            print("2. Giải pháp 2")
            try:
                which = input("Chọn giải pháp (1/2): ").strip()
                schedule = switch(schedule, which)
                print(f"Đang dùng giải pháp {which}")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Tạm biệt!")
                return
        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for size, v1_ms, v2_ms in benchmark():
                print(f"{size} | {v1_ms:.1f} | {v2_ms:.1f}")
        elif choice == "6":
            print("Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
