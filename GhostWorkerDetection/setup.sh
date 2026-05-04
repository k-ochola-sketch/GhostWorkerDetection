#!/bin/bash

echo "=== Ghost Worker Detection System Setup ==="

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Generating sample data..."
cd data
python generate_data.py
cd ..

echo "Running system test..."
cd backend
python test_system.py
cd ..

echo "Setup complete!"
echo ""
echo "To start the web dashboard:"
echo "1. cd backend"
echo "2. python app.py"
echo "3. Open http://localhost:5000 in your browser"
echo ""
echo "To run tests again:"
echo "cd backend && python test_system.py"