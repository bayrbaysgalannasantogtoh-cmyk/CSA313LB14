"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import check_uniqueness, check_timeliness, check_accuracy


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


# ---- Uniqueness
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


# ---- Timeliness
def test_t1_stale_record_is_found():
    rows = rows_of(row(updated_at="2024-08-31"))
    assert [n for n, _ in check_timeliness(rows)] == [2]


def test_t1_boundary_date_is_not_stale():
    # яг 2024-09-01 нь хуучирсан БИШ (толь: < 2024-09-01)
    rows = rows_of(row(updated_at="2024-09-01"))
    assert check_timeliness(rows) == []


def test_t1_fresh_record_is_clean():
    assert check_timeliness(rows_of(row())) == []


# ---- Accuracy
UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U10": "Номын сан",
}


def test_a2_mismatched_unit_name_is_found():
    rows = rows_of(row(unit_id="U01", unit_name="Номын сан"))
    found = check_accuracy(rows, UNITS)
    assert len(found) == 1
    assert found[0][0] == 2
    assert "A2" in found[0][1]


def test_a1_missing_unit_id_is_found():
    rows = rows_of(row(unit_id="U99", unit_name="Номын сан"))
    found = check_accuracy(rows, UNITS)
    assert len(found) == 1
    assert found[0][0] == 2
    assert "A1" in found[0][1]


def test_a_clean_row_has_no_issues():
    assert check_accuracy(rows_of(row()), UNITS) == []

# TODO: Completeness, Validity, Consistency, U2-ийн тестүүд

