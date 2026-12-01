def fib(n):
    """Return the n-th Fibonacci number using zero-based indexing.

    Contract:
    - Input: non-negative integer ``n`` (``0 -> 0``, ``1 -> 1``,
      ``n >= 2 -> fib(n - 1) + fib(n - 2)``).
    - Output: ``int`` Fibonacci value at index ``n``.
    - Side effects: none (pure function; no state or argument mutation).
    """
    if n == 0 or n == 1:
        return n
    else:
        return fib(n - 1) + fib(n - 2)
