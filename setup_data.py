import os
import django

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cms_project.settings")
django.setup()

from django.contrib.auth.models import User, Group
from cms_app.models import Tables, Dishes

def setup_project():
    print("Starting project setup...")

    # 1. Create Necessary Groups
    groups = ['Administrator', 'Manager', 'Staff']
    for name in groups:
        group, created = Group.objects.get_or_create(name=name)
        if created:
            print(f"✅ Group '{name}' created.")
        else:
            print(f"ℹ️  Group '{name}' already exists.")

    # 2. Create Superuser (Administrator)
    username = 'admin'
    email = 'admin@example.com'
    password = 'admin'
    
    if not User.objects.filter(username=username).exists():
        admin_user = User.objects.create_superuser(username, email, password)
        # Assign to Administrator group
        admin_group = Group.objects.get(name='Administrator')
        admin_user.groups.add(admin_group)
        print(f"✅ Superuser '{username}' created with password '{password}'.")
    else:
        admin_user = User.objects.get(username=username)
        print(f"ℹ️  Superuser '{username}' already exists.")

    # 3. Create Demo Manager
    if not User.objects.filter(username='manager').exists():
        manager = User.objects.create_user('manager', 'manager@example.com', 'manager123')
        manager_group = Group.objects.get(name='Manager')
        manager.groups.add(manager_group)
        print(f"✅ User 'manager' created with password 'manager123'.")
    else:
        print(f"ℹ️  User 'manager' already exists.")

    # 4. Create Demo Staff
    if not User.objects.filter(username='staff').exists():
        staff = User.objects.create_user('staff', 'staff@example.com', 'staff123')
        staff_group = Group.objects.get(name='Staff')
        staff.groups.add(staff_group)
        print(f"✅ User 'staff' created with password 'staff123'.")
    else:
        print(f"ℹ️  User 'staff' already exists.")

    # 5. Create Demo Tables
    if Tables.objects.count() == 0:
        for i in range(1, 6):
            Tables.objects.create(name=f"Table {i}", created_by=admin_user)
        print("✅ Created 5 demo tables.")
    else:
        print("ℹ️  Tables already exist.")

    # 6. Create Demo Dishes
    if Dishes.objects.count() == 0:
        items = [
            ('Espresso', 150), 
            ('Cappuccino', 200), 
            ('Chicken Sandwich', 350), 
            ('Veg Burger', 300), 
            ('Pasta Alfredo', 450)
        ]
        for name, price in items:
            Dishes.objects.create(name=name, price=price, created_by=admin_user)
        print("✅ Created 5 demo dishes.")
    else:
        print("ℹ️  Dishes already exist.")
        
    print("\n🎉 Setup Completed Successfully!")

if __name__ == '__main__':
    setup_project()
