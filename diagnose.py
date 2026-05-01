#!/usr/bin/env python3
"""
Diagnostic script to check IDP Portal setup
"""

import sys
import os

print("=" * 60)
print("IDP Portal Diagnostic Check")
print("=" * 60)
print()

# Check Python version
print(f"✓ Python version: {sys.version}")
print()

# Check current directory
print(f"✓ Current directory: {os.getcwd()}")
print()

# Try importing Flask
try:
    import flask
    print(f"✓ Flask installed: version {flask.__version__}")
except ImportError as e:
    print(f"✗ Flask not found: {e}")
    sys.exit(1)

# Try importing Flask-PyMongo
try:
    import flask_pymongo
    print(f"✓ Flask-PyMongo installed")
except ImportError as e:
    print(f"✗ Flask-PyMongo not found: {e}")
    sys.exit(1)

# Try importing pymongo
try:
    import pymongo
    print(f"✓ PyMongo installed: version {pymongo.__version__}")
except ImportError as e:
    print(f"✗ PyMongo not found: {e}")
    sys.exit(1)

# Try importing dnspython
try:
    import dns
    print(f"✓ dnspython installed")
except ImportError as e:
    print(f"✗ dnspython not found: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("All dependencies installed correctly!")
print("=" * 60)
print()

# Now try to import the app
print("Attempting to import app.py...")
try:
    from app import app
    print("✓ app.py imported successfully")
    print()
    print("Starting Flask server on http://localhost:5001")
    print("Press Ctrl+C to stop")
    print()
    app.run(debug=True, port=5001, host='127.0.0.1')
except Exception as e:
    print(f"✗ Error importing or running app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

