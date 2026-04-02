#!/bin/bash
# ALIDA V2 Lightning Runner

echo "=========================================================="
echo "          Starting ALIDA V2 High-Performance Server       "
echo "=========================================================="

cd "/Users/samar/Desktop/code/ILDA"

# Cleanup old instances
echo "-> Checking for hanging ports..."
pkill -f "uvicorn main:app" 2>/dev/null
pkill -f "python app.py" 2>/dev/null
sleep 1

# Activate Virtual Environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "[!] Virtual environment not found in venv/bin/activate"
    exit 1
fi

echo ""
echo "✅ ALIDA V2 is live!"
echo "🌐 Dashboard URL: http://127.0.0.1:8000"
echo "=========================================================="
echo "Press [CTRL+C] or close this window to shut down."

# Open browser first before blocking
open http://127.0.0.1:8000

echo "-> Booting up native FastAPI backend (Port 8000)..."
uvicorn main:app --host 127.0.0.1 --port 8000
