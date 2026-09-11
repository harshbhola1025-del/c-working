"""
Unit tests for QR Code Generator and Scanner modules.
"""

import os
import tempfile
import unittest
import numpy as np
from PIL import Image

from qr_generator import QRCodeGenerator, generate_qr_code
from qr_scanner import QRCodeScanner, scan_qr_code_image


class TestQRCodeGeneratorAndScanner(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.sample_text = "https://example.com/test_qr_code_12345"

    def tearDown(self):
        self.test_dir.cleanup()

    def test_generate_and_scan_file(self):
        file_path = os.path.join(self.test_dir.name, "test_qr.png")

        # Generate QR code
        pil_img = generate_qr_code(data=self.sample_text, output_path=file_path)
        self.assertTrue(os.path.exists(file_path))
        self.assertIsInstance(pil_img, Image.Image)

        # Scan generated image from file
        decoded_text = scan_qr_code_image(file_path)
        self.assertEqual(decoded_text, self.sample_text)

    def test_generator_cv2_conversion_and_scanner_numpy(self):
        gen = QRCodeGenerator(error_correction="H", box_size=12, border=2)
        pil_img = gen.generate(data=self.sample_text)
        cv2_img = gen.pil_to_cv2(pil_img)

        self.assertIsInstance(cv2_img, np.ndarray)
        self.assertEqual(len(cv2_img.shape), 3)

        # Scan OpenCV numpy image directly
        scanner = QRCodeScanner()
        decoded_text, bbox, straight_qr = scanner.scan_image(cv2_img)

        self.assertEqual(decoded_text, self.sample_text)
        self.assertIsNotNone(bbox)
        self.assertIsNotNone(straight_qr)

    def test_scanner_invalid_image_path(self):
        scanner = QRCodeScanner()
        with self.assertRaises(ValueError):
            scanner.scan_image("non_existent_file_path_123.png")

    def test_scanner_invalid_input_type(self):
        scanner = QRCodeScanner()
        with self.assertRaises(TypeError):
            scanner.scan_image(12345)


if __name__ == "__main__":
    unittest.main()
