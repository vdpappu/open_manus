def fib2(n):
    """Calculate the nth Fibonacci number multiplied by 2."""
    if n <= 1:
        return n * 2
    return fib2(n-1) + fib2(n-2)

if __name__ == "__main__":
    import sys
    n = int(sys.argv[1])
    print(fib2(n))
