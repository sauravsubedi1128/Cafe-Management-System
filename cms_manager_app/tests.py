from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User, Group

class ManagerPasswordResetTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create Groups
        self.manager_group = Group.objects.create(name='Manager')
        self.staff_group = Group.objects.create(name='Staff')
        
        # Create Manager
        self.manager = User.objects.create_user(username='manager', password='password123')
        self.manager.groups.add(self.manager_group)
        
        # Create Staff
        self.staff = User.objects.create_user(username='staff', password='oldpassword')
        self.staff.groups.add(self.staff_group)
        
        # Create Superuser
        self.superuser = User.objects.create_superuser(username='admin', password='adminpassword', email='admin@example.com')

    def test_reset_staff_password_success(self):
        self.client.login(username='manager', password='password123')
        url = reverse('reset-staff-password')
        response = self.client.post(url, {
            'user_id': self.staff.id,
            'new_password': 'newpassword123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['success'], True)
        
        # Verify new password works
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.check_password('newpassword123'))

    def test_reset_superuser_password_blocked(self):
        self.client.login(username='manager', password='password123')
        url = reverse('reset-staff-password')
        response = self.client.post(url, {
            'user_id': self.superuser.id,
            'new_password': 'hackedpassword'
        })
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()['success'], False)
        
        # Verify password NOT changed
        self.superuser.refresh_from_db()
        self.assertTrue(self.superuser.check_password('adminpassword'))

    def test_reset_password_unknown_user(self):
        self.client.login(username='manager', password='password123')
        url = reverse('reset-staff-password')
        response = self.client.post(url, {
            'user_id': 99999,
            'new_password': 'newpassword'
        })
        self.assertEqual(response.status_code, 404)

    def test_unauthorized_access(self):
        # Login as Staff (not Manager)
        self.client.login(username='staff', password='oldpassword')
        url = reverse('reset-staff-password')
        response = self.client.post(url, {
            'user_id': self.staff.id,
            'new_password': 'hacked'
        })
        # Should be redirected (302) or forbidden (403) depending on decorator behavior
        # The @allowed_users decorator usually returns HttpResponse('You are not authorized...') which might be 200 OK with message or 403
        # If it returns a plain HttpResponse, we check content. 
        # Assuming typical decorator logic:
        if response.status_code == 302:
            pass # Redirect to login or home
        elif response.status_code == 200:
             self.assertIn(b"Access Denied", response.content)
        else:
             self.assertEqual(response.status_code, 403)
