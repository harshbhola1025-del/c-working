@echo off
REM build.bat - builds a single standalone .exe for Windows
REM Run this on a Windows machine with Python installed.

echo Installing dependencies...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo Building qr_tool.exe (this may take a minute)...
pyinstaller --onefile --name qr_tool ^
  --hidden-import=cv2 ^
  --hidden-import=qrcode ^
  --hidden-import=argon2 ^
  --hidden-import=cryptography ^
  --hidden-import=PIL ^
  --hidden-import=tkinter ^
  --collect-all argon2 ^
  --collect-all qrcode ^
  main.py

echo.
echo Done. Find qr_tool.exe inside the "dist" folder.
echo You can copy just that one .exe file and run it anywhere on
echo Windows without installing Python.
pause
