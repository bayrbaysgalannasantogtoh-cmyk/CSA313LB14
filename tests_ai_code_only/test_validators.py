import pytest

from validators import is_valid_email, password_strength


# =========================
# EMAIL VALIDATION TESTS
# =========================

@pytest.mark.parametrize("email", [
    "user@example.com",
    "hello@gmail.com",
    "test123@domain.org",
])
def test_valid_email_accepts_valid_addresses(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize("email", [
    "user@@example.com",
    "userexample.com",
    "user@domain.com@extra.com",
])
def test_email_must_contain_exactly_one_at_symbol(email):
    assert is_valid_email(email) is False


def test_email_local_part_must_not_be_empty():
    assert is_valid_email("@example.com") is False


def test_email_domain_must_contain_dot():
    assert is_valid_email("user@examplecom") is False


def test_test_com_domain_is_rejected():
    assert is_valid_email("user@test.com") is False


# =========================
# PASSWORD STRENGTH TESTS
# =========================

@pytest.mark.parametrize("password", [
    "",
    "abc",
    "1234567",
    "abcdefg",
])
def test_password_shorter_than_eight_characters_is_weak(password):
    assert password_strength(password) == "weak"


@pytest.mark.parametrize("password", [
    "abcdefgh",
    "12345678",
])
def test_password_without_both_letters_and_digits_is_medium(password):
    assert password_strength(password) == "medium"


@pytest.mark.parametrize("password", [
    "abc12345",
    "Password1",
    "1234abcd",
])
def test_password_with_letters_and_digits_is_strong(password):
    assert password_strength(password) == "strong"


def test_password_with_exactly_eight_characters():
    assert password_strength("abcd1234") == "strong"
