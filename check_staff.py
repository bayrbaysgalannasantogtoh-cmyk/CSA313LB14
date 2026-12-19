#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)   # AS_OF-оос 2 жилийн өмнө; үүнээс ӨМНӨХ нь хуучирсан


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """Жишээ болгож U1-ийг бичиж өгсөн. U2-ийг (staff_id зөрчил) ТА нэм."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    # TODO U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    # TODO: заавал талбар хоосон; орлуулагч утгууд ('0', '-', 'мэдээлэл байхгүй' ...)
    return []


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    # TODO: email формат, нэг нүдэнд олон email, огноо, утас/өрөөний формат
    return []


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    # TODO: нэрэнд латин үсэг, илүү зай, хяналттай жагсаалтаас гадуур утга
    return []


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id лавлахад байхгүй. A2: unit_name нь лавлахын нэртэй таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if uid not in units:
            found.append((n, f"A1 unit_id={uid!r} units.csv-д байхгүй"))
        elif r["unit_name"] != units[uid]:
            found.append((n, f"A2 unit_name={r['unit_name']!r}, лавлахад {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 бол хуучирсан (яг 2024-09-01 нь хуучирсан БИШ)."""
    found = []
    for n, r in rows:
        try:
            d = date.fromisoformat(r["updated_at"])
        except ValueError:
            continue          # огноо буруу бол Validity-ийн асуудал, энд тоолохгүй
        if d < STALE_BEFORE:
            found.append((n, "T1 updated_at 2 жилээс илүү шинэчлэгдээгүй"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    # TODO (Ажил 5в)
    return []


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
