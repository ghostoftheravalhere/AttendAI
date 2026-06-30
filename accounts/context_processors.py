from .mixins import is_admin, is_admin_or_teacher, is_student, is_teacher


def role_flags(request):
    user = request.user
    if not user.is_authenticated:
        return {
            "is_admin_role": False,
            "is_teacher_role": False,
            "is_student_role": False,
            "is_admin_or_teacher": False,
        }
    return {
        "is_admin_role": is_admin(user),
        "is_teacher_role": is_teacher(user),
        "is_student_role": is_student(user),
        "is_admin_or_teacher": is_admin_or_teacher(user),
    }
