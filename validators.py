def is_valid_email(email):
    # spec #1: '@' яг НЭГ байх ёстой
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    # spec #3: '@'-ийн өмнөх хэсэг хоосон биш
    if not local:
        return False
    # spec #2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой
    if "." not in domain:
        return False
    # spec #4: test.com домэйныг хүлээж авахгүй
    if domain.lower() == "test.com":
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"