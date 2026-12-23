"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import time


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
        normalized_code = check_code(code)
        if normalized_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {normalized_code}")
        normalized_time = check_time(time_text)

        self._items.append((normalized_time, normalized_code))
        self._items.sort()
        self._codes.add(normalized_code)
        return self._items.index((normalized_time, normalized_code)) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        appointment = self._items.pop(0)
        return appointment

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        normalized_code = check_code(code)
        if normalized_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {normalized_code}")
        normalized_time = check_time(time_text)
        appointment = (normalized_time, normalized_code)

        low, high = 0, len(self._items)
        while low < high:
            middle = (low + high) // 2
            if self._items[middle] < appointment:
                low = middle + 1
            else:
                high = middle
        self._items.insert(low, appointment)
        self._codes.add(normalized_code)
        return low + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    classes = {"1": ScheduleV1, "2": ScheduleV2}
    if which not in classes:
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    switched = classes[which](schedule.snapshot())
    switched._codes = set(schedule._codes)
    return switched


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rng = random.Random(7)
    appointments = [
        ("VM%04d" % index, "%02d:%02d" % (rng.randint(7, 16), rng.randint(0, 59)))
        for index in range(max(sizes, default=0))
    ]
    results = []
    for size in sizes:
        rows = appointments[:size]
        timings = []
        for schedule_type in (ScheduleV1, ScheduleV2):
            schedule = schedule_type()
            started = time.perf_counter()
            for code, time_text in rows:
                schedule.add(code, time_text)
            timings.append((time.perf_counter() - started) * 1000)
        results.append((size, timings[0], timings[1]))
    return results
