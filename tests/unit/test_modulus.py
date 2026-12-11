import pytest

from app.operations import modulus


@pytest.mark.parametrize(("dividend", "divisor", "expected"), [
    (17, 5, 2),
    (-17, 5, -2),
    (17, -5, 2),
    (7.5, 2, 1.5),
    (0, 5, 0),
])
def test_modulus_remainder(dividend, divisor, expected):
    assert modulus(dividend, divisor) == expected


def test_modulus_rejects_zero_divisor():
    with pytest.raises(ValueError, match="Modulus by zero"):
        modulus(17, 0)
