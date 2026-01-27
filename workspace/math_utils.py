"""
Math Utilities Module

This module provides mathematical utility functions including
factorial calculation and prime number checking.
"""


def factorial(n):
    """
    Calculate the factorial of a non-negative integer.
    
    The factorial of n (denoted as n!) is the product of all positive
    integers less than or equal to n. By definition, 0! = 1.
    
    Args:
        n (int): A non-negative integer
        
    Returns:
        int: The factorial of n
        
    Raises:
        ValueError: If n is negative
        TypeError: If n is not an integer
        
    Examples:
        >>> factorial(5)
        120
        >>> factorial(0)
        1
        >>> factorial(3)
        6
    """
    if not isinstance(n, int):
        raise TypeError("Input must be an integer")
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    
    if n == 0 or n == 1:
        return 1
    
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def is_prime(n):
    """
    Check if a number is prime.
    
    A prime number is a natural number greater than 1 that has no positive
    divisors other than 1 and itself.
    
    Args:
        n (int): The number to check
        
    Returns:
        bool: True if n is prime, False otherwise
        
    Examples:
        >>> is_prime(7)
        True
        >>> is_prime(10)
        False
        >>> is_prime(2)
        True
        >>> is_prime(1)
        False
    """
    if not isinstance(n, int):
        return False
    
    if n < 2:
        return False
    
    if n == 2:
        return True
    
    if n % 2 == 0:
        return False
    
    # Check odd divisors up to square root of n
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    
    return True


if __name__ == "__main__":
    print("=== Math Utilities Module Demo ===\n")
    
    # Demonstrate factorial function
    print("Factorial Function:")
    print("-" * 40)
    test_factorials = [0, 1, 5, 10]
    for num in test_factorials:
        result = factorial(num)
        print(f"factorial({num}) = {result}")
    
    print("\n" + "=" * 40 + "\n")
    
    # Demonstrate is_prime function
    print("Prime Number Checker:")
    print("-" * 40)
    test_primes = [1, 2, 3, 4, 5, 10, 17, 20, 29, 100]
    for num in test_primes:
        result = is_prime(num)
        status = "is prime" if result else "is NOT prime"
        print(f"{num:3d} {status}")
    
    print("\n" + "=" * 40 + "\n")
    
    # Combined example: Find primes and their factorials
    print("Combined Example - Factorials of Prime Numbers:")
    print("-" * 40)
    for num in range(2, 11):
        if is_prime(num):
            fact = factorial(num)
            print(f"{num} is prime, and {num}! = {fact}")
