from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Profile


class ProfileSignalTests(TestCase):
    def test_profile_is_created_for_new_user(self):
        user = get_user_model().objects.create_user(username="learner", password="pass")
        self.assertEqual(user.profile.role, Profile.Role.STUDENT)

# Create your tests here.
