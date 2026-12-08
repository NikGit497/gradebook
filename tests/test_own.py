import csv
import os
import tempfile
import unittest

from journal import GradeBook, save_json, load_json, export_csv


def make_book():
    book = GradeBook()
    book.add_student("1", "Иван Петров", "ИС-21")
    book.add_student("2", "Анна Смирнова", "ИС-21")
    book.add_student("3", "Иван Петров", "ИС-22")  # тёзка, другой ID
    for g in (5, 4, 5):
        book.add_grade("1", g)
    for g in (2, 5):
        book.add_grade("2", g)
    return book


class TestGradeBook(unittest.TestCase):
    def test_average_of_one_student(self):
        book = make_book()
        self.assertAlmostEqual(book.get_student("1").average(), 14 / 3)

    def test_no_grades_means_no_average_and_no_debt(self):
        student = make_book().get_student("3")
        self.assertIsNone(student.average())
        self.assertFalse(student.has_debt())

    def test_debt_is_a_grade_two(self):
        book = make_book()
        self.assertTrue(book.get_student("2").has_debt())
        self.assertFalse(book.get_student("1").has_debt())

    def test_bad_grades(self):
        book = make_book()
        for bad in (1, 6, 3.5, "4", True):
            with self.assertRaises(ValueError):
                book.add_grade("1", bad)
        self.assertEqual(len(book.get_student("1").grades), 3)

    def test_duplicate_and_missing_id(self):
        book = make_book()
        with self.assertRaises(ValueError):
            book.add_student("1", "Другой", "ИС-21")
        with self.assertRaises(ValueError):
            book.get_student("99")

    def test_search_ignores_case(self):
        ids = [s.student_id for s in make_book().find_by_name("иВАН")]
        self.assertEqual(ids, ["1", "3"])

    def test_report_by_group(self):
        book = make_book()
        self.assertEqual(len(book.report("ИС-21")), 2)
        self.assertEqual(len(book.report()), 3)


class TestFiles(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def path(self, name):
        return os.path.join(self.folder.name, name)

    def test_json_save_and_load(self):
        book = make_book()
        save_json(book, self.path("a.json"))
        self.assertEqual(load_json(self.path("a.json")).report(), book.report())

    def test_bad_json_file(self):
        with open(self.path("bad.json"), "w", encoding="utf-8") as f:
            f.write("{не json")
        with self.assertRaises(ValueError):
            load_json(self.path("bad.json"))
        with self.assertRaises(OSError):
            load_json(self.path("нет_такого.json"))

    def test_csv_with_comma_and_quotes_in_name(self):
        book = GradeBook()
        book.add_student("1", 'Иванов, "Ваня"', "A")
        export_csv(book, self.path("r.csv"))
        with open(self.path("r.csv"), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["name"], 'Иванов, "Ваня"')
        self.assertEqual(rows[0]["average"], "")


if __name__ == "__main__":
    unittest.main()
