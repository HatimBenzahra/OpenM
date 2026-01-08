#!/usr/bin/env python3
# Script pour calculer la factorielle de 10

def factorial(n):
    """Calcule la factorielle de n."""
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result

if __name__ == "__main__":
    n = 10
    result = factorial(n)
    print(f"La factorielle de {n} est: {result}")
