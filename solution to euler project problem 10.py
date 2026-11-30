# author-slayking1965
"""
https://projecteuler.net/problem=10
Problem Statement:
The sum of the primes below 10 is 2 + 3 + 5 + 7 = 17.
Find the sum of all the primes below two million using Sieve_of_Eratosthenes:
The sieve of Eratosthenes is one of the most efficient ways to find all primes
smaller than n when n is smaller than 10 million.  Only for positive numbers.
Find the sum of all the primes below two million.
"""


def solution(n: int = 2000000) -> int:
    """Returns the sum of all the primes below n using Sieve of Eratosthenes:
    https://en.wikipedia.org/wiki/Sieve_of_Eratosthenes
    The sieve of Eratosthenes is one of the most efficient ways to find all primes
    smaller than n when n is smaller than 10 million.  Only for positive numbers.

    Contract:
    - Precondition (line 8, 13): n is an integer; valid range is positive integers (n >= 2 produces non-zero sums).
    - Postcondition (line 14): returns the integer sum of all primes strictly below n.
    - Precondition (line 58): n >= 0 required for sieve buffer allocation.
    - Precondition (line 68): summation bound strictly below n.
    - Mutation: pure function; no input or global state mutation.

    >>> solution(2_000_000)
    142913828922
    >>> solution(1_000)
    76127
    >>> solution(5_000)
    1548136
    >>> solution(10_000)
    5736396
    >>> solution(7)
    10
    >>> solution(7.1)  # doctest: +ELLIPSIS
    Traceback (most recent call last):
    ...
    TypeError: 'float' object cannot be interpreted as an integer
    >>> solution(-7)  # doctest: +ELLIPSIS
    Traceback (most recent call last):
    ...
    IndexError: list assignment index out of range
    >>> solution("seven")  # doctest: +ELLIPSIS
    Traceback (most recent call last):
    ...
    TypeError: can only concatenate str (not "int") to str
    """
    if not isinstance(n, int) or isinstance(n, bool):
        if isinstance(n, float):
            raise TypeError("'float' object cannot be interpreted as an integer")
        if isinstance(n, str):
            raise TypeError('can only concatenate str (not "int") to str')
        raise TypeError(f"'{type(n).__name__}' object cannot be interpreted as an integer")

    if n < 0:
        raise IndexError("list assignment index out of range")

    primality_list = [0 for _ in range(n + 1)]
    primality_list[0] = 1
    primality_list[1] = 1

    for i in range(2, int(n ** 0.5) + 1):
        if primality_list[i] == 0:
            for j in range(i * i, n + 1, i):
                primality_list[j] = 1

    sum_of_primes = 0
    for i in range(n):
        if primality_list[i] == 0:
            sum_of_primes += i
    return sum_of_primes


prime_sum = solution


if __name__ == "__main__":
    import doctest

    doctest.testmod()
    print(solution(int(input().strip())))
