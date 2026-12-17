"""Nghiên cứu sự thay đổi kích thước (sys.getsizeof) của dict trong CPython khi thêm 200 khóa."""

import sys


if __name__ == "__main__":
    d = {}
    prev_size = sys.getsizeof(d)
    print(f"Khởi tạo (0 khóa): {prev_size} bytes")

    for i in range(1, 201):
        d[f"K{i:03d}"] = i
        cur_size = sys.getsizeof(d)
        if cur_size != prev_size:
            print(f"Sau khi thêm khóa thứ {i:3d}: {prev_size} -> {cur_size} bytes")
            prev_size = cur_size
