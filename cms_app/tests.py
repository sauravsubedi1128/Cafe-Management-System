from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from cms_app.models import Tables, Dishes, OrderList, TempOrderList
from django.urls import reverse
import json

class VerificationTests(TestCase):
    def setUp(self):
        # Setup Groups
        self.manager_group = Group.objects.create(name='Manager')
        self.staff_group = Group.objects.create(name='Staff')
        
        # Setup Users
        self.manager = User.objects.create_user(username='manager', email='manager@test.com', password='password')
        self.manager.groups.add(self.manager_group)
        
        self.staff = User.objects.create_user(username='staff', email='staff@test.com', password='password')
        self.staff.groups.add(self.staff_group)
        
        self.client = Client()

    def test_login(self):
        # Test Correct Login
        response = self.client.post(reverse('login'), {'email': 'manager@test.com', 'password': 'password'})
        self.assertEqual(response.status_code, 302) # Should redirect

        # Test Incorrect Login
        response = self.client.post(reverse('login'), {'email': 'manager@test.com', 'password': 'wrong'})
        self.assertEqual(response.status_code, 200) # Should show error on page

    def test_manager_flow(self):
        self.client.login(username='manager', password='password')
        
        # 1. Access Dashboard
        response = self.client.get(reverse('manager-index'))
        self.assertEqual(response.status_code, 200)

        # 2. Add Table
        response = self.client.post(reverse('add-table'), {'table_name': 'Test Table'})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Tables.objects.filter(name='Test Table').exists())
        table = Tables.objects.get(name='Test Table')

        # 3. Add Dish
        response = self.client.post(reverse('add-dish'), {'dish_name': 'Test Dish', 'dish_price': 100})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Dishes.objects.filter(name='Test Dish').exists())
        dish = Dishes.objects.get(name='Test Dish')

        # 4. Edit Dish
        response = self.client.post(reverse('update-dish', args=[dish.id]), {'dish_name': 'Updated Dish', 'dish_price': 150})
        self.assertEqual(response.status_code, 200)
        dish.refresh_from_db()
        self.assertEqual(dish.name, 'Updated Dish')
        self.assertEqual(dish.price, 150)

    def test_staff_flow(self):
        # Setup Data
        table = Tables.objects.create(name='Staff Table', created_by=self.manager)
        dish = Dishes.objects.create(name='Staff Dish', price=50, created_by=self.manager)

        self.client.login(username='staff', password='password')

        # 1. Access Index
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

        # 2. Add to Temp Order
        response = self.client.post(reverse('temp-order'), {
            'table': table.id,
            'dish': dish.id,
            'quantity': 2
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(TempOrderList.objects.filter(user=self.staff).exists())
        
        # Verify calculation
        temp_order = TempOrderList.objects.get(user=self.staff)
        self.assertEqual(temp_order.total_amount, 100) # 50 * 2

        # 3. Place Final Order
        response = self.client.post(reverse('order-list'))
        self.assertEqual(response.status_code, 200)
        
        # Verify TempOrder is cleared
        self.assertFalse(TempOrderList.objects.filter(user=self.staff).exists())
        
        # Verify OrderList is created
        self.assertTrue(OrderList.objects.filter(attended_by=self.staff).exists())
        order = OrderList.objects.first()
        self.assertEqual(order.total_amount, 100)
        self.assertEqual(order.table, table)

