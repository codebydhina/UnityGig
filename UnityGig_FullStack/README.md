# UnityGig — Full-stack local development

A beginner-friendly SIH prototype with responsive frontend templates, a Flask backend and a local SQLite database by default. MySQL is also supported.

## Architecture
- Frontend: HTML templates + CSS + JavaScript (Jinja templates)
- Backend: Python Flask (`app.py`)
- Database: SQLite (`database/unitygig.db`) by default; optional MySQL (`database/unitygig.sql`)
- Authentication: Flask sessions + Werkzeug password hashing
- Fair allocation: Admin allocation route chooses the available worker with the lowest `completed_jobs`, then lowest user ID.

## 1. Install prerequisites
1. Install Python 3.10+.
2. (Optional) Install MySQL Community Server and MySQL Workbench (or use XAMPP if it includes MySQL/MariaDB).
3. Install VS Code.
4. In VS Code, open this `UnityGig_FullStack` folder.

## 2. Create the database
SQLite is the default. The app creates `database/unitygig.db`, its tables and starter services the first time it runs.

To use MySQL instead:
1. Start the MySQL server.
2. Open MySQL Workbench and connect to your local server.
3. Open `database/unitygig.sql`.
4. Execute the whole script (lightning icon).
5. Confirm that schema `unitygig` and tables `users`, `services`, `bookings`, `allocations` exist.

Alternative command line:
```bash
mysql -u root -p < database/unitygig.sql
```

## 3. Configure the app
1. Copy `.env.example` and rename the copy to `.env`.
2. Leave `DB_TYPE=sqlite` to use the local database, or choose `DB_TYPE=mysql` and set your MySQL password.
3. Do not share or upload `.env`.

Example:
```env
SECRET_KEY=make-this-a-long-random-string
DB_TYPE=sqlite
SQLITE_PATH=database/unitygig.db
```

For MySQL, set `DB_TYPE=mysql` and configure:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_actual_mysql_password
DB_NAME=unitygig
```
If your MySQL root account has no password, leave `DB_PASSWORD=` blank.

## 4. Create a Python virtual environment
Open VS Code Terminal → New Terminal.

Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```
Windows Command Prompt:
```bat
.venv\Scripts\activate.bat
```

## 5. Install dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Create the first admin account
SQLite mode seeds local demo accounts on first run. For your own administrator account, run this helper from the activated virtual environment:
```bash
python create_admin.py
```
Enter the admin name, email and a password of at least 8 characters. The script safely hashes the password before storing it.
Admin email defaults to `admin@unitygig.in`; use the password you choose.

## 7. Run the application
```bash
python app.py
```
Open this address in Chrome:
http://127.0.0.1:5000

If port 5000 is already in use, start Flask on port 5001 instead:
```bash
python -m flask --app app run --host 127.0.0.1 --port 5001
```

Keep the terminal running while you use the app. Stop the server with `Ctrl + C`.

## 8. Test the complete flow
1. Register a Customer account.
2. Register at least one Worker account; enter skills in the profile.
3. Sign in as Customer and book a service.
4. Sign out and sign in as Admin.
5. Open All bookings and click Allocate for a pending request.
6. Sign out and sign in as the assigned Worker.
7. Open My jobs and click Complete.
8. Sign in as Admin to review booking status.

## Folder structure
```text
UnityGig_FullStack/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── database/
│   └── unitygig.sql
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── services.html
│   ├── admin_bookings.html
│   ├── worker_jobs.html
│   ├── profile.html
│   ├── admin_services.html
│   └── error.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Notes / current prototype limits
- This is a local demonstration, not a production deployment.
- Payments, SMS/email notifications, maps/live GPS, ratings and worker verification are not implemented.
- Admin creates service entries; service editing/deactivation and customer cancellation can be added next.
- The fair-allocation feature is a simple transparent rule, not an AI model.
- Use HTTPS, CSRF protection, stronger admin provisioning, input rate limiting and production secrets before public deployment.
