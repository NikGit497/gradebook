# Модель данных: студент и журнал. Здесь нет input/print и работы с файлами.


class Student:
    def __init__(self, student_id, name, group):
        student_id = str(student_id).strip()
        name = str(name).strip()
        group = str(group).strip()
        if student_id == "" or name == "" or group == "":
            raise ValueError("ID, имя и группа не могут быть пустыми")
        self.student_id = student_id
        self.name = name
        self.group = group
        self.grades = []

    def add_grade(self, grade):
        # type(grade) is int отсеивает 3.5, "4" и True
        if type(grade) is not int:
            raise ValueError("Оценка должна быть целым числом")
        if grade < 2 or grade > 5:
            raise ValueError("Оценка должна быть от 2 до 5")
        self.grades.append(grade)

    def average(self):
        # среднее оценок этого студента; если оценок нет — None
        if len(self.grades) == 0:
            return None
        return sum(self.grades) / len(self.grades)

    def has_debt(self):
        # долг — есть хотя бы одна двойка
        return 2 in self.grades


class GradeBook:
    def __init__(self):
        self.students = {}  # ключ — ID студента

    def add_student(self, student_id, name, group):
        student = Student(student_id, name, group)
        if student.student_id in self.students:
            raise ValueError("Студент с таким ID уже есть")
        self.students[student.student_id] = student

    def get_student(self, student_id):
        student_id = str(student_id).strip()
        if student_id not in self.students:
            raise ValueError("Студент с таким ID не найден")
        return self.students[student_id]

    def add_grade(self, student_id, grade):
        self.get_student(student_id).add_grade(grade)

    def remove_student(self, student_id):
        student = self.get_student(student_id)
        del self.students[student.student_id]

    def list_students(self, group=None):
        # все студенты (или одной группы), по имени, затем по ID
        result = []
        for student in self.students.values():
            if group is None or student.group == group:
                result.append(student)
        result.sort(key=lambda s: (s.name.lower(), s.student_id))
        return result

    def find_by_name(self, text):
        text = text.strip().lower()
        if text == "":
            return []
        found = []
        for student in self.list_students():
            if text in student.name.lower():
                found.append(student)
        return found

    def report(self, group=None):
        # список строк отчёта (словарей)
        rows = []
        for s in self.list_students(group):
            rows.append({
                "id": s.student_id,
                "name": s.name,
                "group": s.group,
                "count": len(s.grades),
                "average": s.average(),
                "has_debt": s.has_debt(),
            })
        return rows
