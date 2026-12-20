
from src.validation.part_number_validator import parse_part_number_table

context = """
Item
Part
Number
Description
6
2C215
HCU (also part of 2C405)
7
2C304
HCU bracket (also part of 2C405)
8
W506424
HCU bracket bolts (3 required)
"""

rows = parse_part_number_table(context)

print("\n===== PARSED TABLE ROWS =====")

for row in rows:
    print(row)

assert len(rows) == 3
assert rows[0]["part_number"] == "2C215"
assert rows[0]["description"].startswith("HCU")
assert rows[1]["part_number"] == "2C304"
assert rows[2]["part_number"] == "W506424"

print("\nPASS: All three table rows were parsed correctly.")
