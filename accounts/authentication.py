# from accounts.models import User
#
# class PhoneAuthBackend:
#     def authenticate(self, request, username=None, password=None):
#         try:
#             user = User.objects.get(phone_number=username)
#             if user.check_password(password):
#                 return user
#             return None
#         except (User.DoesNotExist, User.MultipleObjectsReturned):
#             return None
#     def get_user(self, user_id):
#         try:
#             return User.objects.get(pk=user_id)
#         except User.DoesNotExist:
#             return None

from accounts.models import User
from django.db.models import Q


class EmailOrPhoneBackend:

    def authenticate(self, request, username=None, password=None):
        try:
            # جستجو در هر دو فیلد ایمیل و شماره تلفن
            user = User.objects.get(Q(phone_number=username) | Q(email=username))

            if user.check_password(password):
                return user
            return None
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None