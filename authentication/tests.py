from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from django.urls import reverse
from unittest.mock import patch

class RegistrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.group = Group.objects.create(name='Staff')
        self.user = User.objects.create_user(username='manager', password='password')
        self.client.login(username='manager', password='password')

    @patch('authentication.views.send_welcome_email')
    def test_registration_success_even_if_email_fails(self, mock_email):
        # Simulate email failure
        mock_email.side_effect = Exception("SMTP Connection Failed")

        data = {
            'username': 'newstaff',
            'email': 'newstaff@test.com',
            'password': 'password123',
            'password1': 'password123',
            'user_group': 'Staff',
            'address': '123 Main St',
            'additional_info': 'Apt 1',
            'zip_code': '12345',
            'phone_number': '1234567890'
        }

        response = self.client.post(reverse('register'), data)
        
        # Should be 200 OK (Success JSON), not 500
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        
        # Verify user created
        self.assertTrue(User.objects.filter(username='newstaff').exists())
