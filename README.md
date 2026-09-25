# QR Code Generator & Scanner — Professional Suite

**B.Tech III Semester — Subject-Based Industry-Oriented Project**

## Problem Statement
Digital information sharing increasingly relies on QR codes, but generating and reading them typically requires third-party apps or commercial websites. This project provides a self-contained, enterprise-grade tool to **generate** highly customizable QR codes (with encryption, logo embedding, and smart templates) and **scan/decode** them, either from saved image files or in real time from a live webcam feed.

---

## Core Features & Architecture

### 1. Modern Graphical User Interface (GUI) & Interactive CLI
- **Tkinter/ttk Desktop App**: A clean multi-tab graphical interface:
  - **Generate Tab**: Interactive real-time preview, template builder, color pickers, center logo embedding, encryption toggles, and direct export/clipboard copy.
  - **Scan & Decode Tab**: File drag/browse decoding, embedded live webcam video feed with green bounding boxes, automatic decryption prompts, and one-click URL opening.
  - **Batch Generator Tab**: Bulk generation with multi-core parallel processing, progress tracking, and file import.
  - **History & Logs Tab**: Searchable table of past generated and scanned codes, with CSV export and clear capabilities.
- **Menu-Driven CLI**: For headless environments, terminal lovers, and automation pipelines.
- **Automated Test Suite**: Built-in verification verifying encryption, expiry, logo embedding, batching, and template integrity.

### 2. Standardized Templates
Pre-formatted data generators compliant with mobile device scanners:
- **Wi-Fi Auto-Connect**: `WIFI:T:WPA;S:Network;P:Secret;;` (instant join on Android/iOS)
- **vCard 3.0**: Digital business cards (Name, Phone, Email, Company, Title, Website)
- **Email**: `mailto:` links with pre-filled subject and body
- **SMS**: `smsto:` links with phone number and message
- **URLs / Plain Text**: Standard format

### 3. Center Logo & Branding Embedding
- Embed any custom image/logo (`.png`, `.jpg`, `.ico`, etc.) in the center of the QR code.
- Automatic elevation to High error correction (`H` — 30% recovery tolerance) ensures the code remains effortlessly scannable.
- Adaptive protective border/badge behind the logo prevents module distortion.

### 4. End-to-End Encryption & Anti-Replay Expiry
- **Cipher**: Fernet (AES-128-CBC + HMAC-SHA256 for integrity) via Python's `cryptography` library.
- **Key Derivation**: Argon2id memory-hard KDF (tuned to 64 MiB memory, resistant to GPU/ASIC brute forcing) with automatic fallback to PBKDF2-HMAC-SHA256 (390,000 iterations).
- **Compression**: JSON-wrapped and zlib-compressed before encryption (shrinks density for faster scanning).
- **Time-Limited Expiry**: Anti-replay security tag embedded in the payload. QR codes can automatically expire after $N$ seconds, rendering expired passes or tokens invalid even with the correct passphrase.
- **Self-Contained Payload**: Per-code random salt embedded directly in format tags (`ENC3|...`, `ENC2|...`, `ENC1|...`).

### 5. Multi-core Parallel Batch Generation
- Spreads bulk QR creation across CPU cores using `ProcessPoolExecutor`.
- Noticeably accelerates large batches (class attendance, event tickets, gate passes).

### 6. Smoother Threaded Webcam Capture
- Camera I/O is handled on a dedicated background thread (`_ThreadedCamera`), preventing camera driver latency from stalling the display loop.
- Dynamic downscaling and frame skipping (`detect_every_n_frames`) keeps CPU usage low and frame rates smooth.

---

## Project Structure
```
qr_project/
├── main.py                 # Main entry point (GUI launcher, CLI menu, test runner)
├── gui.py                  # Tkinter & ttk graphical desktop application
├── generator.py             # QR generation engine (custom colors, logo, multi-format export)
├── scanner.py                # QR scanning/decoding engine (image + live webcam)
├── crypto_utils.py           # Argon2id/PBKDF2 key derivation + Fernet AES-128 + zlib
├── templates.py              # Wi-Fi, vCard, Email, and SMS formatters
├── history_manager.py        # Local JSON history logging, search, and CSV export
├── test_qr_system.py         # Automated unit test suite
├── requirements.txt          # Python dependencies
├── build.bat                 # Standalone .exe compiler script (Windows PyInstaller)
├── build.sh                  # Standalone executable compiler script (Linux/macOS)
└── README.md                 # Project documentation
```

---

## Installation & Running

### Requirements
Ensure Python 3.10+ is installed:
```bash
pip install -r requirements.txt
```

### 1. Launch Modern GUI
```bash
python main.py --gui
# or simply
python gui.py
```

### 2. Launch Interactive CLI Menu
```bash
python main.py
```

### 3. Run Automated Tests
```bash
python main.py --test
# or
python test_qr_system.py
```

### 4. Build Standalone Windows Executable (.exe)
Double-click `build.bat` or run:
```cmd
build.bat
```
The compiled, standalone `qr_tool.exe` will be generated inside the `dist/` directory. It requires no Python installation on target machines.

---

## How It Works (Viva Reference)
- **Encoding**: Converts text or binary into an optimal 2D matrix using Reed-Solomon error correction.
- **Styling**: PIL/Pillow dynamically colors matrix modules, composites logos with alpha transparency, and renders background plates.
- **Detection**: OpenCV's `QRCodeDetector` identifies the 3 position locator patterns, performs affine/perspective transformations, and decodes bitstreams.
- **Cryptographic Pipeline**:
  $$\text{Plaintext} \xrightarrow{\text{JSON Wrap}} \xrightarrow{\text{zlib (level 9)}} \xrightarrow{\text{Fernet AES-128-CBC + HMAC}} \text{Encrypted Token}$$
  $$\text{Passphrase} + \text{Salt} \xrightarrow{\text{Argon2id (64MB)}} \text{32-byte Key}$$
