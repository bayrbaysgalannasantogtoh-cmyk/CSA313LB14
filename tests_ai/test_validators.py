"""
Лаб 14, Ажил 2 - validators.py-ийн AI-гаар үүсгэсэн тестүүд.

Зарчим:
  * Зөвхөн validators.py-ийн docstring-ийн СПЕЦИФИКАЦИЙГ үнэн гэж үзнэ.
  * Кодын одоогийн үр дүнд тааруулж тест бичээгүй.
  * Шаардлагын ID:
      EMAIL-1: '@' яг НЭГ байх
      EMAIL-2: '@'-ийн дараа дор хаяж нэг '.' байх
      EMAIL-3: '@'-ийн өмнөх хэсэг хоосон биш байх
      EMAIL-4: test.com домэйныг хүлээж авахгүй
      PW-WEAK:   урт < 8                      -> 'weak'
      PW-MEDIUM: урт >= 8, тоо ЭСВЭЛ үсэг дутуу -> 'medium'
      PW-STRONG: урт >= 8, тоо БА үсэг байна   -> 'strong'
"""
import os
import sys

import pytest

# tests_ai/ хавтаснаас validators.py (төслийн root) руу зам нээх
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from validators import is_valid_email, password_strength  # noqa: E402


# ======================================================================
# is_valid_email
# ======================================================================
class TestEmailPositive:
    """Бүх шаардлага биелсэн -> True."""

    @pytest.mark.parametrize(
        "email",
        [
            "user@example.com",          # энгийн зөв хаяг
            "a@b.co",                    # docstring-ийн жишээ (b.co), хамгийн богино хэлбэр
            "first.last@mail.example.org",  # local хэсэгт '.', олон түвшинтэй домэйн
            "a@b.c.d",                   # домэйнд олон '.'
            "test@example.com",          # local хэсэг "test" - EMAIL-4 домэйнд л хамаарна
        ],
    )
    def test_valid_emails_return_true(self, email):
        # EMAIL-1..4 бүгд биелсэн үед True байх ёстой
        assert is_valid_email(email) is True


class TestEmailAtSign:
    """EMAIL-1: '@' яг НЭГ байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "userexample.com",   # '@' 0 ширхэг (boundary: 0)
            "",                  # хоосон мөр - '@' байхгүй
            "a@@b.co",           # '@' 2 ширхэг зэрэгцээ (boundary: 2)
            "a@b@c.co",          # '@' 2 ширхэг тусдаа
            "a@b.co@",           # төгсгөлд нэмэлт '@'
            "a@b@c@d.co",        # '@' 3 ширхэг
        ],
    )
    def test_not_exactly_one_at_sign_is_invalid(self, email):
        assert is_valid_email(email) is False


class TestEmailDomainDot:
    """EMAIL-2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "a@b",            # домэйнд '.' огт байхгүй (boundary: 0 цэг)
            "user@localhost",  # '.'-гүй домэйн
            "a.b@c",          # '.' зөвхөн local хэсэгт байна - домэйнд үгүй тул буруу
            "first.last@host",  # дээрхтэй адил, илүү бодит жишээ
        ],
    )
    def test_domain_without_dot_is_invalid(self, email):
        assert is_valid_email(email) is False

    def test_domain_with_exactly_one_dot_is_valid(self):
        # boundary: яг 1 цэг (хамгийн бага зөвшөөрөгдөх)
        assert is_valid_email("a@b.co") is True


class TestEmailLocalPart:
    """EMAIL-3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой."""

    @pytest.mark.parametrize(
        "email",
        [
            "@b.co",          # local хоосон
            "@example.com",   # local хоосон, жирийн домэйн
            "@",              # зөвхөн '@'
        ],
    )
    def test_empty_local_part_is_invalid(self, email):
        assert is_valid_email(email) is False

    def test_single_char_local_part_is_valid(self):
        # boundary: local хэсгийн хамгийн бага урт = 1 тэмдэгт
        assert is_valid_email("x@b.co") is True


class TestEmailBlockedDomain:
    """EMAIL-4: test.com домэйныг хүлээж авахгүй."""

    def test_test_com_is_rejected(self):
        assert is_valid_email("user@test.com") is False

    @pytest.mark.parametrize(
        "email",
        [
            "user@mytest.com",   # test.com-той төстэй боловч ӨӨР домэйн
            "user@test.co",      # төстэй боловч .co
            "user@test.org",     # төстэй боловч .org
            "user@testing.com",  # нэр нь "test"-ээр эхэлсэн ч өөр
            "user@atest.com",    # төгсгөлийн хэсэг нь test.com-той төстэй
        ],
    )
    def test_similar_but_different_domains_are_valid(self, email):
        # Спец зөвхөн яг test.com-ыг хориглосон; төстэй домэйнууд зөвшөөрөгдөнө
        assert is_valid_email(email) is True


# ======================================================================
# password_strength
# ======================================================================
class TestPasswordWeak:
    """PW-WEAK: урт < 8 -> 'weak' (агуулгаас үл хамаарна)."""

    @pytest.mark.parametrize(
        "pw",
        [
            "",            # хоосон (boundary: урт 0)
            "a",           # урт 1
            "Ab1",         # богино ч тоо+үсэгтэй
            "abc1234",     # урт 7, тоо+үсэг (boundary: 8-аас 1-ээр бага)
            "1234567",     # урт 7, зөвхөн тоо
            "abcdefg",     # урт 7, зөвхөн үсэг
            "ab1!@#$",     # урт 7, тэмдэгттэй
        ],
    )
    def test_shorter_than_8_is_weak(self, pw):
        assert password_strength(pw) == "weak"


class TestPasswordMedium:
    """PW-MEDIUM: урт >= 8 боловч тоо ЭСВЭЛ үсэг дутуу -> 'medium'."""

    @pytest.mark.parametrize(
        "pw",
        [
            "abcdefgh",    # урт яг 8 (boundary), зөвхөн үсэг -> тоо дутуу
            "12345678",    # урт яг 8 (boundary), зөвхөн тоо -> үсэг дутуу
            "ABCDEFGHIJKL",  # урт, зөвхөн том үсэг
            "1234567890123",  # урт, зөвхөн тоо
            "!@#$%^&*",    # урт 8, тоо ч үсэг ч үгүй
        ],
    )
    def test_long_but_missing_digit_or_letter_is_medium(self, pw):
        assert password_strength(pw) == "medium"


class TestPasswordStrong:
    """PW-STRONG: урт >= 8, дор хаяж нэг тоо БА нэг үсэг -> 'strong'."""

    @pytest.mark.parametrize(
        "pw",
        [
            "abcd1234",    # урт яг 8 (boundary), тоо+үсэг
            "Passw0rd",    # урт 8, холимог том/жижиг + тоо
            "a1111111",    # зөвхөн 1 үсэг + тоонууд (хамгийн сул "strong")
            "1aaaaaaa",    # зөвхөн 1 тоо + үсгүүд
            "abc123!@#xyz",  # тэмдэгттэй ч тоо+үсэг байна
            "Correct-Horse-Battery-Staple-9",  # маш урт
        ],
    )
    def test_long_with_digit_and_letter_is_strong(self, pw):
        assert password_strength(pw) == "strong"


class TestPasswordBoundary8:
    """8 тэмдэгтийн хил: 7 -> weak, 8 -> weak биш (агуулга ижил)."""

    def test_length_7_vs_8_same_content_type(self):
        assert password_strength("abc1234") == "weak"     # 7
        assert password_strength("abc12345") == "strong"  # 8

        assert password_strength("abcdefg") == "weak"     # 7
        assert password_strength("abcdefgh") == "medium"  # 8


# ======================================================================
# СПЕЦИФИКАЦИ ТОДОРХОЙ БУС тохиолдлууд
# Эдгээрийн хүлээгдэх үр дүнг docstring шийддэггүй тул тест нь
# зориуд skip хийгдсэн. Спецификацийг тодруулсны дараа skip-ийг авч,
# assert-ийг бөглөнө.
# ======================================================================
class TestAmbiguousSpec:
    @pytest.mark.skip(reason="AMBIG-1: домэйны '.' цэгийн хоёр талд тэмдэгт байх ёстой юу? 'a@.com', 'a@b.' хүчинтэй юу?")
    @pytest.mark.parametrize("email", ["a@.com", "a@b.", "a@."])
    def test_dot_without_label_around_it(self, email):
        ...

    @pytest.mark.skip(reason="AMBIG-2: test.com шалгалт том/жижиг үсэг ялгах уу? 'user@TEST.COM'")
    def test_blocked_domain_case_sensitivity(self):
        ...

    @pytest.mark.skip(reason="AMBIG-3: дэд домэйн 'user@mail.test.com' test.com-д хамаарах уу?")
    def test_blocked_domain_subdomain(self):
        ...

    @pytest.mark.skip(reason="AMBIG-4: имэйл дэх хоосон зай, таслал зэрэг хориотой тэмдэгтийн дүрэм тодорхойгүй")
    @pytest.mark.parametrize("email", ["a b@c.co", "a@b .co", " a@b.co", "a@b.co "])
    def test_whitespace_and_illegal_characters(self, email):
        ...

    @pytest.mark.skip(reason="AMBIG-5: str биш оролт (None, тоо) -> False уу, exception үү?")
    @pytest.mark.parametrize("value", [None, 123])
    def test_non_string_input(self, value):
        ...

    @pytest.mark.skip(reason="AMBIG-6: 'үсэг' гэдэгт кирилл (монгол) үсэг, 'тоо' гэдэгт Юникод цифр ('²', '٣') орох уу?")
    @pytest.mark.parametrize("pw", ["нууцүгээ12", "abcdefg²"])
    def test_unicode_letters_and_digits(self, pw):
        ...

    @pytest.mark.skip(reason="AMBIG-7: нууц үгийн урт тооцоонд хоосон зай/тусгай тэмдэгт орох уу? '        ' (8 зай)")
    @pytest.mark.parametrize("pw", ["        ", " abc123 "])
    def test_whitespace_counts_toward_length(self, pw):
        ...
