"""
generator.py
------------
QR Code Generator module.
Takes text/URL/contact data from the user and generates a QR code image.

Features:
- Customizable size, borders, fill/back colors
- Automatic unique file naming
- Logo/icon embedding in the center of QR code with transparency support
- In-memory PIL Image generation (for GUI live preview)
- Multi-format export (PNG, JPEG, PDF, SVG)
- End-to-end encryption with optional expiry (anti-replay)
- Batch generation (sequential and multi-process parallel)
- History logging integration
"""

import os
from typing import Optional, Union, List
from getpass import getpass
from PIL import Image

import qrcode
import qrcode.image.svg
import qrcode.constants

from crypto_utils import encrypt_data
from history_manager import log_event
from templates import parse_payload_type


def _unique_filename(filename: str) -> str:
    """
    If `filename` already exists, append (1), (2), etc. so a generate
    call never silently overwrites a previous QR code.
    """
    if not os.path.exists(filename):
        return filename

    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = f"{base}({counter}){ext}"
    while os.path.exists(new_filename):
        counter += 1
        new_filename = f"{base}({counter}){ext}"
    return new_filename


def _embed_logo(qr_img: Image.Image, logo_path: str, logo_ratio: float = 0.22, back_color: str = "white") -> Image.Image:
    """
    Embed an image/logo in the center of a QR code image with clean padding.
    """
    if not os.path.exists(logo_path):
        return qr_img

    try:
        logo = Image.open(logo_path).convert("RGBA")
    except Exception as e:
        print(f"Warning: Could not open logo image ({e}). Skipping logo embedding.")
        return qr_img

    qr_w, qr_h = qr_img.size
    max_logo_w = int(qr_w * logo_ratio)
    max_logo_h = int(qr_h * logo_ratio)

    logo.thumbnail((max_logo_w, max_logo_h), Image.Resampling.LANCZOS)
    logo_w, logo_h = logo.size

    # Convert base QR image to RGBA for blending
    base_img = qr_img.convert("RGBA")

    # Create a small protective background badge behind logo
    pad = max(4, int(min(qr_w, qr_h) * 0.015))
    badge = Image.new("RGBA", (logo_w + 2 * pad, logo_h + 2 * pad), back_color)

    # Position calculations
    pos_x = (qr_w - logo_w) // 2
    pos_y = (qr_h - logo_h) // 2

    base_img.paste(badge, (pos_x - pad, pos_y - pad), badge)
    base_img.paste(logo, (pos_x, pos_y), logo)

    return base_img.convert("RGB")


def create_qr_image(data: str, box_size: int = 10, border: int = 4,
                    fill_color: str = "black", back_color: str = "white",
                    error_correction: str = "M",
                    logo_path: Optional[str] = None,
                    passphrase: Optional[str] = None,
                    valid_for_seconds: Optional[float] = None) -> Image.Image:
    """
    Generate an in-memory PIL Image object without saving to disk.
    Ideal for real-time GUI preview and custom workflows.
    """
    if not data or not data.strip():
        raise ValueError("Cannot generate a QR code from empty data.")

    actual_data = data
    if passphrase:
        actual_data = encrypt_data(data, passphrase, valid_for_seconds=valid_for_seconds)

    # If embedding a logo, default to high error correction (H) so 30% damage tolerance is preserved
    effective_ec = "H" if logo_path else error_correction.upper()

    ec_map = {
        "L": qrcode.constants.ERROR_CORRECT_L,
        "M": qrcode.constants.ERROR_CORRECT_M,
        "Q": qrcode.constants.ERROR_CORRECT_Q,
        "H": qrcode.constants.ERROR_CORRECT_H,
    }
    ec_level = ec_map.get(effective_ec, qrcode.constants.ERROR_CORRECT_M)

    qr = qrcode.QRCode(
        version=None,
        error_correction=ec_level,
        box_size=box_size,
        border=border,
    )
    qr.add_data(actual_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")

    if logo_path and os.path.exists(logo_path):
        img = _embed_logo(img, logo_path, back_color=back_color)

    return img


def generate_qr(data: str, filename: str = "output.png", box_size: int = 10,
                 border: int = 4, fill_color: str = "black",
                 back_color: str = "white",
                 error_correction: str = "M",
                 overwrite: bool = False,
                 passphrase: Optional[str] = None,
                 valid_for_seconds: Optional[float] = None,
                 logo_path: Optional[str] = None,
                 log_history: bool = True) -> str:
    """
    Generate a QR code image from the given data and save it to disk.

    Supports PNG, JPG/JPEG, PDF, and SVG file extensions.
    """
    if not data or not data.strip():
        raise ValueError("Cannot generate a QR code from empty data.")

    output_dir = os.path.dirname(filename)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    if not overwrite:
        filename = _unique_filename(filename)

    _, ext = os.path.splitext(filename.lower())

    if ext == ".svg":
        actual_data = encrypt_data(data, passphrase, valid_for_seconds=valid_for_seconds) if passphrase else data
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=box_size,
            border=border,
            image_factory=qrcode.image.svg.SvgPathImage,
        )
        qr.add_data(actual_data)
        qr.make(fit=True)
        img = qr.make_image()
        img.save(filename)
    else:
        img = create_qr_image(
            data=data,
            box_size=box_size,
            border=border,
            fill_color=fill_color,
            back_color=back_color,
            error_correction=error_correction,
            logo_path=logo_path,
            passphrase=passphrase,
            valid_for_seconds=valid_for_seconds
        )
        if ext == ".pdf":
            img.save(filename, "PDF", resolution=100.0)
        else:
            img.save(filename)

    if log_history:
        log_event(
            action="generate",
            content=data[:120] + ("..." if len(data) > 120 else ""),
            content_type=parse_payload_type(data),
            encrypted=bool(passphrase),
            extra={"filename": filename}
        )

    return filename


def generate_batch(data_list: List[str], output_dir: str = "qrcodes") -> List[str]:
    """
    Generate QR codes for a list of data strings in one go, sequentially.
    """
    saved_paths = []
    for i, data in enumerate(data_list, start=1):
        if not data or not str(data).strip():
            continue
        try:
            path = generate_qr(str(data), f"{output_dir}/qr_{i}.png", log_history=False)
            saved_paths.append(path)
        except Exception as e:
            print(f"Failed to generate QR for entry {i} ({data!r}): {e}")
    return saved_paths


def _generate_single_for_pool(args):
    """Top-level worker function for ProcessPoolExecutor."""
    data, idx, output_dir = args
    if not data or not str(data).strip():
        return None
    try:
        return generate_qr(str(data), f"{output_dir}/qr_{idx}.png", log_history=False)
    except Exception as e:
        print(f"Failed to generate QR for entry {idx} ({data!r}): {e}")
        return None


def generate_batch_parallel(data_list: List[str], output_dir: str = "qrcodes", max_workers: Optional[int] = None) -> List[str]:
    """
    Parallel version of generate_batch() using multiple CPU processes.
    """
    from concurrent.futures import ProcessPoolExecutor

    if not data_list:
        return []

    os.makedirs(output_dir, exist_ok=True)

    args = [(d, i, output_dir) for i, d in enumerate(data_list, start=1)]
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(_generate_single_for_pool, args))

    return [r for r in results if r is not None]


def generate_from_input():
    """CLI wrapper: prompt the user for data and generate a QR code."""
    print("\n--- QR Code Generator ---")
    print("1. Generate a single QR code")
    print("2. Generate a batch (comma-separated values)")
    choice = input("Choose an option (1/2): ").strip()

    if choice == "2":
        raw = input("Enter comma-separated data (e.g. url1,url2,url3): ").strip()
        items = [item.strip() for item in raw.split(",") if item.strip()]
        if not items:
            print("No valid entries found. Aborting.")
            return
        if len(items) >= 8:
            paths = generate_batch_parallel(items)
        else:
            paths = generate_batch(items)
        print(f"Generated {len(paths)} QR code(s):")
        for p in paths:
            print(f"  -> {p}")
        return

    data = input("Enter text / URL / data to encode: ").strip()
    if not data:
        print("No data entered. Aborting.")
        return

    encrypt_choice = input("Encrypt this QR code with a passphrase? (y/n): ").strip().lower()
    passphrase = None
    valid_for_seconds = None
    if encrypt_choice == "y":
        passphrase = getpass("Enter passphrase (hidden): ").strip()
        if not passphrase:
            print("No passphrase entered — generating without encryption.")
            passphrase = None
        else:
            expiry_raw = input("Expire after how many seconds? (blank = never expires): ").strip()
            if expiry_raw:
                try:
                    valid_for_seconds = float(expiry_raw)
                except ValueError:
                    print("Invalid number — generating without expiry.")

    logo_choice = input("Embed a center logo image? (y/n): ").strip().lower()
    logo_path = None
    if logo_choice == "y":
        logo_input = input("Enter path to logo image file: ").strip()
        if os.path.exists(logo_input):
            logo_path = logo_input
        else:
            print(f"File not found: {logo_input}. Skipping logo.")

    filename = input("Enter output filename (default: qrcodes/output.png): ").strip()
    if not filename:
        filename = "qrcodes/output.png"

    try:
        path = generate_qr(data, filename, passphrase=passphrase,
                           valid_for_seconds=valid_for_seconds,
                           logo_path=logo_path)
        print(f"QR code generated successfully -> {path}")
        if passphrase:
            print("This QR code is encrypted — the passphrase will be required to read it.")
            if valid_for_seconds:
                print(f"It will expire {valid_for_seconds:.0f} seconds after generation.")
    except ValueError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    generate_from_input()
