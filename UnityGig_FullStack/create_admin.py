"""Create the first UnityGig admin account. Run: python create_admin.py"""
import os
from getpass import getpass
import mysql.connector
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()
email = input("Admin email [admin@unitygig.in]: ").strip() or "admin@unitygig.in"
name = input("Admin name [UnityGig Admin]: ").strip() or "UnityGig Admin"
password = getpass("Admin password (minimum 8 characters): ")
if len(password) < 8:
    raise SystemExit("Please use at least 8 characters.")
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "unitygig")
)
cur = conn.cursor()
cur.execute(
    """INSERT INTO users(name,email,password_hash,role)
       VALUES(%s,%s,%s,'admin')
       ON DUPLICATE KEY UPDATE name=VALUES(name), password_hash=VALUES(password_hash), role='admin'""",
    (name, email, generate_password_hash(password))
)
conn.commit()
cur.close()
conn.close()
print(f"Admin account ready: {email}")
