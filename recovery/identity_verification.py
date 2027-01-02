import json
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "mock_students.json"
)


def verify_identity(username, student_id, email):
    with open(DATA_FILE, encoding="utf-8") as f:
        students = json.load(f)

    for student in students:
        if (
            student["username"] == username
            and student["student_id"] == student_id
            and student["email"].lower() == email.lower()
            and student["status"] == "active"
        ):
            return True

    return False