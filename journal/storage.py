# Работа с файлами: JSON (сохранить/загрузить) и CSV (экспорт).
# Ошибки файлов (OSError) и неверный формат (ValueError) не перехватываются здесь —
# их показывает меню.
import csv
import json

from .models import GradeBook


def save_json(book, path):
    students = []
    for s in book.list_students():
        students.append({
            "id": s.student_id,
            "name": s.name,
            "group": s.group,
            "grades": s.grades,
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"students": students}, f, ensure_ascii=False, indent=2)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)  # при битом JSON будет ValueError
    book = GradeBook()  # новый журнал: старый не портится, если файл плохой
    try:
        for item in data["students"]:
            book.add_student(item["id"], item["name"], item["group"])
            for grade in item["grades"]:
                book.add_grade(item["id"], grade)
    except (KeyError, TypeError):
        raise ValueError("Неверный формат файла")
    return book


def export_csv(book, path, group=None):
    rows = book.report(group)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "group", "count", "average", "has_debt"])
        for row in rows:
            if row["average"] is None:
                average = ""
            else:
                average = f"{row['average']:.2f}"
            debt = "yes" if row["has_debt"] else "no"
            writer.writerow([row["id"], row["name"], row["group"],
                             row["count"], average, debt])
    return len(rows)
