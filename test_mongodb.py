#!/usr/bin/env python3
"""Test MongoDB Atlas connection"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import sys

MONGO_URI = "mongodb+srv://shaikhzahid0mk4_db_user:P0MqT39GjsdiT1k0@idp.xsyia3d.mongodb.net/idp_portal?retryWrites=true&w=majority&connectTimeoutMS=5000&serverSelectionTimeoutMS=5000&tlsAllowInvalidCertificates=true"

print("Testing MongoDB Atlas connection...")
print("=" * 60)

try:
    # Create client
    client = MongoClient(MONGO_URI)

    # Test connection
    client.admin.command('ping')

    print("✓ MongoDB Atlas connection successful!")
    print()

    # Get database
    db = client.idp_portal

    # Count documents in collections
    print("Database Statistics:")
    print(f"  Teachers: {db.teachers.count_documents({})}")
    print(f"  Students: {db.students.count_documents({})}")
    print(f"  Admins: {db.admins.count_documents({})}")
    print(f"  Subjects: {db.subjects.count_documents({})}")
    print(f"  Assignments: {db.assignments.count_documents({})}")
    print()

    client.close()
    print("✓ Connection test completed successfully!")

except ServerSelectionTimeoutError:
    print("✗ Error: Cannot connect to MongoDB Atlas")
    print()
    print("Possible reasons:")
    print("  1. No internet connection")
    print("  2. MongoDB Atlas server is down")
    print("  3. Your IP address is not whitelisted in MongoDB Atlas")
    print("  4. Incorrect connection string or credentials")
    print()
    print("Solutions:")
    print("  1. Check your internet connection")
    print("  2. Go to MongoDB Atlas → Network Access → Add IP Address")
    print("  3. Add your current IP or use 0.0.0.0/0 (allow from anywhere)")
    sys.exit(1)

except ConnectionFailure as e:
    print(f"✗ Connection failed: {e}")
    sys.exit(1)

except Exception as e:
    print(f"✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

