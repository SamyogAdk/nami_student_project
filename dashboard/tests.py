import json
from django.test import TestCase
from django.urls import reverse
from datetime import date

from django.contrib.auth import get_user_model

from .models import Course, Student


class AboutPageTests(TestCase):
    def test_about_page_is_available(self):
        response = self.client.get(reverse("about"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "about.html")

    def test_about_page_displays_reusable_course_cards(self):
        Course.objects.create(
            name="Python",
            description="Learn Python programming.",
        )

        response = self.client.get(reverse("about"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/partials/course_card.html")
        self.assertContains(response, "Python")
        self.assertContains(response, "Learn Python programming.")


class DashboardStudentTableTests(TestCase):
    def test_home_page_displays_students_table(self):
        Student.objects.create(
            name="Test Student",
            address="Kathmandu",
            course="Computer Science",
            joining_date=date(2025, 1, 15),
        )

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Students")
        self.assertContains(response, "Test Student")
        self.assertContains(response, "Computer Science")


class DashboardCourseListTests(TestCase):
    def test_home_page_displays_reusable_course_card(self):
        Course.objects.create(
            name="Python",
            description="Learn Python programming.",
        )

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/partials/course_card.html")
        self.assertContains(response, "Python")
        self.assertContains(response, "Learn Python programming.")
        self.assertContains(response, '<article class="course">', count=1)


class CoursesPageTests(TestCase):
    def test_courses_page_displays_add_form(self):
        response = self.client.get(reverse("courses"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "courses.html")
        self.assertContains(response, 'name="name"')
        self.assertContains(response, 'name="description"')
        self.assertContains(response, 'Add course')

    def test_courses_page_searches_course_names_case_insensitively(self):
        Course.objects.create(name="Python Basics", description="Learn Python.")
        Course.objects.create(name="JavaScript", description="Build web apps.")

        response = self.client.get(reverse("courses"), {"q": "python"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Basics")
        self.assertNotContains(response, "JavaScript")
        self.assertContains(response, 'value="python"')

    def test_courses_page_shows_message_when_search_has_no_matches(self):
        Course.objects.create(name="Python", description="Learn Python.")

        response = self.client.get(reverse("courses"), {"q": "biology"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No courses match "biology".')
        self.assertNotContains(response, "Learn Python.")

    def test_courses_page_creates_course(self):
        response = self.client.post(reverse("courses"), {
            "name": "Django",
            "description": "Build web applications.",
        })

        self.assertRedirects(response, reverse("courses"))
        course = Course.objects.get(name="Django")
        self.assertEqual(course.description, "Build web applications.")

    def test_courses_page_rejects_missing_name(self):
        response = self.client.post(reverse("courses"), {
            "name": "",
            "description": "A course description.",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertFalse(Course.objects.filter(description="A course description.").exists())

    def test_course_card_displays_edit_and_delete_actions(self):
        course = Course.objects.create(name="Python", description="Learn Python.")

        response = self.client.get(reverse("courses"))

        self.assertContains(response, "Edit")
        self.assertContains(response, "Delete")
        self.assertContains(response, reverse("course_update", args=[course.pk]))
        self.assertContains(response, reverse("course_delete", args=[course.pk]))

    def test_course_can_be_updated(self):
        course = Course.objects.create(name="Python", description="Old description.")

        response = self.client.post(reverse("course_update", args=[course.pk]), {
            "name": "Advanced Python",
            "description": "New description.",
        })

        self.assertRedirects(response, reverse("courses"))
        course.refresh_from_db()
        self.assertEqual(course.name, "Advanced Python")
        self.assertEqual(course.description, "New description.")

    def test_course_can_be_deleted(self):
        course = Course.objects.create(name="Python", description="Learn Python.")

        response = self.client.post(reverse("course_delete", args=[course.pk]))

        self.assertRedirects(response, reverse("courses"))
        self.assertFalse(Course.objects.filter(pk=course.pk).exists())


class CoursesApiTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="api-user",
            password="test-password",
        )
        self.client.force_login(user)

    def post_json(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_course_list_returns_json(self):
        course = Course.objects.create(name="Python", description="Learn Python.")

        response = self.client.get(reverse("courses_api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [{
            "id": course.pk,
            "name": "Python",
            "description": "Learn Python.",
            "created_at": course.created_at.isoformat(),
            "updated_at": course.updated_at.isoformat(),
        }])

    def test_course_creation_returns_created_resource_and_location(self):
        response = self.post_json(reverse("courses_api"), {
            "name": "Django",
            "description": "Build web applications.",
        })

        self.assertEqual(response.status_code, 201)
        course = Course.objects.get(name="Django")
        self.assertEqual(response.json()["id"], course.pk)
        self.assertEqual(response["Location"], reverse("course_api_detail", args=[course.pk]))

    def test_course_creation_returns_validation_errors(self):
        response = self.post_json(reverse("courses_api"), {"name": ""})

        self.assertEqual(response.status_code, 400)
        self.assertIn("name", response.json()["errors"])
        self.assertFalse(Course.objects.exists())

    def test_course_detail_supports_put_patch_and_delete(self):
        course = Course.objects.create(name="Python", description="Old description.")
        detail_url = reverse("course_api_detail", args=[course.pk])

        get_response = self.client.get(detail_url)
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.json()["name"], "Python")

        put_response = self.client.put(
            detail_url,
            data=json.dumps({
                "name": "Advanced Python",
                "description": "Replacement description.",
            }),
            content_type="application/json",
        )
        self.assertEqual(put_response.status_code, 200)
        course.refresh_from_db()
        self.assertEqual(course.name, "Advanced Python")
        self.assertEqual(course.description, "Replacement description.")

        patch_response = self.client.patch(
            detail_url,
            data=json.dumps({"description": "Updated description."}),
            content_type="application/json",
        )
        self.assertEqual(patch_response.status_code, 200)
        course.refresh_from_db()
        self.assertEqual(course.name, "Advanced Python")
        self.assertEqual(course.description, "Updated description.")

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, 204)
        self.assertFalse(Course.objects.filter(pk=course.pk).exists())

    def test_course_api_requires_a_session(self):
        self.client.logout()

        response = self.client.get(reverse("courses_api"))

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Authentication required."})

    def test_course_api_rejects_malformed_json(self):
        response = self.client.post(
            reverse("courses_api"),
            data="{",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Request body must contain valid JSON.")


class CoursesApiCsrfTests(TestCase):
    def test_course_api_write_requires_csrf_token(self):
        from django.test import Client

        user = get_user_model().objects.create_user(username="api-user")
        client = Client(enforce_csrf_checks=True)
        client.force_login(user)

        response = client.post(
            reverse("courses_api"),
            data=json.dumps({"name": "Django", "description": "Build apps."}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Course.objects.exists())


class DarkModeToggleTests(TestCase):
    def test_login_page_has_dark_mode_toggle(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-theme-toggle')
        self.assertContains(response, 'role="switch"')
        self.assertContains(response, "theme-icon-sun")
        self.assertContains(response, "theme-icon-moon")
        self.assertContains(response, "dashboard/js/theme.js")

    def test_dashboard_has_dark_mode_toggle(self):
        user = get_user_model().objects.create_user(
            username="theme-user",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-theme-toggle')
        self.assertContains(response, 'class="logout-button" aria-label="Log out"')
        self.assertContains(response, '<svg viewBox="0 0 24 24"')


class CourseSearchButtonTests(TestCase):
    def test_search_button_uses_accessible_magnifying_glass_icon(self):
        user = get_user_model().objects.create_user(
            username="search-user",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("courses"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Search courses"')
        self.assertContains(response, '<svg viewBox="0 0 24 24"')


class CourseDetailPageTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="course-detail-user",
            password="test-password",
        )
        self.client.force_login(user)

    def test_course_detail_page_displays_description(self):
        course = Course.objects.create(
            name="Django Fundamentals",
            description="Learn Django and REST.",
        )

        response = self.client.get(reverse("course_detail", args=[course.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "course_detail.html")
        self.assertContains(response, "Django Fundamentals")
        self.assertContains(response, "Learn Django and REST.")

    def test_course_card_links_to_detail_page(self):
        course = Course.objects.create(name="Python", description="Learn Python.")

        response = self.client.get(reverse("courses"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("course_detail", args=[course.pk])}"',
        )
        self.assertContains(response, 'title="Edit"')
        self.assertContains(response, 'title="Delete"')
        self.assertContains(response, f'aria-label="Edit course: {course.name}"')
        self.assertContains(response, f'aria-label="Delete course: {course.name}"')
        self.assertContains(response, 'data-delete-form')
        self.assertContains(response, 'data-delete-dialog')
        self.assertNotContains(response, 'onsubmit="return confirm(')
