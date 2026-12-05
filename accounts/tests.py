
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import path, reverse

from .forms import FarmerRegistrationForm
from .decorators import roles_required

User = get_user_model()


# Temporary test view for checking administrator permissions.
@roles_required("ADMIN")
def admin_test_view(request):
    return HttpResponse("Administrator access granted")


test_urlpatterns = [
    path("admin-test/", admin_test_view, name="admin_test"),
]

urlpatterns = test_urlpatterns


@override_settings(ROOT_URLCONF="accounts.tests")
class RolePermissionTests(TestCase):

    def test_farmer_cannot_access_admin_page(self):
        user = User.objects.create_user(
            username="farmer_test",
            password="StrongPassword123!",
            role=User.Role.FARMER,
        )
        self.client.force_login(user)
        response = self.client.get("/admin-test/")
        self.assertEqual(response.status_code, 403)

    def test_administrator_can_access_admin_page(self):
        user = User.objects.create_user(
            username="admin_test",
            password="StrongPassword123!",
            role=User.Role.ADMIN,
        )
        self.client.force_login(user)
        response = self.client.get("/admin-test/")
        self.assertEqual(response.status_code, 200)

    def test_manager_cannot_access_admin_page(self):
        user = User.objects.create_user(
            username="manager_test",
            password="StrongPassword123!",
            role=User.Role.MANAGER,
        )
        self.client.force_login(user)
        response = self.client.get("/admin-test/")
        self.assertEqual(response.status_code, 403)

    def test_staff_cannot_access_admin_page(self):
        user = User.objects.create_user(
            username="staff_test",
            password="StrongPassword123!",
            role=User.Role.STAFF,
        )
        self.client.force_login(user)
        response = self.client.get("/admin-test/")
        self.assertEqual(response.status_code, 403)


class FarmerRegistrationTests(TestCase):

    def test_farmer_registration_form_valid(self):
        form_data = {
            "username": "farmer1",
            "first_name": "John",
            "last_name": "Smith",
            "email": "john@example.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        }
        form = FarmerRegistrationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_registration_assigns_farmer_role(self):
        user = User.objects.create_user(
            username="farmer2",
            password="StrongPassword123!",
            role=User.Role.FARMER,
        )
        self.assertEqual(user.role, User.Role.FARMER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)


class AccountViewTests(TestCase):

    def test_registration_page_loads(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)

    def test_successful_farmer_registration(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newfarmer",
                "first_name": "Mary",
                "last_name": "Jones",
                "email": "mary@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newfarmer")
        self.assertEqual(user.role, User.Role.FARMER)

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
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )
        user = User.objects.get(username="attemptedadmin")
        self.assertEqual(user.role, User.Role.FARMER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("account_profile"))
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_view_profile(self):
        user = User.objects.create_user(
            username="profileuser",
            password="StrongPassword123!",
            role=User.Role.FARMER,
        )
        self.client.login(
            username="profileuser",
            password="StrongPassword123!",
        )
        response = self.client.get(reverse("account_profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "profileuser")

    def test_logout_redirects_user(self):
        user = User.objects.create_user(
            username="logoutuser",
            password="StrongPassword123!",
        )
        self.client.force_login(user)
        response = self.client.post(reverse("logout"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.client.session.get("_auth_user_id"))
