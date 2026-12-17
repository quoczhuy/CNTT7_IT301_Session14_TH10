"""Phát hiện hồ sơ bồi thường bảo hiểm sức khỏe nộp trùng cho Bảo Việt: bản cũ chậm và bản mới."""
import timeit


def make_claims():
    """Có sẵn. Hồ sơ mẫu: (mã hồ sơ, CCCD, ngày khám, số tiền)."""
    return [("HS0001", "001203004567", "2026-11-02", 1250000), ("HS0002", "079204001234", "2026-11-02", 800000),
            ("HS0003", "001203004567", "2026-11-02", 1250000), ("HS0004", "001203004567", "2026-11-03", 1250000),
            ("HS0005", "079204001234", "2026-11-02", 800000), ("HS0006", "001203004567", "2026-11-02", 1250000)]


def duplicates_slow(claims):
    """Có sẵn. Bản cũ: list (mã hồ sơ trùng, mã hồ sơ gốc) theo thứ tự hồ sơ trùng; hai hồ sơ trùng khi cùng
    CCCD, ngày khám, số tiền; hồ sơ gốc là hồ sơ đầu tiên có cùng bộ ba."""
    result = []
    for j in range(len(claims)):
        for i in range(j):
            if claims[i][1:] == claims[j][1:]:
                result.append((claims[j][0], claims[i][0]))
                break
    return result


def duplicates_fast(claims):
    """Bản mới: cùng kết quả với duplicates_slow, mỗi hồ sơ tra một lần."""
    seen = {}
    result = []
    for code, cccd, visit_date, amount in claims:
        key = (cccd, visit_date, amount)
        if key in seen:
            result.append((code, seen[key]))
        else:
            seen[key] = code
    return result


def add_claim(claims, text):
    """Thêm hồ sơ từ "CCCD;ngày;số tiền"; trả mã hồ sơ mới (HS và 4 chữ số, tăng dần)."""
    parts = text.split(";")
    if len(parts) != 3:
        raise ValueError("Hồ sơ phải có dạng CCCD;ngày;số tiền")

    cccd = parts[0].strip()
    visit_date = parts[1].strip()
    amount_text = parts[2].strip()

    if len(cccd) != 12 or not all("0" <= ch <= "9" for ch in cccd):
        raise ValueError("CCCD phải gồm 12 chữ số")

    valid_date = (
        len(visit_date) == 10
        and visit_date[4] == "-"
        and visit_date[7] == "-"
        and all("0" <= ch <= "9" for ch in visit_date[:4] + visit_date[5:7] + visit_date[8:])
        and 1 <= int(visit_date[5:7]) <= 12
        and 1 <= int(visit_date[8:]) <= 31
    )
    if not valid_date:
        raise ValueError("Ngày khám phải có dạng YYYY-MM-DD")

    if not amount_text or not all("0" <= ch <= "9" for ch in amount_text) or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    code = f"HS{len(claims) + 1:04d}"
    claims.append((code, cccd, visit_date, int(amount_text)))
    return code


def workload(n):
    """Có sẵn. n hồ sơ, khoảng một phần mười là hồ sơ trùng."""
    return [("HS%06d" % i, "0012030%05d" % (i % (n - n // 10)), "2026-11-02", 500000) for i in range(n)]


def benchmark(sizes):
    """Mỗi n: (n, ms bản cũ, ms bản mới)."""
    results = []
    for size in sizes:
        claims = workload(size)
        ms_slow = timeit.timeit(lambda: duplicates_slow(claims), number=1) * 1000
        ms_fast = timeit.timeit(lambda: duplicates_fast(claims), number=1) * 1000
        results.append((size, ms_slow, ms_fast))
    return results
