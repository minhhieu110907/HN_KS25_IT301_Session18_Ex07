"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark

SIZES = (100, 200, 400)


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


def _view_menu(schedule):
    """Chức năng 1: xem lịch hẹn theo thứ tự khám."""
    snap = schedule.snapshot()
    if not snap:
        print("Lịch hẹn đang trống.")
        return
    for idx, (time_text, code) in enumerate(snap, start=1):
        print(f"{idx}. {time_text} | {code}")


def _add_menu(schedule):
    """Chức năng 2: thêm lịch hẹn mới."""
    code = input("Mã hẹn: ")
    time_text = input("Giờ khám (HH:MM): ")
    try:
        pos = schedule.add(code, time_text)
        print(f"Đã thêm, đứng thứ {pos} trong lịch")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _pop_menu(schedule):
    """Chức năng 3: gọi bệnh nhân tiếp theo."""
    try:
        time_text, code = schedule.pop_next()
        print(f"Mời bệnh nhân {code} (hẹn {time_text})")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _switch_menu(schedule):
    """Chức năng 4: chọn giải pháp 1 hoặc 2."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    which = input("Chọn giải pháp: ").strip()
    try:
        new_schedule = switch(schedule, which)
        print(f"Đang dùng giải pháp {which}")
        return new_schedule
    except ValueError as err:
        print(f"Lỗi: {err}")
        return schedule


def _benchmark_menu():
    """Chức năng 5: đo thời gian thêm n lịch hẹn ngẫu nhiên."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_v1, ms_v2 in rows:
        print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            _view_menu(schedule)
        elif choice == "2":
            _add_menu(schedule)
        elif choice == "3":
            _pop_menu(schedule)
        elif choice == "4":
            schedule = _switch_menu(schedule)
        elif choice == "5":
            _benchmark_menu()
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
