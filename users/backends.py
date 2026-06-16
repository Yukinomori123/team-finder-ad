from django.contrib.auth.backends import ModelBackend

from users.models import User


class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, email=None, **kwargs):
        login_email = email or username
        try:
            user = User.objects.get(email=login_email)
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            return None