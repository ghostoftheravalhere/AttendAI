from django.contrib.auth import get_user_model

from students.models import Student


def student_for_user(user) -> Student | None:
    if not user.is_authenticated:
        return None

    student = Student.objects.filter(user=user).first()
    if student:
        return student

    identifiers = [value for value in {user.email, user.username} if value]
    student = Student.objects.filter(email__in=identifiers).first()
    if student:
        return student
    return Student.objects.filter(enrollment__in=identifiers).first()


def set_role_passwords_to_usernames(*, stdout=None) -> tuple[int, int]:
    from .models import Profile

    teacher_count = 0
    student_count = 0
    user_model = get_user_model()
    users = user_model.objects.select_related("profile").filter(
        profile__role__in=[Profile.Role.TEACHER, Profile.Role.STUDENT]
    )
    for user in users:
        user.set_password(user.username)
        user.save(update_fields=["password"])
        if user.profile.role == Profile.Role.TEACHER:
            teacher_count += 1
        elif user.profile.role == Profile.Role.STUDENT:
            student_count += 1
        if stdout:
            stdout.write(f"Updated password for {user.username}")
    return teacher_count, student_count
