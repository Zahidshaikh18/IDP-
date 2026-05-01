#!/bin/bash
# Startup script for IDP Portal

echo "🚀 Starting IDP Portal..."
echo ""

# Navigate to project directory
cd "/Users/apple/Documents/ MIT IDP" || exit

# Activate virtual environment
source .venv/bin/activate

# Check if Flask is installed
if ! python -c "import flask" 2>/dev/null; then
    echo "❌ Flask not found. Installing requirements..."
    pip install -r requirements.txt
fi

# Start the application
echo "✓ Starting Flask application on http://localhost:5001"
echo ""
python app.py

