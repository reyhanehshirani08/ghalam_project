from CharList import Char_list

chars = Char_list()

# لیست خالی
assert len(chars) == 0
assert chars.is_empty()

# درج کاراکترها
chars.insert_at(0, "A")
chars.insert_at(1, "B")
chars.insert_at(2, "C")

assert chars.to_string() == "ABC"
assert len(chars) == 3

# درج در وسط
chars.insert_at(1, "X")
assert chars.to_string() == "AXBC"

# حذف از وسط
chars.delete_at(1)
assert chars.to_string() == "ABC"

# حذف اولین کاراکتر
chars.delete_at(0)
assert chars.to_string() == "BC"

# حذف آخرین کاراکتر
chars.delete_at(1)
assert chars.to_string() == "B"

# پاک‌کردن کامل
chars.clear()
assert chars.is_empty()
assert len(chars) == 0

print("Test 1 passed: Char_list")