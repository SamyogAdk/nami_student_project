from django.test import TestCase
from django.urls import reverse
from datetime import date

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
