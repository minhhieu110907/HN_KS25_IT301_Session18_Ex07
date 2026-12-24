"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        self._items = list(items)
        self._codes = {code for _, code in self._items}

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        c = check_code(code)
        t = check_time(time_text)
        if c in self._codes:
            raise ValueError(f"Mã hẹn đã có: {c}")

        pair = (t, c)
        self._items.append(pair)
        self._codes.add(c)

        # Xếp lại cả lịch bằng Selection sort (O(n^2) mỗi lần thêm)
        n = len(self._items)
        for i in range(n - 1):
            min_idx = i
            for j in range(i + 1, n):
                if self._items[j] < self._items[min_idx]:
                    min_idx = j
            if min_idx != i:
                self._items[i], self._items[min_idx] = self._items[min_idx], self._items[i]

        for idx, item in enumerate(self._items, start=1):
            if item == pair:
                return idx

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        t, c = self._items.pop(0)
        self._codes.remove(c)
        return (t, c)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return self._items[:]


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        c = check_code(code)
        t = check_time(time_text)
        if c in self._codes:
            raise ValueError(f"Mã hẹn đã có: {c}")

        pair = (t, c)
        self._items.append(pair)
        self._codes.add(c)

        # Chèn trực tiếp vào lịch đã xếp (1 lượt Insertion sort, O(n))
        j = len(self._items) - 2
        while j >= 0 and self._items[j] > pair:
            self._items[j + 1] = self._items[j]
            j -= 1
        self._items[j + 1] = pair
        return j + 2


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    choice = str(which).strip()
    if choice == "1":
        return ScheduleV1(schedule.snapshot())
    if choice == "2":
        return ScheduleV2(schedule.snapshot())
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def _fill(kind, pairs):
    s = kind()
    for code, time_text in pairs:
        s.add(code, time_text)


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    results = []
    for n in sizes:
        rng = random.Random(7)
        pairs = [(f"VM{k:04d}", f"{rng.randint(7, 16):02d}:{rng.randint(0, 59):02d}") for k in range(n)]
        ms_v1 = timeit.timeit(lambda: _fill(ScheduleV1, pairs), number=1) * 1000
        ms_v2 = timeit.timeit(lambda: _fill(ScheduleV2, pairs), number=1) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
