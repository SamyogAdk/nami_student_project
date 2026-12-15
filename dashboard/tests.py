from django.test import TestCase
from django.urls import reverse


class AboutPageTests(TestCase):
    def test_about_page_is_available(self):
        response = self.client.get(reverse("about"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "about.html")
