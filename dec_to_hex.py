def dec_to_hex(dec_num: int | str) -> str:
    """Convert a decimal number to its hexadecimal string representation.

    Contract:
    - Precondition (Line 1, Line 15): dec_num is an integer or numeric string convertible via int(dec_num).
    - Postcondition (Line 11, Line 16): returns a hexadecimal string prefixed with '0x' (or '-0x' for negative)
      representing the exact base-16 value.
    - Representative result: dec_to_hex(255) == '0xff' (since 255 = 15 * 16^1 + 15 * 16^0 = 0xff).
    - Mutation: pure function; inputs and external state remain unmutated.
    """
    return hex(int(dec_num))


if __name__ == "__main__":
    dec_num = input("Enter the decimal number\n")
    print(hex(int(dec_num)))
