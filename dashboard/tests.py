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
