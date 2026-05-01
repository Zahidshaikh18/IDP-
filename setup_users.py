#!/usr/bin/env python3
"""
Script to ensure all default users are created and working
"""

import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, mongo, generate_password_hash, check_password_hash
import datetime

print("=" * 70)
print("CREATING & VERIFYING DEFAULT USERS")
print("=" * 70)
print()

# Default user credentials
default_users = {
    'teachers': {
        'name': 'Default Teacher',
        'email': 'teacher@mitgurukul.com',
        'password': 'teacher@123',
        'role': 'Teacher'
    },
    'students': {
        'name': 'Aarav',
        'email': 'aarav@gmail.com',
        'password': '12345',
        'grade': '10',
        'role': 'Student'
    },
    'admins': {
        'name': 'Admin',
        'email': 'admin@mitgurukul.com',
        'password': 'admin@123',
        'role': 'Admin'
    }
}

with app.app_context():
    print("Step 1: Creating/Verifying Users in Database")
    print("-" * 70)

    for collection_name, user_info in default_users.items():
        collection = mongo.db[collection_name]

        # Check if user exists
        existing = collection.find_one({'email': user_info['email']})

        if existing:
            print(f"✓ {user_info['role']}: {user_info['email']} - Already exists")

            # Verify password works
            if check_password_hash(existing.get('password', ''), user_info['password']):
                print(f"  ✓ Password verification: PASSED")
            else:
                print(f"  ✗ Password verification: FAILED - Updating password...")
                # Update password
                collection.update_one(
                    {'email': user_info['email']},
                    {'$set': {'password': generate_password_hash(user_info['password'])}}
                )
                print(f"  ✓ Password updated successfully")
        else:
            # Create new user
            user_doc = {
                'name': user_info['name'],
                'email': user_info['email'],
                'password': generate_password_hash(user_info['password']),
                'created_at': datetime.datetime.now(datetime.UTC)
            }

            if collection_name == 'students':
                user_doc['grade'] = user_info['grade']

            collection.insert_one(user_doc)
            print(f"✓ {user_info['role']}: {user_info['email']} - CREATED")
            print(f"  ✓ Password: {user_info['password']}")

    print()
    print("Step 2: Verifying All Users Can Login")
    print("-" * 70)

    # Test each user's credentials
    for collection_name, user_info in default_users.items():
        collection = mongo.db[collection_name]
        user = collection.find_one({'email': user_info['email']})

        if user and check_password_hash(user.get('password', ''), user_info['password']):
            print(f"✓ {user_info['role']} login test: PASSED")
            print(f"  Email: {user_info['email']}")
            print(f"  Password: {user_info['password']}")
        else:
            print(f"✗ {user_info['role']} login test: FAILED")

    print()
    print("Step 3: Database Statistics")
    print("-" * 70)
    print(f"Total Teachers: {mongo.db.teachers.count_documents({})}")
    print(f"Total Students: {mongo.db.students.count_documents({})}")
    print(f"Total Admins: {mongo.db.admins.count_documents({})}")
    print(f"Total Subjects: {mongo.db.subjects.count_documents({})}")
    print(f"Total Assignments: {mongo.db.assignments.count_documents({})}")

    print()
    print("=" * 70)
    print("SUMMARY - LOGIN CREDENTIALS")
    print("=" * 70)
    print()
    print("Teacher Login:")
    print("  Email:    teacher@mitgurukul.com")
    print("  Password: teacher@123")
    print()
    print("Student Login:")
    print("  Email:    aarav@gmail.com")
    print("  Password: 12345")
    print()
    print("Admin Login:")
    print("  Email:    admin@mitgurukul.com")
    print("  Password: admin@123")
    print()
    print("=" * 70)
    print("✓ ALL USERS ARE READY!")
    print("=" * 70)
    print()
    print("Start your app with: python app.py")
    print("Then visit: http://localhost:3000")
    print()

