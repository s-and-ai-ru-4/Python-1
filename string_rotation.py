# This program rotates a given string letters by letters
# for example:
# input: "Tie"
# Output: ["ieT", "eTi"]


def rotate(n):
    a = list(n)
    if len(a) == 0:
        return print([])
    l = []
    for _ in range(len(a)):
        a = _shift_left_once(a)
        l.append("".join(a))
    print(l)


def _shift_left_once(chars):
    """Return a new list with elements of chars rotated left by one position."""
    return chars[1:] + chars[:1]


string = str(input())
print("Your input is :", string)
print("The rotation is :")
rotate(string)


# Input : Python
# output :
# The rotation is :
# ['ythonp', 'thonpy', 'honpyt', 'onpyth', 'npytho', 'python']
