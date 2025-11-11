#!/bin/bash

# RAG Chatbot Launcher
# This script activates the virtual environment and starts the Chainlit app

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Change to the script directory
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create .env with your GROQ_API_KEY"
    exit 1
fi

# Start Chainlit app
echo "🚀 Starting RAG Chatbot..."
echo "📂 Documents folder: persistent-context-files/"
echo "🌐 Opening browser at http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Use the venv's Python directly
venv/bin/python -m chainlit run app.py -w
