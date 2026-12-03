
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .decorators import roles_required

User = get_user_model()


class FarmerRegistrationTests(TestCase):

    def test_registration_creates_farmer_account(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newfarmer",
                "first_name": "Asha",
                "last_name": "Singh",
                "email": "asha@example.com",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
            }
        )

        self.assertRedirects(response, reverse("home"))

        user = User.objects.get(username="newfarmer")

        self.assertEqual(user.role, User.Role.FARMER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_registration_cannot_assign_admin_role(self):
        self.client.post(
            reverse("register"),
            {
                "username": "attemptedadmin",
                "first_name": "Test",
                "last_name": "User",
                "email": "test@example.com",
                "role": "ADMIN",
                "is_staff": "on",
                "is_superuser": "on",
                "password1": "StrongTestPassword123!",
                "password2": "StrongTestPassword123!",
            }
        )

        user = User.objects.get(username="attemptedadmin")

        self.assertEqual(user.role, User.Role.FARMER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_registration_page_loads(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)


class RolePermissionTests(TestCase):

    def test_wrong_role_is_denied(self):
        @roles_required(User.Role.MANAGER)
        def manager_page(request):
            return HttpResponse("Manager page")

        user = User.objects.create_user(
            username="farmer",
            password="TestPassword123!",
            role=User.Role.FARMER
        )

        request = RequestFactory().get("/manager/")
        request.user = user

        with self.assertRaises(PermissionDenied):
            manager_page(request)
