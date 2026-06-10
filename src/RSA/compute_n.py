import secrets


class RSAKeyError(Exception):
    """Base exception for RSA key generation errors."""


# ─────────────────────────────────────────────────────────────
# MILLER-RABIN PROBABILÍSTICO
# Para primos grandes (512+ bits, RSA real)
# 40 rondas → P(falso positivo) < 2^(-80) ← estándar criptográfico
# ─────────────────────────────────────────────────────────────

def _miller_rabin(n: int, rounds: int = 40) -> bool:
    """
    Probabilistic Miller-Rabin primality test for large integers.

    Parameters:
        n      : Integer to test
        rounds : Number of random witness rounds (default 40)
                 - 40 rounds → P(composite passes) < 2^(-80)
                 - FIPS 186-5 requires 5 rounds for 512-bit, but 40 is conservative

    Returns:
        True  → probably prime (error probability < 2^(-80) with rounds=40)
        False → definitely composite
    """
    # Fast-path: small values 
    if n < 2:
        return False
    if n == 2 or n == 3:
        return True
    if n % 2 == 0:
        return False

    # Fast-path: small prime divisors
    _SMALL_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)

    for p in _SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False

    # Descomponer n-1 = 2^r * d  
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    # Rondas probabilísticas con bases aleatorias 
    for _ in range(rounds):
        # secrets.randbelow es criptográficamente seguro (usa os.urandom)
        a = secrets.randbelow(n - 3) + 2    # a ∈ [2, n-2]

        x = pow(a, d, n)      # Python usa square-and-multiply O(log d)

        if x == 1 or x == n - 1:
            continue

        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False                    # definitivamente compuesto

    return True                             # probablemente primo


def compute_n(p: int, q: int) -> int:
    """
    Compute RSA modulus n = p * q with strict cryptographic validation.

    Parameters:
        p (int): First prime factor (minimum 512 bits)
        q (int): Second prime factor (minimum 512 bits)

    Returns:
        int: RSA modulus n = p * q (minimum 1024 bits)

    Raises:
        RSAKeyError: On invalid inputs, weak primes, or insecure key size
    """
    # 1. Type validation  
    if isinstance(p, bool) or isinstance(q, bool):
        raise RSAKeyError("p and q must not be boolean values")
    if not isinstance(p, int) or not isinstance(q, int):
        raise RSAKeyError("p and q must be integers")

    # 2. Value validation 
    if p <= 1 or q <= 1:
        raise RSAKeyError("p and q must be greater than 1")
    if p == q:
        raise RSAKeyError("p and q must be distinct (p == q is insecure)")

    # 3. Individual bit-length check 
    if p.bit_length() < 512:
        raise RSAKeyError(f"p is too small ({p.bit_length()} bits); minimum 512 bits")
    if q.bit_length() < 512:
        raise RSAKeyError(f"q is too small ({q.bit_length()} bits); minimum 512 bits")

    # 4. Primality check (Miller-Rabin, 40 rounds)
    if not _miller_rabin(p):
        raise RSAKeyError("p failed the Miller-Rabin primality test")
    if not _miller_rabin(q):
        raise RSAKeyError("q failed the Miller-Rabin primality test")

    # 5. Proximity check 
    # |p - q| pequeño → factorización de Fermat trivial
    if abs(p - q).bit_length() < 256:
        raise RSAKeyError("|p - q| is too small; p and q are dangerously close")

    # 6. Compute modulus 
    n = p * q

    # 7. Final size check 
    if n.bit_length() < 1024:
        raise RSAKeyError(f"n is too small ({n.bit_length()} bits); minimum 1024 bits")

    return n