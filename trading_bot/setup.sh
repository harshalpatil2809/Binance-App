#!/bin/bash
# Setup script for Trading Bot

echo "================================"
echo "Trading Bot Setup Script"
echo "================================"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate  (Linux/macOS)"
echo "  venv\Scripts\activate      (Windows)"
echo ""
echo "To get started, run:"
echo "  python cli.py --help"
echo ""
echo "Example:"
echo "  python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.1"
echo ""
