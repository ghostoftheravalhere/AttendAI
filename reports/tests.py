from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class ReportViewTests(TestCase):
    def test_report_requires_login(self):
        response = self.client.get(reverse("reports:index"))
        self.assertEqual(response.status_code, 302)

    def test_report_page_loads_for_authenticated_user(self):
        user = get_user_model().objects.create_user(username="admin", password="pass")
        self.client.force_login(user)
        response = self.client.get(reverse("reports:index"))
        self.assertEqual(response.status_code, 200)

# Create your tests here.
