import pytest

from anpr.uae import parse_uae


@pytest.mark.parametrize("text,code,number", [
    ("A12345", "A", "12345"), ("AB1234", "AB", "1234"), ("k 9 8 7", "K", "987"),
    ("12345", None, "12345"),
])
def test_valid_formats(text, code, number):
    r = parse_uae(text)
    assert r.valid and r.code == code and r.number == number and not r.corrected


def test_joined_digits_not_split():
    r = parse_uae("1212345")
    assert r.valid and r.code is None and r.number == "1212345"


def test_fixes_letter_o_and_i_in_digits():
    r = parse_uae("A1234O")
    assert r.valid and r.corrected and r.code == "A" and r.number == "12340"


@pytest.mark.parametrize("text", ["", "ABC123", "A123456", "ABCDEF", "A-"])
def test_rejects_other_formats(text):
    assert not parse_uae(text).valid


def test_does_not_guess_emirate():
    assert "emirate" not in parse_uae("A12345").to_dict()
