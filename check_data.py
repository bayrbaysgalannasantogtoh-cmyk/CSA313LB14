import csv
import re
import sys

EXPECTED_ROWS = 20
FIELDS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_rows(path):
    """(мөрийн_дугаар, мөр) жагсаалт. Толгой = 1, эхний өгөгдөл = 2."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(enumerate(csv.DictReader(f), start=2))


def check_empty(rows):
    """Хоосон талбар."""
    problems = []
    for n, row in rows:
        for field in FIELDS:
            if (row.get(field) or "").strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")
    return problems


def check_email_format(rows):
    problems = []
    for n, row in rows:
        email = (row.get("email") or "").strip()
        if email == "":
            continue
        if not EMAIL_RE.match(email):
            problems.append(f"Мөр {n}: {email} — и-мэйлийн формат буруу")
    return problems


def check_duplicates(rows):
    problems = []
    seen = {}
    for n, row in rows:
        email = (row.get("email") or "").strip().lower()
        if email == "":
            continue
        if email in seen:
            problems.append(f"Мөр {n}: {row.get('email')} давхардсан (Мөр {seen[email]}-тай)")
        else:
            seen[email] = n
    return problems


def check_age_range(rows):
    problems = []
    for n, row in rows:
        raw_age = (row.get("age") or "").strip()
        if raw_age == "":
            continue
        try:
            age = int(raw_age)
        except ValueError:
            problems.append(f"Мөр {n}: age={raw_age} — тоо биш")
            continue
        if not (0 < age < 120):
            problems.append(f"Мөр {n}: age={age} — мужаас гадуур")
    return problems


def row_number(problem):
    """'Мөр 12: ...' -> 12. Мөрийн дугааргүй мессеж (мөрийн тоо) эхэнд гарна."""
    if problem.startswith("Мөр "):
        return int(problem.split()[1].rstrip(":"))
    return 0


def main():
    if len(sys.argv) < 2:
        print("Хэрэглээ: python check_data.py <file.csv>")
        sys.exit(2)
    path = sys.argv[1]
    try:
        rows = read_rows(path)
    except FileNotFoundError:
        print(f"Файл олдсонгүй: {path}")
        sys.exit(2)

    problems = []
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо {len(rows)}, {EXPECTED_ROWS} байх ёстой")
    for check in (check_empty, check_email_format, check_duplicates, check_age_range):
        problems += check(rows)

    problems.sort(key=row_number)  # тогтвортой эрэмбэ: нэг мөрийн асуудлууд дарааллаа хадгална

    for p in problems:
        print(p)
    print(f"Нийт {len(rows)} мөр шалгав, {len(problems)} асуудал олдлоо")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
