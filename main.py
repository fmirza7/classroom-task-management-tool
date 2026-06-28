import json
from pathlib import Path
DATA_FILE = Path("data.json")
# saving and loading functions
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"tasks": [], "courses": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Task class

class Task:
    def __init__(self, title, deadline, task_type, priority):
        self.title = title
        self.deadline = deadline
        self.task_type = task_type
        self.priority = priority

    def display(self):
        print(f"{self.task_type}: {self.title}, Due: {self.deadline}, Priority: {self.priority}")

    def to_dict(self):
        task_to_dict = {
            "title": self.title,
            "deadline": self.deadline,
            "task_type": self.task_type,
            "priority": self.priority
        }
        return task_to_dict

    @classmethod
    def from_dict(cls, d):
        task_from_dict = Task(
            d["title"],
            d["deadline"],
            d["task_type"],
            d["priority"]
        )
        return task_from_dict
# subclasses for Task class
class Assignment(Task):
    pass

class Quiz(Task):
    pass

class Project(Task):
    pass

class Exam(Task):
    pass

# course class
class Course:
    def __init__(self, name, semester):
        self.name = name
        self.semester = semester
        self.tasks = []
    def add_task(self, task):
        self.tasks.append(task)
    def remove_task(self, task_title):
        for task in self.tasks:
            if task.title == task_title:
                self.tasks.remove(task)
                print("Task removed.")
                return
        print("Task not found.")
    def to_dict(self):
        course_to_dict = {
            "name": self.name,
            "semester": self.semester,
            "tasks": [task.to_dict() for task in self.tasks]
        }
        return course_to_dict
    @classmethod
    def from_dict(cls, d):
        c = Course(d["name"], d["semester"])
        for task in d["tasks"]:
            c.tasks.append(Task.from_dict(task))
        return c 

# user class
class User:
    def __init__(self, name):
        self.name = name
    def view_tasks(self, courses):
        for course in courses:
            print(f"Course: {course.name} - {course.semester}")
            if not course.tasks:
                print("No tasks.")
            for task in course.tasks:
                task.display()
            print()

# Admin subclass
class Admin(User):
    def add_course(self, data, name, semester):
        c = Course(name, semester)
        data["courses"].append(c.to_dict())
        save_data(data)
        print("Course added.")
    def edit_course(self, data, old_name, new_name):
        for course in data["courses"]:
            if course["name"] == old_name:
                course["name"] = new_name
                save_data(data)
                print("Course renamed.")
                return
        print("Course not found.")
    def delete_course(self, data, name):
        for course in data["courses"]:
            if course["name"] == name:
                data["courses"].remove(course)
                save_data(data)
                print("Course deleted.")
                return
        print("Course not found.")

# CR subclass
class CR(User):
    def upload_task(self, course, task):
        course.add_task(task)
    def edit_task(self, course, task_title, new_title=None, new_deadline=None, new_type=None, new_priority=None):
        for task in course.tasks:
            if task.title.strip().lower() == task_title.strip().lower():
                if new_title: task.title = new_title
                if new_deadline: task.deadline = new_deadline
                if new_type: task.task_type = new_type
                if new_priority: task.priority = new_priority
                print("Task updated.")
                return
        print("Task not found.")
    def delete_task(self, course, task_title):
        for task in course.tasks:
            if task.title.strip().lower() == task_title.strip().lower():
                course.tasks.remove(task)
                print("Task removed.")
                return
        print("Task not found.")
        
# menu system
def select_course(data):
    """Helper to choose a course."""
    if not data["courses"]:
        print("No courses available.\n")
        return None
    print("\nAvailable Courses:")
    for i, c in enumerate(data["courses"]):
        print(f"{i+1}. {c['name']} - {c['semester']}")
    try:
        choice = int(input("Choose course number: "))
        return Course.from_dict(data["courses"][choice - 1])
    except:
        print("Invalid selection.\n")
        return None
def save_course_back(data, updated_course):
    """Save updated Course object back into JSON."""
    for i, c in enumerate(data["courses"]):
        if c["name"] == updated_course.name:
            data["courses"][i] = updated_course.to_dict()
            save_data(data)
            return

# student menu
def student_menu(data):
    print("\n--- Student Menu ---")
    student = User("Student")
    selected_courses = []
    while True:
        print("1. Select Courses")
        print("2. View Tasks for Selected Courses")
        print("3. Back to Main Menu")
        choice = input("Enter choice: ")
        if choice == "1":
            course = select_course(data)
            if course:
                if course not in selected_courses:
                    selected_courses.append(course)
                    print(f"Course '{course.name}' added to your selection.")
                    print()
                else:
                    print("Course already selected.")
        elif choice == "2":
            if not selected_courses:
                print("No courses selected. Please select courses first.")
            else:
                print("\n--- Tasks for Selected Courses ---")
                student.view_tasks(selected_courses)
        elif choice == "3":
            break
        else:
            print("Invalid choice.")

# admin menu
def admin_menu(admin, data):
    while True:
        print("\n--- Admin Menu ---")
        print("1. Add Course")
        print("2. Edit Course Name")
        print("3. Delete Course")
        print("4. Back")
        choice = input("Enter choice: ")
        if choice == "1":
            name = input("Course Name: ").title()
            sem = input("Semester: ").upper()
            admin.add_course(data, name, sem)
        elif choice == "2":
            old = input("Old Course Name: ").title()
            new = input("New Course Name: ").title()
            admin.edit_course(data, old, new)
        elif choice == "3":
            name = input("Course to delete: ").title()
            admin.delete_course(data, name)
        elif choice == "4":
            break
        else:
            print("Invalid choice.\n")

# CR menu
def cr_menu(cr, data):
    while True:
        print("\n--- CR Menu ---")
        print("1. Upload Task")
        print("2. Edit Task")
        print("3. Delete Task")
        print("4. Back")
        choice = input("Enter option: ")
        if choice == "1":
            course = select_course(data)
            if course:
                title = input("Task Title: ").strip().title()
                deadline = input("Deadline: ")
                ttype = input("Task Type (Assignment/Quiz/Project/Exam): ").title()
                priority = input("Priority (High/Medium/Low): ").title()
                task = Task(title, deadline, ttype, priority)
                cr.upload_task(course, task)
                save_course_back(data, course)
                print("Task uploaded.\n")
        elif choice == "2":
            course = select_course(data)
            if course:
                tname = input("Task title to edit: ").strip().lower()
                print("Press Enter to skip a field:")
                new_title = input("New Title: ").strip().title() or None
                new_deadline = input("New Deadline: ") or None
                new_type = input("New Type: ").strip().title() or None
                new_priority = input("New Priority: ").strip().title() or None
                cr.edit_task(course, tname, new_title, new_deadline, new_type, new_priority)
                save_course_back(data, course)
        elif choice == "3":
            course = select_course(data)
            if course:
                tname = input("Task title to delete: ")
                cr.delete_task(course, tname)
                save_course_back(data, course)
        elif choice == "4":
            break
        else:
            print("Invalid option.\n")

def show_all_courses(data):
    print("\n--- Courses ---")
    if not data["courses"]:
        print("No courses.\n")
        return
    for c in data["courses"]:
        print(f"{c['name']} - {c['semester']}")
    print()
def show_all_tasks(data):
    print("\n--- All Tasks ---")
    if not data["courses"]:
        print("No courses.\n")
        return
    for c in data["courses"]:
        print(f"\nCourse: {c['name']} ({c['semester']})")
        if not c["tasks"]:
            print("  No tasks.")
        else:
            for t in c["tasks"]:
                print(f"  {t['task_type']}: {t['title']} | Due: {t['deadline']} | Priority: {t['priority']}")
    print()
# main menu

def main_menu():
    data = load_data()
    admin = Admin("Admin")
    cr = CR("CR")
    while True:
        print("\n--- BDA Task Tool ---")
        print("1. Admin")
        print("2. CR")
        print("3. Student")
        print("4. List Courses")
        print("5. List All Tasks")
        print("6. Quit")
        choice = input("Enter choice: ")
        if choice == "1":
            admin_menu(admin, data)
        elif choice == "2":
            cr_menu(cr, data)
        elif choice == "3":
            student_menu(data)
        elif choice == "4":
            show_all_courses(data)
        elif choice == "5":
            show_all_tasks(data)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid option.\n")

if __name__ == "__main__":
    main_menu()
