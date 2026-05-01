"""
Script to create default users for IDP Portal
Run this once to set up initial test accounts
"""

from pymongo import MongoClient
from werkzeug.security import generate_password_hash
import datetime

# MongoDB connection
MONGO_URI = "mongodb+srv://shaikhzahid0mk4_db_user:P0MqT39GjsdiT1k0@idp.xsyia3d.mongodb.net/idp_portal?retryWrites=true&w=majority"

client = MongoClient(MONGO_URI)
db = client.idp_portal

# Create default users
default_users = {
    'teachers': [
        {
            'name': 'Default Teacher',
            'email': 'teacher@mitgurukul.com',
            'password': generate_password_hash('teacher@123'),
            'created_at': datetime.datetime.now(datetime.UTC)
        }
    ],
    'students': [
        {
            'name': 'Aarav',
            'email': 'aarav@gmail.com',
            'password': generate_password_hash('12345'),
            'grade': '10',
            'created_at': datetime.datetime.now(datetime.UTC)
        }
    ],
    'admins': [
        {
            'name': 'Admin',
            'email': 'admin@mitgurukul.com',
            'password': generate_password_hash('admin@123'),
            'created_at': datetime.datetime.now(datetime.UTC)
        }
    ]
}

# Insert users (only if they don't exist)
for collection_name, users in default_users.items():
    collection = db[collection_name]
    for user in users:
        # Check if user already exists
        existing = collection.find_one({'email': user['email']})
        if existing:
            print(f"✓ User {user['email']} already exists in {collection_name}")
        else:
            collection.insert_one(user)
            print(f"✓ Created user: {user['email']} in {collection_name}")

print("\n✅ Default users setup complete!")
print("\n📝 Login Credentials:")
print("\nTeacher:")
print("  Email: teacher@mitgurukul.com")
print("  Password: teacher@123")
print("\nStudent:")
print("  Email: aarav@gmail.com")
print("  Password: 12345")
print("\nAdmin:")
print("  Email: admin@mitgurukul.com")
print("  Password: admin@123")

client.close()

