"""
QR Code Scanner Module

Provides functionality to scan and decode QR codes from image files
or live camera video feeds using OpenCV (`cv2.QRCodeDetector`).
"""

from typing import Optional, Tuple, Union
import cv2
import numpy as np


class QRCodeScanner:
    """Class to handle QR code scanning from image files or webcam feeds."""

    def __init__(self):
        """Initialize OpenCV QRCodeDetector."""
        self.detector = cv2.QRCodeDetector()

    def scan_image(
        self, image_input: Union[str, np.ndarray]
    ) -> Tuple[Optional[str], Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Scan a QR code from an image file path or OpenCV numpy BGR image array.

        :param image_input: File path (str) or BGR image (np.ndarray).
        :return: Tuple of (decoded_text, bbox, straight_qrcode).
                 decoded_text is None if no QR code found/decoded.
        """
        if isinstance(image_input, str):
            img = cv2.imread(image_input)
            if img is None:
                raise ValueError(f"Unable to read image file at: {image_input}")
        elif isinstance(image_input, np.ndarray):
            img = image_input
        else:
            raise TypeError("image_input must be a file path (str) or numpy ndarray")

        decoded_info, bbox, straight_qrcode = self.detector.detectAndDecode(img)
        if decoded_info:
            return decoded_info, bbox, straight_qrcode
        return None, None, None

    def scan_camera(
        self, camera_index: int = 0, display_window: bool = True
    ) -> Optional[str]:
        """
        Start camera feed and scan for QR codes.

        :param camera_index: Device index of camera (default 0).
        :param display_window: Whether to show OpenCV window with detection overlay.
        :return: Decoded QR code text if found, or None if user quits.
        """
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            print(f"Error: Could not open video device index {camera_index}")
            return None

        print("Press 'q' in the window to quit scanning.")
        decoded_text = None

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Failed to grab frame from camera.")
                    break

                info, bbox, _ = self.detector.detectAndDecode(frame)

                if info:
                    decoded_text = info
                    print(f"QR Code Detected: {decoded_text}")

                    # Draw bounding box if detected
                    if bbox is not None:
                        pts = bbox.astype(int)
                        n = len(pts[0])
                        for i in range(n):
                            pt1 = tuple(pts[0][i])
                            pt2 = tuple(pts[0][(i + 1) % n])
                            cv2.line(frame, pt1, pt2, (0, 255, 0), 3)

                    if display_window:
                        cv2.putText(
                            frame,
                            f"Decoded: {info}",
                            (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 255, 0),
                            2,
                        )

                if display_window:
                    cv2.imshow("QR Code Scanner", frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord("q"):
                        break
                    if decoded_text:
                        # Pause briefly then return detected text
                        cv2.waitKey(1000)
                        break
        finally:
            cap.release()
            if display_window:
                cv2.destroyAllWindows()

        return decoded_text


def scan_qr_code_image(image_input: Union[str, np.ndarray]) -> Optional[str]:
    """
    Convenience function to scan QR code from an image file or numpy array.

    :param image_input: Image file path or OpenCV BGR numpy array.
    :return: Decoded string or None.
    """
    scanner = QRCodeScanner()
    text, _, _ = scanner.scan_image(image_input)
    return text
