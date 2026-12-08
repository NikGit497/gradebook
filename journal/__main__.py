# Консольное меню. Запуск: python -m journal
from .models import GradeBook
from .storage import save_json, load_json, export_csv

MENU = """
=== Журнал успеваемости ===
1 - добавить студента
2 - поставить оценку
3 - отчёт
4 - поиск по имени
5 - удалить студента
6 - сохранить в JSON
7 - загрузить из JSON
8 - экспорт в CSV
0 - выход"""


def ask_yes(question):
    answer = input(question + " (да/нет): ").strip().lower()
    return answer in ("да", "д", "yes", "y")


def add_student(book):
    student_id = input("ID: ")
    name = input("ФИО: ")
    group = input("Группа: ")
    book.add_student(student_id, name, group)
    print("Студент добавлен.")


def add_grade(book):
    student_id = input("ID студента: ")
    text = input("Оценка (2-5): ").strip()
    if not text.lstrip("-").isdigit():
        print("Ошибка: оценка должна быть целым числом.")
        return
    book.add_grade(student_id, int(text))
    print("Оценка добавлена.")


def show_report(book):
    group = input("Группа (пусто - все): ").strip()
    if group == "":
        group = None
    rows = book.report(group)
    if len(rows) == 0:
        print("Студентов нет.")
    for row in rows:
        if row["average"] is None:
            average = "нет оценок"
        else:
            average = f"{row['average']:.2f}"
        debt = "есть долг" if row["has_debt"] else "нет долга"
        print(row["id"], row["name"], row["group"],
              "оценок:", row["count"], "среднее:", average, debt)


def search(book):
    found = book.find_by_name(input("Часть имени: "))
    if len(found) == 0:
        print("Никого не найдено.")
    for s in found:
        print(s.student_id, s.name, s.group)


def remove_student(book):
    student = book.get_student(input("ID студента: "))
    if ask_yes(f"Удалить {student.name}?"):
        book.remove_student(student.student_id)
        print("Студент удалён.")
        return True
    print("Удаление отменено.")
    return False


def main():
    book = GradeBook()
    changed = False  # есть ли несохранённые изменения

    while True:
        print(MENU)
        try:
            choice = input("Выбор: ").strip()

            if choice == "1":
                add_student(book)
                changed = True
            elif choice == "2":
                add_grade(book)
                changed = True
            elif choice == "3":
                show_report(book)
            elif choice == "4":
                search(book)
            elif choice == "5":
                if remove_student(book):
                    changed = True
            elif choice == "6":
                save_json(book, input("Файл JSON: ").strip())
                changed = False
                print("Сохранено.")
            elif choice == "7":
                if not changed or ask_yes("Несохранённые изменения пропадут. Продолжить?"):
                    book = load_json(input("Файл JSON: ").strip())
                    changed = False
                    print("Загружено студентов:", len(book.students))
            elif choice == "8":
                path = input("Файл CSV: ").strip()
                group = input("Группа (пусто - все): ").strip()
                if group == "":
                    group = None
                print("Экспортировано строк:", export_csv(book, path, group))
            elif choice == "0":
                if not changed or ask_yes("Несохранённые изменения пропадут. Выйти?"):
                    break
            else:
                print("Неизвестная команда, выберите пункт от 0 до 8.")
        except (ValueError, OSError) as error:
            print("Ошибка:", error)
        except EOFError:
            break


if __name__ == "__main__":
    main()
