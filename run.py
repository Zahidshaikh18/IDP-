#!/usr/bin/env python3
"""
Simple runner script for IDP Portal
"""
import os
import sys

# Change to script directory
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

print("=" * 60)
print("Starting IDP Portal")
print("=" * 60)
print()
print("Project directory:", os.getcwd())
print()

# Import and run the app
try:
    from app import app
    print("✓ Application loaded successfully")
    print()
    print("Opening server at http://localhost:3000")
    print(" Login with:")
    print("   Teacher: teacher@mitgurukul.com / teacher@123")
    print("   Student: aarav@gmail.com / 12345")
    print("   Admin: admin@mitgurukul.com / admin@123")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()

    app.run(debug=True, port=3000, host='0.0.0.0')

except ImportError as e:
    print("❌ Error: Missing dependencies")
    print(f"   {e}")
    print()
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

