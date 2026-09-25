#!/bin/bash
# build.sh - builds a single standalone executable for Linux/Mac
# Run this on a Linux or Mac machine with Python 3 installed.

set -e

echo "Installing dependencies..."
pip install -r requirements.txt --break-system-packages 2>/dev/null || pip install -r requirements.txt
pip install pyinstaller --break-system-packages 2>/dev/null || pip install pyinstaller

echo ""
echo "Building qr_tool (this may take a minute)..."
pyinstaller --onefile --name qr_tool \
  --hidden-import=cv2 \
  --hidden-import=qrcode \
  --hidden-import=argon2 \
  --hidden-import=cryptography \
  --collect-all argon2 \
  --collect-all qrcode \
  main.py

echo ""
echo "Done. Find the 'qr_tool' executable inside the dist/ folder."
echo "You can copy just that one file and run it anywhere on the same"
echo "OS without installing Python: ./dist/qr_tool"
