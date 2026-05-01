#!/usr/bin/env python3
"""
MongoDB Atlas Connection Diagnostic and Fix Tool
Tests connection and provides detailed error information
"""

import sys
import os

print("=" * 70)
print("MongoDB Atlas Connection Diagnostic Tool")
print("=" * 70)
print()

# Test 1: Check if required packages are installed
print("Step 1: Checking required packages...")
try:
    import pymongo
    print(f"  ✓ pymongo installed (version {pymongo.__version__})")
except ImportError:
    print("  ✗ pymongo not found - installing...")
    os.system("pip install pymongo")
    import pymongo

try:
    import dns.resolver
    print(f"  ✓ dnspython installed")
except ImportError:
    print("  ✗ dnspython not found - installing...")
    os.system("pip install dnspython")
    import dns.resolver

print()

# Test 2: Test DNS SRV resolution
print("Step 2: Testing DNS SRV resolution...")
try:
    import dns.resolver
    answers = dns.resolver.resolve('_mongodb._tcp.idp.xsyia3d.mongodb.net', 'SRV')
    print(f"  ✓ DNS SRV records found: {len(list(answers))} servers")
except Exception as e:
    print(f"  ✗ DNS SRV resolution failed: {e}")
    print("  → This means your DNS cannot resolve MongoDB Atlas cluster")
print()

# Test 3: Test MongoDB connection with various configurations
print("Step 3: Testing MongoDB Atlas connection...")
print()

# Your original connection string
MONGO_URI_BASE = "mongodb+srv://shaikhzahid0mk4_db_user:P0MqT39GjsdiT1k0@idp.xsyia3d.mongodb.net/"

# Different connection string variations to test
connection_configs = [
    {
        "name": "Standard Connection (with SSL fix)",
        "uri": MONGO_URI_BASE + "idp_portal?retryWrites=true&w=majority&tlsAllowInvalidCertificates=true"
    },
    {
        "name": "With Extended Timeouts",
        "uri": MONGO_URI_BASE + "idp_portal?retryWrites=true&w=majority&tlsAllowInvalidCertificates=true&connectTimeoutMS=10000&serverSelectionTimeoutMS=10000&socketTimeoutMS=10000"
    },
    {
        "name": "With SSL and Strict Mode Off",
        "uri": MONGO_URI_BASE + "idp_portal?ssl=true&ssl_cert_reqs=CERT_NONE&retryWrites=true&w=majority"
    }
]

successful_config = None

for config in connection_configs:
    print(f"Testing: {config['name']}")
    try:
        from pymongo import MongoClient
        from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure

        client = MongoClient(config['uri'])

        # Test the connection
        client.admin.command('ping')

        print(f"  ✓ SUCCESS! Connection established")
        print(f"  ✓ Server info: {client.server_info()['version']}")

        # Get database statistics
        db = client.idp_portal
        print(f"  ✓ Database 'idp_portal' accessible")
        print(f"     - Collections: {db.list_collection_names()}")

        successful_config = config
        client.close()
        break

    except ServerSelectionTimeoutError as e:
        print(f"  ✗ Server Selection Timeout")
        print(f"     Error: {str(e)[:100]}...")
    except ConnectionFailure as e:
        print(f"  ✗ Connection Failed")
        print(f"     Error: {e}")
    except Exception as e:
        print(f"  ✗ Unexpected Error: {type(e).__name__}")
        print(f"     Error: {e}")
    print()

print("=" * 70)
print("DIAGNOSIS RESULTS")
print("=" * 70)
print()

if successful_config:
    print("✓ CONNECTION SUCCESSFUL!")
    print()
    print("Working connection string:")
    print(successful_config['uri'])
    print()
    print("RECOMMENDED ACTIONS:")
    print("1. Update your config.py with the working connection string above")
    print("2. Ensure dnspython is in your requirements.txt")
    print("3. Make sure your virtual environment has all packages installed")
    print()
else:
    print("✗ ALL CONNECTION ATTEMPTS FAILED")
    print()
    print("POSSIBLE ISSUES:")
    print()
    print("1. IP WHITELIST (Most Common Issue)")
    print("   → Go to MongoDB Atlas → Network Access")
    print("   → Click 'Add IP Address'")
    print("   → Choose 'Allow Access from Anywhere' (0.0.0.0/0)")
    print("   → Wait 1-2 minutes for changes to propagate")
    print()
    print("2. INCORRECT CREDENTIALS")
    print("   → Username: shaikhzahid0mk4_db_user")
    print("   → Password: P0MqT39GjsdiT1k0")
    print("   → Verify these in MongoDB Atlas → Database Access")
    print()
    print("3. CLUSTER NOT RUNNING")
    print("   → Check MongoDB Atlas Dashboard")
    print("   → Ensure cluster status is 'Active' (green)")
    print()
    print("4. DNS ISSUES")
    print("   → Check your internet connection")
    print("   → Try: ping idp.xsyia3d.mongodb.net")
    print()
    print("5. FIREWALL/VPN BLOCKING")
    print("   → Disable VPN temporarily")
    print("   → Check corporate firewall settings")
    print()
    print("6. SSL CERTIFICATE ISSUES (macOS)")
    print("   → Run: /Applications/Python\\ 3.*/Install\\ Certificates.command")
    print("   → Or use tlsAllowInvalidCertificates=true (already in config)")
    print()

print("=" * 70)
print()

# Test 4: Network connectivity to MongoDB Atlas
print("Step 4: Testing network connectivity to MongoDB Atlas...")
import socket
try:
    # Try to resolve the hostname
    ip = socket.gethostbyname('idp.xsyia3d.mongodb.net')
    print(f"  ✓ DNS resolution successful: {ip}")

    # Try to connect to MongoDB port
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    result = sock.connect_ex((ip, 27017))
    sock.close()

    if result == 0:
        print(f"  ✓ Port 27017 is accessible")
    else:
        print(f"  ✗ Port 27017 is not accessible (firewall/network issue)")

except socket.gaierror:
    print(f"  ✗ DNS resolution failed - check internet connection")
except Exception as e:
    print(f"  ✗ Network test failed: {e}")

print()
print("=" * 70)

