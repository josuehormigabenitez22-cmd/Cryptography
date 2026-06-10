"""
Here we will use I2OSP to convert an integer to a byte string of a specified length. 
I2OSP stands for "Integer to Octet String Primitive". It is a function that takes an 
integer and a desired length in bytes, and returns the corresponding byte string representation 
of the integer.
"""

from typing import Union


class I2OSPError(Exception):
    """Base exception for I2OSP errors."""

class IntegerTooLargeError(I2OSPError):
    """Raised when integer cannot fit into the requested length."""

class InvalidInputError(I2OSPError):
    """Raised when inputs are invalid."""


def i2osp(x: int, xLen: int) -> bytes:           # FIX 2: Union[int, object] → int
    """
    Integer-to-Octet-String Primitive (I2OSP)
    Converts a non-negative integer to a fixed-length byte string.
    This implementation follows cryptographic best practices (RFC 8017 style),
    with strict validation and explicit failure modes.

    Parameters:
        x (int): Non-negative integer to convert
        xLen (int): Desired length of output in bytes

    Returns:
        bytes: Big-endian byte representation of length xLen

    Raises:
        InvalidInputError: If inputs are invalid types or values
        IntegerTooLargeError: If x cannot fit in xLen bytes
    """
    
    # 1. TYPE CHECKING 
    if isinstance(xLen, bool) or not isinstance(xLen, int):  # FIX 1: added bool guard
        raise InvalidInputError("xLen must be an integer (non-bool)")
    if isinstance(x, bool) or not isinstance(x, int):
        raise InvalidInputError("x must be an integer (non-bool)")

    
    # 2. VALUE VALIDATION
    if xLen <= 0:
        raise InvalidInputError("xLen must be positive")
    if x < 0:
        raise InvalidInputError("x must be non-negative")


    # 3. SIZE CHECK: Maximum value representable in xLen bytes
    max_value = (1 << (8 * xLen)) - 1  # equivalent to 256**xLen - 1
    if x > max_value:
        raise IntegerTooLargeError(
            f"Integer too large: requires more than {xLen} bytes"
        )


    # 4. FAST PATH FOR ZERO 
    if x == 0:
        return b"\x00" * xLen


    # 5. CONVERSION 
    result = bytearray(xLen)
    temp = x
    for i in range(xLen - 1, -1, -1):
        result[i] = temp & 0xFF   # equivalent to mod 256 (fast bitmask)
        temp >>= 8                # equivalent to floor division by 256


    # 6. IMMUTABLE OUTPUT
    return bytes(result)