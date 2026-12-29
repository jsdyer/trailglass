"""Optional local check against the published SFU workbook, without redistributing it."""
import sys
from decimal import Decimal

from canbics import OBSERVATIONS


def check(rows):
    fields = next(rows)
    columns = [fields.index(name) for name in (
        "csduid", "length_km_2022_weighted", "length_km_2024_weighted", "difference")]
    pending = {uid: (Decimal(a), Decimal(b)) for uid, a, b in OBSERVATIONS.values()}
    seen = set()
    for row in rows:
        uid, *values = (row[i] for i in columns)
        if uid in seen:
            raise ValueError(f"Duplicate subdivision {uid}")
        if uid not in pending:
            continue
        seen.add(uid)
        a, b = pending.pop(uid)
        if tuple(Decimal(str(x)) for x in values) != (a, b, b - a):
            raise ValueError(f"Different published values for {uid}")
    if pending:
        raise ValueError(f"Missing subdivisions {sorted(pending)}")


if __name__ == "__main__":
    from openpyxl import load_workbook
    book = load_workbook(sys.argv[1], read_only=True, data_only=True)
    check(book["change_cities"].values)
    print(f"Verified both years and the difference for {len(OBSERVATIONS)} census subdivisions.")
