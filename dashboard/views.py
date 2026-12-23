import json
import time
from functools import wraps

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from .forms import CourseForm
from .models import Course, Student


def api_login_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required."}, status=401)
        return view_func(request, *args, **kwargs)

    return wrapped


def _course_json(course):
    return {
        "id": course.pk,
        "name": course.name,
        "description": course.description,
        "created_at": course.created_at.isoformat(),
        "updated_at": course.updated_at.isoformat(),
    }


def _parse_course_json(request):
    if request.content_type != "application/json":
        return None, JsonResponse(
            {"error": "Content-Type must be application/json."},
            status=415,
        )

    try:
        payload = json.loads(request.body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, JsonResponse({"error": "Request body must contain valid JSON."}, status=400)

    if not isinstance(payload, dict):
        return None, JsonResponse({"error": "Request body must be a JSON object."}, status=400)

    invalid_fields = set(payload) - {"name", "description"}
    if invalid_fields:
        return None, JsonResponse({
            "error": "Unknown course fields.",
            "fields": sorted(invalid_fields),
        }, status=400)

    return payload, None


@api_login_required
@require_http_methods(["GET", "POST"])
def courses_api(request):
    if request.method == "GET":
        courses = Course.objects.order_by("name")
        return JsonResponse([_course_json(course) for course in courses], safe=False)

    payload, error = _parse_course_json(request)
    if error:
        return error

    form = CourseForm(payload)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    course = form.save()
    response = JsonResponse(_course_json(course), status=201)
    response["Location"] = reverse("course_api_detail", args=[course.pk])
    return response


@api_login_required
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def course_api_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.method == "GET":
        return JsonResponse(_course_json(course))

    if request.method == "DELETE":
        course.delete()
        return HttpResponse(status=204)

    payload, error = _parse_course_json(request)
    if error:
        return error

    if request.method == "PATCH":
        payload = {
            "name": payload.get("name", course.name),
            "description": payload.get("description", course.description),
        }

    form = CourseForm(payload, instance=course)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    return JsonResponse(_course_json(form.save()))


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


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    return render(request, "course_detail.html", {"course": course})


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


# Method	Endpoint	Purpose
# GET	/api/courses/	List courses
# POST	/api/courses/	Create a course
# GET	/api/courses/<id>/	Retrieve one course
# PUT	/api/courses/<id>/	Replace a course
# PATCH	/api/courses/<id>/	Partially update a course
# DELETE	/api/courses/<id>/	Delete a course