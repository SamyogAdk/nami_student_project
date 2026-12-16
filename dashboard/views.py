from django.shortcuts import render
from .models import Course, Student


def dashboard(request):
    available_books = ["Data Base", "Python", "JavaScript", "Django"]
    user = {"name": "John Doe", "email": "john.doe@example.com", "showEmail": True}
    students = Student.objects.all().order_by("-joining_date")
    courses = Course.objects.all().order_by("name")
    return render(request, "home.html", {
        "user": user,
        "available_books": available_books,
        "students": students,
        "courses": courses,
    })


def about(request):
    user = {"name": "John Doe", "email": "john.doe@example.com", "showEmail": False}
    courses = Course.objects.all().order_by("name")
    return render(request, "about.html", {"user": user, "courses": courses})
