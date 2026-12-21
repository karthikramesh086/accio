from django.test import TestCase
from django.urls import reverse
from .models import User


class AuthenticationTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            name='Test User',
            password='SecureTest@12345'
        )

    def test_registration(self):

        response = self.client.post(
            reverse('register_page'),
            {
                'name': 'New Fan',
                'email': 'fan@example.com',
                'password1': 'SecureFan@98765',
                'password2': 'SecureFan@98765'
            }
        )

        self.assertRedirects(
            response,
            reverse('login_page')
        )

        self.assertTrue(
            User.objects.filter(
                email='fan@example.com'
            ).exists()
        )

    def test_login(self):

        response = self.client.post(
            reverse('login_page'),
            {
                'email': 'test@example.com',
                'password': 'SecureTest@12345'
            }
        )

        self.assertRedirects(
            response,
            reverse('dashboard')
        )

    def test_invalid_login(self):

        response = self.client.post(
            reverse('login_page'),
            {
                'email': 'test@example.com',
                'password': 'incorrect'
            }
        )

        self.assertContains(
            response,
            'Invalid email or password.'
        )

    def test_protected_dashboard(self):

        response = self.client.get(
            reverse('dashboard')
        )

        self.assertEqual(response.status_code, 302)

    def test_authenticated_dashboard(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('dashboard')
        )

        self.assertEqual(response.status_code, 200)

    def test_logout(self):

        self.client.force_login(self.user)

        response = self.client.post(
            reverse('logout_page')
        )

        self.assertRedirects(
            response,
            reverse('login_page')
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_logout_requires_post(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('logout_page')
        )

        self.assertEqual(response.status_code, 405)