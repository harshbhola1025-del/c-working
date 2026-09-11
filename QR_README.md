# QR Code Generator & Scanner

A Python solution to generate and scan QR codes using `qrcode` and `opencv-python`.

## Features
- **QR Code Generator**: Create custom QR codes with configurable error correction levels (L, M, Q, H), box size, border, colors, and save options.
- **QR Code Scanner**: Scan and decode QR codes from image files or live camera/webcam video feeds.
- **CLI Interface**: Command line tool to generate and scan QR codes easily.
- **Python Library**: Modular `qr_generator` and `qr_scanner` classes for easy integration into existing Python projects.

---

## Installation & Requirements

Install required dependencies:

```bash
pip install qrcode opencv-python pillow numpy
```

---

## Command Line Usage

### 1. Generating a QR Code

To generate a QR code image:

```bash
python3 main_qr.py generate -d "https://example.com" -o my_qr.png
```

Optional parameters:
- `-ec` / `--error-correction`: Error correction level (`L`, `M`, `Q`, `H`) (default: `H`).
- `-s` / `--box-size`: Pixel size per module block (default: `10`).
- `-b` / `--border`: Border block thickness (default: `4`).
- `--fill-color`: QR code block color (default: `black`).
- `--back-color`: Background color (default: `white`).

Example:
```bash
python3 main_qr.py generate -d "Hello World" -o hello.png -ec H -s 15 --fill-color blue --back-color white
```

### 2. Scanning a QR Code

#### From an Image File:
```bash
python3 main_qr.py scan -i my_qr.png
```

#### From Live Camera Feed:
```bash
python3 main_qr.py scan -c
```
*(Press `q` in the video window to stop/exit).*

---

## Python API Usage

### QR Code Generator (`qr_generator.py`)

```python
from qr_generator import generate_qr_code, QRCodeGenerator

# Using convenience function
pil_img = generate_qr_code(
    data="https://github.com",
    output_path="qrcode.png",
    error_correction="H",
    box_size=10,
    border=4,
    fill_color="black",
    back_color="white"
)

# Using QRCodeGenerator class
generator = QRCodeGenerator(error_correction="M", box_size=8)
pil_image = generator.generate("Custom QR Code Data")
cv2_image = generator.pil_to_cv2(pil_image)
```

### QR Code Scanner (`qr_scanner.py`)

```python
from qr_scanner import scan_qr_code_image, QRCodeScanner

# Scan static image file or numpy frame
text = scan_qr_code_image("qrcode.png")
print("Decoded QR Code:", text)

# Scan using QRCodeScanner instance
scanner = QRCodeScanner()
decoded_text, bbox, straight_qr = scanner.scan_image("qrcode.png")
if decoded_text:
    print(f"Decoded: {decoded_text}")
```

---

## Running Unit Tests

Run the unit test suite:

```bash
python3 -m unittest discover -s tests
```
