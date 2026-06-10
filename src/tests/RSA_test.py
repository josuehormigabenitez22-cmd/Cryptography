import pytest
from RSA.compute_n import compute_n, _miller_rabin, RSAKeyError


# ─────────────────────────────────────────────────────────────
# PRIMOS REALES DE 512 BITS — verificados con Miller-Rabin
# ─────────────────────────────────────────────────────────────

P = 11191375327731946999055465651488438192388188210818410236111113569830851621948216613719881508555385326380441987533517051401378409396476340639741077769036323
Q = 10736837638158567246216046331783023884489920132195149612330863617967459222932036554088117662582888500529663167665798166837560034327576668788415510375849269

# Primo pequeño conocido
SMALL_PRIME = 104729
SMALL_COMPOSITE = 104727   # = 3 × 34909



# MILLER-RABIN: valores pequeños conocidos
class TestMillerRabinSmall:

    def test_rejects_zero(self):
        assert _miller_rabin(0) is False

    def test_rejects_one(self):
        assert _miller_rabin(1) is False

    def test_accepts_two(self):
        assert _miller_rabin(2) is True

    def test_accepts_three(self):
        assert _miller_rabin(3) is True

    def test_rejects_four(self):
        assert _miller_rabin(4) is False

    def test_rejects_negative(self):
        assert _miller_rabin(-7) is False

    def test_known_small_primes(self):
        known_primes = [5, 7, 11, 13, 17, 19, 23, 97, 997, 7919, 104729]
        for p in known_primes:
            assert _miller_rabin(p) is True, f"{p} debería ser primo"

    def test_known_small_composites(self):
        known_composites = [4, 6, 9, 15, 25, 49, 100, 561, 104727]
        for c in known_composites:
            assert _miller_rabin(c) is False, f"{c} debería ser compuesto"

    def test_carmichael_561(self):
        """561 = 3×11×17 — engaña a Fermat pero NO a Miller-Rabin."""
        assert _miller_rabin(561) is False

    def test_carmichael_1105(self):
        """1105 = 5×13×17 — otro número de Carmichael."""
        assert _miller_rabin(1105) is False



# MILLER-RABIN: primos grandes reales (512 bits)
class TestMillerRabinLarge:

    def test_accepts_large_prime_p(self):
        assert _miller_rabin(P) is True

    def test_accepts_large_prime_q(self):
        assert _miller_rabin(Q) is True

    def test_rejects_large_even(self):
        assert _miller_rabin(P - 1) is False   # P-1 es par → compuesto

    def test_rejects_large_composite(self):
        """P×Q es compuesto aunque P y Q sean primos."""
        assert _miller_rabin(P * Q) is False

    def test_rejects_p_plus_one(self):
        """P+1 es par → compuesto seguro."""
        assert _miller_rabin(P + 1) is False



# MILLER-RABIN: parámetro rounds
class TestMillerRabinRounds:

    def test_custom_rounds_still_accepts_prime(self):
        assert _miller_rabin(P, rounds=10) is True

    def test_custom_rounds_still_rejects_composite(self):
        assert _miller_rabin(P * Q, rounds=10) is False

    def test_minimum_rounds(self):
        assert _miller_rabin(SMALL_PRIME, rounds=1) is True



# COMPUTE_N: tipos inválidos
class TestComputeNInvalidTypes:

    def test_p_is_string(self):
        with pytest.raises(RSAKeyError):
            compute_n("p", Q)

    def test_q_is_string(self):
        with pytest.raises(RSAKeyError):
            compute_n(P, "q")

    def test_p_is_float(self):
        with pytest.raises(RSAKeyError):
            compute_n(1.5, Q)

    def test_q_is_none(self):
        with pytest.raises(RSAKeyError):
            compute_n(P, None)

    def test_p_is_bool(self):
        with pytest.raises(RSAKeyError):
            compute_n(True, Q)

    def test_q_is_bool(self):
        with pytest.raises(RSAKeyError):
            compute_n(P, False)



# COMPUTE_N: valores inválidos
class TestComputeNInvalidValues:

    def test_p_is_zero(self):
        with pytest.raises(RSAKeyError):
            compute_n(0, Q)

    def test_p_is_one(self):
        with pytest.raises(RSAKeyError):
            compute_n(1, Q)

    def test_q_is_negative(self):
        with pytest.raises(RSAKeyError):
            compute_n(P, -1)

    def test_p_equals_q(self):
        with pytest.raises(RSAKeyError):
            compute_n(P, P)



# COMPUTE_N: tamaño insuficiente
class TestComputeNWeakSize:

    def test_p_too_small(self):
        small_prime = 65537    # primo válido pero solo 17 bits
        with pytest.raises(RSAKeyError, match="p is too small"):
            compute_n(small_prime, Q)

    def test_q_too_small(self):
        small_prime = 65537
        with pytest.raises(RSAKeyError, match="q is too small"):
            compute_n(P, small_prime)



# COMPUTE_N: valores compuestos
class TestComputeNNotPrime:

    def test_p_is_composite(self):
        composite = P * 3
        with pytest.raises(RSAKeyError, match="Miller-Rabin"):
            compute_n(composite, Q)

    def test_q_is_composite(self):
        composite = Q * 3
        with pytest.raises(RSAKeyError, match="Miller-Rabin"):
            compute_n(P, composite)



# COMPUTE_N: proximidad entre p y q
class TestComputeNProximity:

    def test_p_and_q_are_sufficiently_different(self):
        """P y Q de test deben superar el umbral de proximidad."""
        assert abs(P - Q).bit_length() >= 256



# COMPUTE_N: caso válido
class TestComputeNValid:

    def test_returns_product(self):
        assert compute_n(P, Q) == P * Q

    def test_returns_int(self):
        assert isinstance(compute_n(P, Q), int)

    def test_n_bit_length(self):
        assert compute_n(P, Q).bit_length() >= 1024

    def test_deterministic(self):
        """Mismos inputs → mismo output siempre."""
        assert compute_n(P, Q) == compute_n(P, Q)

    def test_commutative(self):
        """p*q == q*p."""
        assert compute_n(P, Q) == compute_n(Q, P)