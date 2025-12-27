#!/bin/bash

echo "🔧 Local Development Setup"
echo "=========================="

echo "1️⃣  Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo "2️⃣  Checking Tesseract OCR..."
tesseract --version

if [ $? -ne 0 ]; then
    echo "⚠️  Tesseract not found. Installing..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y tesseract-ocr
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install tesseract
    else
        echo "❌ Please install Tesseract manually"
        exit 1
    fi
fi

echo "3️⃣  Creating virtual environment..."
python3 -m venv venv

echo "4️⃣  Activating virtual environment..."
source venv/bin/activate

echo "5️⃣  Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
    echo "6️⃣  Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please configure your .env file"
fi

echo "7️⃣  Creating directories..."
mkdir -p uploads outputs

echo "✅ Setup complete!"
echo ""
echo "🚀 To start the server:"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --reload"
echo ""
echo "📚 API docs will be at: http://localhost:8000/docs"
