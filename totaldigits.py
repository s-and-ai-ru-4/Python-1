# To Find The Total Number Of Digits In A Number

N = int(input("Enter The number"))  # To remove zeros before the number
count = len(str(N))

print(count)

# Complexity:
# Let d be the number of decimal digits of N (d = 1 if N == 0, else floor(log10(abs(N))) + 1).
# Worst-case time for `len(str(N))` in CPython is O(d^2) from base-10 integer-to-string
# conversion plus O(1) for `len(...)`, with O(d) space for the resulting string.
# Empirical scaling across d in {500, 1000, 2000} (excluding input/print I/O) is recorded
# in work/R25-T049/results.json.
