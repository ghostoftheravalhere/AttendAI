from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from .models import Profile


def user_role(user) -> str | None:
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


def is_admin(user) -> bool:
    return bool(user.is_superuser or user_role(user) == Profile.Role.ADMIN)


def is_teacher(user) -> bool:
    return bool(user_role(user) == Profile.Role.TEACHER)


def is_student(user) -> bool:
    return bool(user_role(user) == Profile.Role.STUDENT)


def is_admin_or_teacher(user) -> bool:
    return is_admin(user) or is_teacher(user)


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_roles: tuple[str, ...] = ()

    def test_func(self) -> bool:
        user = self.request.user
        return bool(is_admin(user) or user_role(user) in self.allowed_roles)


class TeacherRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Profile.Role.ADMIN, Profile.Role.TEACHER)


class StaffRequiredMixin(TeacherRequiredMixin):
    pass


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Profile.Role.ADMIN,)
