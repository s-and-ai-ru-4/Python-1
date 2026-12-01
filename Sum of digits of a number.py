# Python code to calculate the sum of digits of a number, by taking number input from user.

import sys


def get_integer():
    """Prompt up to 3 times for a non-negative integer string and return int or None.

    Complexity (where d is the number of decimal digits in the accepted input):
    - Worst-case retry iterations: O(1) (fixed cap of 3 attempts).
    - Worst-case conversion cost: O(d) character scan in str.isnumeric(), and
      O(d^2) bit/word time in CPython's int(num) base-10-to-binary conversion for
      arbitrary-precision integers (observed scaling across d = 100, 1000, 10000
      in work/R25-T039/; empirical timings are observations, not thresholds).
    """
    for i in range(
        3, 0, -1
    ):  # executes the loop 3 times. Giving 3 chances to the user.
        num = input("enter a number:")
        if num.isnumeric():  # checks if entered input is an integer string or not.
            num = int(
                num
            )  # converting integer string to integer. And returns it to where function is called.
            return num
        else:
            print("enter integer only")
            print(
                f"{i - 1} chances are left"
                if (i - 1) > 1
                else f"{i - 1} chance is left"
            )  # prints if user entered wrong input and chances left.
        continue


def addition(num):
    """
    Returns the sum of the digits of a number.
    Negative numbers are handled using the absolute value.

    Complexity (where d is the number of decimal digits in abs(num)):
    - Unit-cost digit model: worst-case O(d) iterations of `% 10` and `// 10`.
    - Arbitrary-precision integer model (CPython): each `% 10` / `// 10` step
      processes a shrinking multiword integer of O(d) bits, giving O(d^2)
      worst-case bit complexity (consistent with observed timings for
      d = 100, 1000, 10000 in work/R25-T039/; observations are not thresholds).

    Examples:
    >>> addition(123)
    6
    >>> addition(-784)
    19
    """
    Sum = 0
    if type(num) is type(
        None
    ):  # Checks if number type is none or not. If type is none program exits.
        print("Try again!")
        sys.exit()
    num = abs(num) # Handle negative numbers
    while num > 0:  # Addition- adding the digits in the number.
        digit = int(num % 10)
        Sum += digit
        num //= 10
    return Sum  # Returns sum to where the function is called.


if (
    __name__ == "__main__"
):  # this is used to overcome the problems while importing this file.
    number = get_integer()
    Sum = addition(number)
    abs_display = f" (absolute value: {abs(number)})" if number < 0 else ""
    print(f"Sum of digits of {number}{abs_display} is {Sum}")  # Prints the sum
