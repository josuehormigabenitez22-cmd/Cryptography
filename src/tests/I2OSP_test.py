import pytest
from I2OSP import i2osp, InvalidInputError, IntegerTooLargeError



# VALID CASES
class TestValidCases:
    def test_zero(self):
        assert i2osp(0, 1) == b"\x00"

    def test_zero_multi_byte(self):
        assert i2osp(0, 4) == b"\x00\x00\x00\x00"

    def test_one(self):
        assert i2osp(1, 1) == b"\x01"

    def test_one_padded(self):
        assert i2osp(1, 4) == b"\x00\x00\x00\x01"

    def test_max_one_byte(self):
        assert i2osp(255, 1) == b"\xff"

    def test_two_bytes(self):
        assert i2osp(256, 2) == b"\x01\x00"

    def test_max_two_bytes(self):
        assert i2osp(65535, 2) == b"\xff\xff"

    def test_large_value(self):
        assert i2osp(0xDEADBEEF, 4) == b"\xde\xad\xbe\xef"

    def test_output_length_respected(self):
        result = i2osp(42, 8)
        assert len(result) == 8

    def test_returns_bytes_type(self):
        assert isinstance(i2osp(1, 1), bytes)



# INVALID TYPES - x
class TestInvalidTypeX:
    def test_x_is_string(self):
        with pytest.raises(InvalidInputError):
            i2osp("5", 1)

    def test_x_is_float(self):
        with pytest.raises(InvalidInputError):
            i2osp(1.0, 1)

    def test_x_is_none(self):
        with pytest.raises(InvalidInputError):
            i2osp(None, 1)

    def test_x_is_bool_true(self):
        with pytest.raises(InvalidInputError):
            i2osp(True, 1)

    def test_x_is_bool_false(self):
        with pytest.raises(InvalidInputError):
            i2osp(False, 1)



# INVALID TYPES — xLen
class TestInvalidTypeXLen:
    def test_xlen_is_string(self):
        with pytest.raises(InvalidInputError):
            i2osp(1, "4")

    def test_xlen_is_float(self):
        with pytest.raises(InvalidInputError):
            i2osp(1, 4.0)

    def test_xlen_is_none(self):
        with pytest.raises(InvalidInputError):
            i2osp(1, None)

    def test_xlen_is_bool_true(self):
        """Bug corregido: True no debe ser aceptado como xLen=1"""
        with pytest.raises(InvalidInputError):
            i2osp(5, True)

    def test_xlen_is_bool_false(self):
        """Bug corregido: False no debe ser aceptado como xLen=0"""
        with pytest.raises(InvalidInputError):
            i2osp(0, False)



# INVALID VALUES
class TestInvalidValues:
    def test_x_negative(self):
        with pytest.raises(InvalidInputError):
            i2osp(-1, 1)

    def test_xlen_zero(self):
        with pytest.raises(InvalidInputError):
            i2osp(0, 0)

    def test_xlen_negative(self):
        with pytest.raises(InvalidInputError):
            i2osp(0, -1)



# OVERFLOW TESTS
class TestOverflow:
    def test_x_too_large_for_one_byte(self):
        with pytest.raises(IntegerTooLargeError):
            i2osp(256, 1)

    def test_x_too_large_for_two_bytes(self):
        with pytest.raises(IntegerTooLargeError):
            i2osp(65536, 2)

    def test_exact_max_does_not_raise(self):
        """El valor máximo exacto debe ser aceptado sin error"""
        i2osp(255, 1)        # no debe lanzar
        i2osp(65535, 2)      # no debe lanzar