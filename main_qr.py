"""
Main CLI Application for QR Code Generation and Scanning.
"""

import argparse
import sys
from qr_generator import generate_qr_code
from qr_scanner import scan_qr_code_image, QRCodeScanner


def main():
    parser = argparse.ArgumentParser(
        description="QR Code Generator & Scanner Application"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Subparser for generating QR codes
    gen_parser = subparsers.add_parser("generate", help="Generate a QR code")
    gen_parser.add_argument(
        "-d", "--data", required=True, help="Data/Text/URL to encode into QR code"
    )
    gen_parser.add_argument(
        "-o",
        "--output",
        default="qrcode.png",
        help="Output image path (default: qrcode.png)",
    )
    gen_parser.add_argument(
        "-ec",
        "--error-correction",
        choices=["L", "M", "Q", "H"],
        default="H",
        help="Error correction level (default: H)",
    )
    gen_parser.add_argument(
        "-s",
        "--box-size",
        type=int,
        default=10,
        help="Pixel box size for each module (default: 10)",
    )
    gen_parser.add_argument(
        "-b",
        "--border",
        type=int,
        default=4,
        help="Border size in module blocks (default: 4)",
    )
    gen_parser.add_argument(
        "--fill-color",
        default="black",
        help="Foreground color (default: black)",
    )
    gen_parser.add_argument(
        "--back-color",
        default="white",
        help="Background color (default: white)",
    )

    # Subparser for scanning QR codes
    scan_parser = subparsers.add_parser("scan", help="Scan a QR code")
    scan_parser.add_argument(
        "-i",
        "--image",
        help="Path to static image file containing QR code",
    )
    scan_parser.add_argument(
        "-c",
        "--camera",
        action="store_true",
        help="Scan live from webcam feed",
    )
    scan_parser.add_argument(
        "--camera-index",
        type=int,
        default=0,
        help="Webcam device index (default: 0)",
    )

    args = parser.parse_args()

    if args.command == "generate":
        print(f"Generating QR Code for: '{args.data}'...")
        generate_qr_code(
            data=args.data,
            output_path=args.output,
            error_correction=args.error_correction,
            box_size=args.box_size,
            border=args.border,
            fill_color=args.fill_color,
            back_color=args.back_color,
        )
        print(f"QR code successfully saved to: {args.output}")

    elif args.command == "scan":
        if args.image:
            print(f"Scanning image file: {args.image}...")
            result = scan_qr_code_image(args.image)
            if result:
                print(f"\n[+] Decoded Data:\n{result}\n")
            else:
                print("\n[-] No valid QR code detected in the image.\n")
        elif args.camera:
            print("Starting live camera scanner...")
            scanner = QRCodeScanner()
            result = scanner.scan_camera(camera_index=args.camera_index)
            if result:
                print(f"\n[+] Decoded Data:\n{result}\n")
            else:
                print("\n[-] No QR code scanned.\n")
        else:
            print("Error: Please specify either --image <path> or --camera to scan.")
            scan_parser.print_help()
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
