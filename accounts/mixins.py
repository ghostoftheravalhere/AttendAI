from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from .models import Profile


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_roles: tuple[str, ...] = ()

    def test_func(self) -> bool:
        user = self.request.user
        if user.is_superuser:
            return True
        profile = getattr(user, "profile", None)
        return bool(profile and profile.role in self.allowed_roles)


class StaffRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Profile.Role.ADMIN, Profile.Role.TEACHER)


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Profile.Role.ADMIN,)
