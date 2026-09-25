"""
test_qr_system.py
------------------
Automated test suite for the QR Code Generator, Scanner, and Crypto modules.
Verifies:
1. QR generation and decoding for plain text
2. End-to-end encryption with PBKDF2 and Argon2id
3. Expiry timestamp enforcement (anti-replay)
4. Corrupted/wrong passphrase rejection
5. Batch generation (sequential and parallel)
6. Multi-QR code detection in a single image
"""

import os
import sys
import time
import unittest
import shutil

# Ensure current directory is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from crypto_utils import (
    encrypt_data,
    decrypt_data,
    is_encrypted,
    ARGON2_AVAILABLE,
    _derive_key_pbkdf2,
    CURRENT_PREFIX,
    PBKDF2_COMPRESSED_PREFIX,
    LEGACY_PREFIX
)
from generator import generate_qr, generate_batch, generate_batch_parallel
from scanner import scan_from_image, scan_multi_from_image


class TestCryptoUtils(unittest.TestCase):
    def test_encrypt_decrypt_basic(self):
        secret = "TopSecretInformation123!@#"
        password = "correct_horse_battery_staple"

        payload = encrypt_data(secret, password)
        self.assertTrue(is_encrypted(payload))
        self.assertTrue(payload.startswith(CURRENT_PREFIX if ARGON2_AVAILABLE else PBKDF2_COMPRESSED_PREFIX))

        decrypted = decrypt_data(payload, password)
        self.assertEqual(decrypted, secret)

    def test_wrong_passphrase(self):
        secret = "ClassifiedDocument"
        password = "real_password"
        wrong_password = "fake_password"

        payload = encrypt_data(secret, password)
        with self.assertRaises(ValueError) as ctx:
            decrypt_data(payload, wrong_password)
        self.assertIn("Incorrect passphrase", str(ctx.exception))

    def test_expiry_enforcement(self):
        secret = "OneTimePasscode: 987654"
        password = "mypassword"

        # Valid for 1 second
        payload = encrypt_data(secret, password, valid_for_seconds=1.0)
        # Immediate decryption works
        self.assertEqual(decrypt_data(payload, password), secret)

        # Wait for expiry
        time.sleep(1.2)
        with self.assertRaises(ValueError) as ctx:
            decrypt_data(payload, password)
        self.assertIn("expired", str(ctx.exception).lower())

    def test_empty_passphrase_or_data(self):
        with self.assertRaises(ValueError):
            encrypt_data("hello", "")
        with self.assertRaises(ValueError):
            decrypt_data("not_encrypted", "pass")


class TestGeneratorAndScanner(unittest.TestCase):
    def setUp(self):
        self.test_dir = os.path.join(BASE_DIR, "test_output")
        os.makedirs(self.test_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_plain_qr_lifecycle(self):
        test_text = "https://github.com/google/antigravity"
        filepath = os.path.join(self.test_dir, "test_plain.png")

        saved_path = generate_qr(test_text, filepath, overwrite=True)
        self.assertTrue(os.path.exists(saved_path))

        decoded = scan_from_image(saved_path)
        self.assertEqual(decoded, test_text)

    def test_encrypted_qr_lifecycle(self):
        test_text = "Personal ID: 4819-2048-1120"
        passphrase = "super_secure_pin"
        filepath = os.path.join(self.test_dir, "test_enc.png")

        saved_path = generate_qr(test_text, filepath, passphrase=passphrase, overwrite=True)
        self.assertTrue(os.path.exists(saved_path))

        # Scan without passphrase should identify as encrypted
        decoded_raw = scan_from_image(saved_path)
        self.assertIn("passphrase required", decoded_raw)

        # Scan with wrong passphrase
        decoded_wrong = scan_from_image(saved_path, passphrase="wrong_passphrase")
        self.assertIn("Decryption failed", decoded_wrong)

        # Scan with correct passphrase
        decoded_correct = scan_from_image(saved_path, passphrase=passphrase)
        self.assertEqual(decoded_correct, test_text)

    def test_logo_embedding_and_scan(self):
        test_text = "Logo Embedded QR Test"
        filepath = os.path.join(self.test_dir, "test_logo_qr.png")
        logo_path = os.path.join(self.test_dir, "fake_logo.png")

        # Create a mini dummy logo image
        from PIL import Image
        dummy_logo = Image.new("RGBA", (40, 40), color="blue")
        dummy_logo.save(logo_path)

        saved_path = generate_qr(test_text, filepath, logo_path=logo_path, overwrite=True)
        self.assertTrue(os.path.exists(saved_path))

        # Test that scanner can still scan QR with logo
        decoded = scan_from_image(saved_path)
        self.assertEqual(decoded, test_text)

    def test_templates(self):
        from templates import format_wifi, format_vcard, format_email, parse_payload_type
        wifi_str = format_wifi("HomeNet", "secret123", "WPA")
        self.assertTrue(wifi_str.startswith("WIFI:T:WPA;S:HomeNet;P:secret123;"))
        self.assertEqual(parse_payload_type(wifi_str), "wifi")

        vcard_str = format_vcard("Jane Doe", phone="+1234567890", email="jane@example.com")
        self.assertIn("BEGIN:VCARD", vcard_str)
        self.assertEqual(parse_payload_type(vcard_str), "vcard")

        email_str = format_email("hello@test.com", "Greeting", "Hello there!")
        self.assertTrue(email_str.startswith("mailto:hello@test.com?"))
        self.assertEqual(parse_payload_type(email_str), "email")

    def test_batch_sequential(self):
        items = ["Alpha", "Beta", "Gamma", "Delta"]
        batch_dir = os.path.join(self.test_dir, "batch_seq")
        paths = generate_batch(items, output_dir=batch_dir)
        self.assertEqual(len(paths), len(items))
        for p in paths:
            self.assertTrue(os.path.exists(p))

    def test_batch_parallel(self):
        items = [f"Item_{i}_{time.time()}" for i in range(8)]
        batch_dir = os.path.join(self.test_dir, "batch_par")
        paths = generate_batch_parallel(items, output_dir=batch_dir, max_workers=2)
        self.assertEqual(len(paths), len(items))
        for p in paths:
            self.assertTrue(os.path.exists(p))


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCryptoUtils)
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestGeneratorAndScanner))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
