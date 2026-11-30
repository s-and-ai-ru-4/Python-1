"""
although there is function to find gcd in python but this is the code which
takes two inputs and prints gcd of the two.
"""

a = int(input("Enter number 1 (a): "))
b = int(input("Enter number 2 (b): "))

candidate = 1
gcd = -1
while candidate <= a and candidate <= b:
    if a % candidate == 0 and b % candidate == 0:
        gcd = candidate
    candidate += 1

print("\nGCD of {0} and {1} = {2}".format(a, b, gcd))
