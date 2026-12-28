"""Tra cứu số hiệu EMS bằng list xếp sẵn và set; đo thời gian, bộ nhớ."""
import random
import re
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Chuẩn hóa và kiểm tra số hiệu EMS."""
    code = str(text).strip().upper()
    if re.fullmatch(r"EE[0-9]{9}VN", code) is None:
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return code


def _lower_bound(codes, target, low, high):
    """Tìm vị trí đầu tiên có giá trị lớn hơn hoặc bằng target."""
    if low >= high:
        return low
    middle = (low + high) // 2
    if codes[middle] < target:
        return _lower_bound(codes, target, middle + 1, high)
    return _lower_bound(codes, target, low, middle)


def _binary_search(codes, target, low, high):
    """Tìm vị trí target; trả -1 nếu không tồn tại."""
    if low > high:
        return -1
    middle = (low + high) // 2
    if codes[middle] == target:
        return middle
    if target < codes[middle]:
        return _binary_search(codes, target, low, middle - 1)
    return _binary_search(codes, target, middle + 1, high)


class Tracker:
    """Kho bưu gửi với list xếp tăng dần và set luôn đồng bộ."""

    def __init__(self, codes=()):
        self.codes = []
        self.code_set = set()
        for raw_code in codes:
            code = check_code(raw_code)
            if code not in self.code_set:
                position = _lower_bound(self.codes, code, 0, len(self.codes))
                self.codes.insert(position, code)
                self.code_set.add(code)

    def has_list(self, code):
        """Kiểm tra bằng tìm kiếm nhị phân, không duyệt tuần tự."""
        position = _binary_search(self.codes, check_code(code), 0, len(self.codes) - 1)
        return position != -1

    def has_set(self, code):
        """Kiểm tra số hiệu trong set."""
        return check_code(code) in self.code_set

    def add(self, text):
        """Nhận bưu gửi; trả về số hiệu chuẩn hóa và vị trí từ 0."""
        code = check_code(text)
        if code in self.code_set:
            raise ValueError(f"Số hiệu đã có: {code}")
        position = _lower_bound(self.codes, code, 0, len(self.codes))
        self.codes.insert(position, code)
        self.code_set.add(code)
        return code, position

    def deliver(self, text):
        """Phát xong và xóa số hiệu khỏi cả hai cấu trúc."""
        code = check_code(text)
        position = _binary_search(self.codes, code, 0, len(self.codes) - 1)
        if position == -1:
            raise ValueError(f"Không có số hiệu: {code}")
        self.codes.pop(position)
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra hàng loạt; trả hai danh sách có và không có theo thứ tự nhập."""
        parts = [part for part in re.split(r"[\s,]+", str(text).strip()) if part]
        if not parts:
            raise ValueError("Chưa nhập số hiệu nào")
        codes = [check_code(part) for part in parts]
        found = []
        missing = []
        for code in codes:
            if code in self.code_set:
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Đo tra cứu list nhị phân và set; trả các dòng (n, ms, ms, KB, KB)."""
    results = []
    rng = random.Random(20)
    for size in sizes:
        codes = ["EE%09dVN" % number for number in range(size)]
        code_set = set(codes)
        query_codes = ["EE%09dVN" % rng.randrange(size) for _ in range(queries)]

        list_seconds = timeit.timeit(
            lambda: [_binary_search(codes, code, 0, size - 1) != -1 for code in query_codes],
            number=1,
        )
        set_seconds = timeit.timeit(
            lambda: [code in code_set for code in query_codes],
            number=1,
        )
        list_kb = sys.getsizeof(codes) / 1024
        set_kb = sys.getsizeof(code_set) / 1024
        results.append((size, list_seconds * 1000, set_seconds * 1000, list_kb, set_kb))
    return results
