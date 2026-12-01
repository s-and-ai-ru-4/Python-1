def fib(n: int) -> int:
    """Return the n-th Fibonacci number using zero-based indexing.

    Contract:
    - Input: non-negative integer ``n`` (``n >= 0``).
    - Output: ``int`` where ``fib(0) == 0``, ``fib(1) == 1``, and
      ``fib(n) == fib(n - 1) + fib(n - 2)`` for ``n >= 2``.
    - Side effects / mutation: pure function; performs no I/O and mutates no state.
    """
    if n == 0 or n == 1:
        return n
    else:
        return fib(n - 1) + fib(n - 2)
