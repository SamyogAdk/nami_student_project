import os
from datetime import date

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nami_proj.settings")

import django
django.setup()

from dashboard.models import Course, Student

courses = [
    {"name": "Computer Science", "description": "Programming and computing fundamentals"},
    {"name": "Data Science", "description": "Data analysis and machine learning"},
]

for item in courses:
    Course.objects.update_or_create(
        name=item["name"],
        defaults={"description": item["description"]},
    )

students = [
    {
        "name": "Asha Sharma",
        "address": "Kathmandu",
        "course": "Computer Science",
        "joining_date": date(2026, 1, 15),
    },
    {
        "name": "Ravi Thapa",
        "address": "Pokhara",
        "course": "Data Science",
        "joining_date": date(2026, 2, 1),
    },
]

for item in students:
    lookup = {
        "name": item["name"],
        "course": item["course"],
        "joining_date": item["joining_date"],
    }
    Student.objects.update_or_create(
        **lookup,
        defaults={"address": item["address"]},
    )

print("Database populated successfully.")