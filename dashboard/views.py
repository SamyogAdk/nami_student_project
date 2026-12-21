import time

from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm
from .models import Course, Student


def dashboard(request):
    available_books = ["Data Base", "Python", "JavaScript", "Django"]
    user = {"name": "John Doe", "email": "john.doe@example.com", "showEmail": True}
    students = Student.objects.all().filter(address ='Kathmandu').order_by("-joining_date")
    courses = Course.objects.all().filter(description__isnull=False).order_by("name")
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

# Create/Read (C/R)
def courses(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        time.sleep(1)  # Simulate a delay for demonstration purposes
        if form.is_valid():
            form.save()
            return redirect("courses")
    else:
        form = CourseForm()

    search_query = request.GET.get("q", "").strip()
    all_courses = Course.objects.all().order_by("name")
    if search_query:
        all_courses = all_courses.filter(name__icontains=search_query)

    return render(request, "courses.html", {
        "form": form,
        "courses": all_courses,
        "search_query": search_query,
    })


# Read/Update (R/U)
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("courses")
    else:
        form = CourseForm(instance=course)

    return render(request, "course_form.html", {
        "form": form,
        "course": course,
    })

# Delete (D)
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.delete()
    return redirect("courses")
