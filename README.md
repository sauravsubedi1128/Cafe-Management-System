## Project Setup

1. **Clone the Repository:**
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd cafe_management_system-main
   ```

2. **Set Up Virtual Environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   - Copy the example environment file:
     ```bash
     cp .env.example .env
     ```
   - (Optional) Open `.env` and fill in email details if you want email features. The `SECRET_KEY` is already set for development.

5. **Database Setup:**
   ```bash
   python manage.py migrate
   ```

6. **Create Admin User:**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run Setup Script (Optional - Creates Demo Data):**
   ```bash
   python setup_data.py
   ```

8. **Run the Server:**
   ```bash
   python manage.py runserver
   ```
For the login page at http://127.0.0.1:8000/auth/login/, you can use either the Manager or Staff credentials that were generated during setup.

Here are your options:

1. Manager Account
Email: manager@example.com
Password: manager123
Access: Full dashboard, manage tables, dishes, and view reports.
2. Staff Account
Email: staff@example.com
Password: staff123

Access: Take orders, manage tables, and view order history.
Note: The Administrator account (admin / admin) is specifically for the Django Admin panel at http://127.0.0.1:8000/admin and may not work on the main login page depending on how the authentication view is configured.