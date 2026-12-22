import time

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CourseForm
from .models import Course, Student


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.POST.get("next", "")
            if url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard")
        error = "The username or password is incorrect."

    return render(request, "login.html", {
        "error": error,
        "next": request.POST.get("next") or request.GET.get("next") or "",
    })


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard(request):
    available_books = ["Data Base", "Python", "JavaScript", "Django"]
    user = {
        "name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
        "showEmail": True,
    }
    students = Student.objects.all().filter(address ='Kathmandu').order_by("-joining_date")
    courses = Course.objects.all().filter(description__isnull=False).order_by("name")
    return render(request, "home.html", {
        "user": user,
        "available_books": available_books,
        "students": students,
        "courses": courses,
    })


@login_required
def about(request):
    user = {
        "name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
        "showEmail": False,
    }
    courses = Course.objects.all().order_by("name")
    return render(request, "about.html", {"user": user, "courses": courses})

# Create/Read (C/R)
@login_required
def courses(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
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
@login_required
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
@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.delete()
    return redirect("courses")
