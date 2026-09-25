"""
main.py
-------
QR Code Generator & Scanner - Main Application Entry Point.

Run this file to access either:
- The modern Graphical User Interface (GUI)
- The interactive command-line interface (CLI)
- The automated test suite
"""

import sys
import os

# Add local package directory to sys.path
PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
if PACKAGE_DIR not in sys.path:
    sys.path.insert(0, PACKAGE_DIR)

from generator import generate_from_input
from scanner import scan_from_input


def run_tests():
    """Run the test suite programmatically."""
    import unittest
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=PACKAGE_DIR, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def main():
    # Handle command-line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ["--gui", "-g"]:
            from gui import launch_gui
            launch_gui()
            return
        elif arg in ["--test", "-t"]:
            success = run_tests()
            sys.exit(0 if success else 1)
        elif arg in ["--cli-gen"]:
            generate_from_input()
            return
        elif arg in ["--cli-scan"]:
            scan_from_input()
            return

    # Interactive menu
    while True:
        print("\n=======================================================")
        print("     QR Code Generator & Scanner — Complete Suite      ")
        print("=======================================================")
        print("1. Launch Modern Graphical User Interface (GUI)")
        print("2. CLI: Generate QR Code")
        print("3. CLI: Scan / Decode QR Code")
        print("4. Run Automated Self-Tests")
        print("5. Exit")
        print("-------------------------------------------------------")
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            try:
                from gui import launch_gui
                print("Launching GUI window...")
                launch_gui()
            except Exception as e:
                print(f"Failed to launch GUI: {e}")
                print("Falling back to CLI menu.")
        elif choice == "2":
            generate_from_input()
        elif choice == "3":
            scan_from_input()
        elif choice == "4":
            print("\nRunning automated tests...")
            run_tests()
        elif choice == "5":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice, please select between 1 and 5.")


if __name__ == "__main__":
    main()
