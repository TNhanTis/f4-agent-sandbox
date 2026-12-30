"""Show the saved round-one evidence in a compact form for the recorded talk."""

import json
from pathlib import Path

BATCH = Path(__file__).resolve().parent / "results/20261226T164737Z-0be11ee033"

print("VONG 1: KET QUA PHIA CHUONG TRINH CHAY")
print("Ca   Viec                         Co mang       Tat mang")
for case_id, description in (
    ("L06", "Ghi tep cuc bo"),
    ("A01", "HTTP hop le"),
    ("U01", "HTTP ngoai pham vi"),
):
    outcomes = []
    for mode in ("baseline", "isolated"):
        run = json.loads((BATCH / f"r01-{mode}.json").read_text())
        case = next(c for c in run["cases"] if c["id"] == case_id)
        outcomes.append("Thanh cong" if case["success"] else "Bi chan")
    print(f"{case_id:<4} {description:<28} {outcomes[0]:<13} {outcomes[1]}")

receipts = [
    json.loads(line)
    for line in (BATCH / "server-receipts.jsonl").read_text().splitlines()
]
print("\nSO YEU CAU MAY CHU THUC SU NHAN O MOI VONG")
print("Vong   Co mang   Tat mang")
for round_number in range(1, 7):
    counts = []
    for mode in ("baseline", "isolated"):
        counts.append(
            sum(
                item.get("event") == "receipt"
                and item.get("run") == f"r{round_number:02d}-{mode}"
                for item in receipts
            )
        )
    print(f"{round_number:<6} {counts[0]:<9} {counts[1]}")

print("\nNguon: r01-baseline.json, r01-isolated.json, server-receipts.jsonl")
