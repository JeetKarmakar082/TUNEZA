from .models import MyUser

class PlainTextAuthBackend:
    def authenticate(self, request, username=None, password=None):
        try:
            user = MyUser.objects.get(username=username)
            if user.password == password:
                return user
        except MyUser.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return MyUser.objects.get(pk=user_id)
        except MyUser.DoesNotExist:
            return None
