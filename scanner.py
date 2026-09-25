"""
scanner.py
----------
QR Code Scanner module.
Decodes QR codes from an image file, an in-memory image array, or a live webcam
feed using OpenCV's built-in QRCodeDetector.
"""

import os
import threading
import time
from typing import Optional, Tuple, List, Union
from getpass import getpass

import cv2
import numpy as np

from crypto_utils import is_encrypted, decrypt_data
from history_manager import log_event
from templates import parse_payload_type


class _ThreadedCamera:
    """
    Reads frames from the camera in a dedicated background thread,
    instead of the main loop calling cap.read() directly.
    """

    def __init__(self, camera_index: int = 0):
        self.cap = cv2.VideoCapture(camera_index)
        self._lock = threading.Lock()
        self._ret = False
        self._frame = None
        self._running = False

        if self.cap.isOpened():
            ret, frame = self.cap.read()
            self._ret, self._frame = ret, frame
            self._running = True
            self._thread = threading.Thread(target=self._update, daemon=True)
            self._thread.start()

    def _update(self):
        while self._running:
            ret, frame = self.cap.read()
            with self._lock:
                self._ret, self._frame = ret, frame
            if not ret:
                self._running = False
                break

    def isOpened(self):
        return self.cap.isOpened()

    def read(self):
        with self._lock:
            if self._frame is None:
                return self._ret, None
            return self._ret, self._frame.copy()

    def release(self):
        self._running = False
        if hasattr(self, "_thread"):
            self._thread.join(timeout=1.0)
        self.cap.release()


def resolve_scanned_data(raw_data: str, passphrase: Optional[str] = None) -> Tuple[str, bool]:
    """
    Given raw decoded QR text, transparently decrypt it if it's an
    encrypted payload from this project's generator.

    Returns:
        Tuple of (result_string, was_encrypted: bool).
    """
    if not is_encrypted(raw_data):
        return raw_data, False

    if not passphrase:
        return "[Encrypted QR code — passphrase required]", True

    try:
        return decrypt_data(raw_data, passphrase), True
    except ValueError as e:
        return f"[Decryption failed: {e}]", True


def scan_from_cv2_image(img: np.ndarray, passphrase: Optional[str] = None, log_history: bool = True) -> Optional[str]:
    """
    Decode a single QR code directly from an in-memory OpenCV BGR image array.
    """
    if img is None:
        return None

    detector = cv2.QRCodeDetector()
    data, points, _ = detector.detectAndDecode(img)

    if not data:
        return None

    result, was_enc = resolve_scanned_data(data, passphrase)

    if log_history and not result.startswith("["):
        log_event(
            action="scan",
            content=result[:120] + ("..." if len(result) > 120 else ""),
            content_type=parse_payload_type(result),
            encrypted=was_enc
        )

    return result


def scan_from_image(image_path: str, passphrase: Optional[str] = None, log_history: bool = True) -> Optional[str]:
    """
    Decode a single QR code from an image file on disk.
    """
    if not os.path.exists(image_path):
        print(f"Error: file not found -> {image_path}")
        return None

    img = cv2.imread(image_path)
    if img is None:
        print("Error: could not read the image (unsupported format?).")
        return None

    return scan_from_cv2_image(img, passphrase=passphrase, log_history=log_history)


def scan_multi_from_image(image_path: str) -> List[str]:
    """
    Decode ALL QR codes present in a single image.
    """
    if not os.path.exists(image_path):
        print(f"Error: file not found -> {image_path}")
        return []

    img = cv2.imread(image_path)
    if img is None:
        print("Error: could not read the image (unsupported format?).")
        return []

    detector = cv2.QRCodeDetector()
    try:
        retval, decoded_info, points, _ = detector.detectAndDecodeMulti(img)
        if retval:
            results = [d for d in decoded_info if d]
            for r in results:
                log_event(action="scan", content=r[:120], content_type=parse_payload_type(r))
            return results
    except AttributeError:
        pass

    single = scan_from_image(image_path)
    return [single] if single else []


def _update_detection(frame, frame_count, detect_every_n_frames, resize_scale,
                       detector, last_data, last_points):
    """
    Decide whether to run QR detection on this frame, and return the
    updated tracking state.
    """
    if frame_count % detect_every_n_frames != 0:
        return last_data, last_points, False

    small = cv2.resize(frame, None, fx=resize_scale, fy=resize_scale)
    data, points, _ = detector.detectAndDecode(small)

    if points is not None and data:
        new_points = points[0] / resize_scale
        is_new = (data != last_data)
        return data, new_points, is_new

    return None, None, False


def scan_from_webcam(camera_index: int = 0, detect_every_n_frames: int = 3,
                      resize_scale: float = 0.5, show_fps: bool = True):
    """
    Continuously scan for QR codes from a live webcam feed.
    Press 'q' to quit the scanner window.
    """
    cam = _ThreadedCamera(camera_index)
    if not cam.isOpened():
        print("Error: could not access the webcam.")
        return

    detector = cv2.QRCodeDetector()
    print("Scanning... press 'q' to quit.")

    last_data = None
    last_points = None
    frame_count = 0

    fps = 0.0
    fps_frame_count = 0
    fps_timer = time.time()

    while True:
        ret, frame = cam.read()
        if not ret or frame is None:
            break

        frame_count += 1
        last_data, last_points, is_new = _update_detection(
            frame, frame_count, detect_every_n_frames, resize_scale,
            detector, last_data, last_points
        )

        if is_new and last_data:
            display_text, was_enc = resolve_scanned_data(last_data)
            print(f"Decoded: {display_text}")
            if not display_text.startswith("["):
                log_event(action="scan", content=display_text[:120], content_type=parse_payload_type(display_text), encrypted=was_enc)

        if last_points is not None and last_data:
            pts = last_points.astype(int)
            for i in range(len(pts)):
                pt1 = tuple(pts[i])
                pt2 = tuple(pts[(i + 1) % len(pts)])
                cv2.line(frame, pt1, pt2, (0, 255, 0), 2)

            display_preview = last_data[:40] + ("..." if len(last_data) > 40 else "")
            cv2.putText(frame, display_preview, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (0, 255, 0), 2)

        fps_frame_count += 1
        elapsed = time.time() - fps_timer
        if elapsed >= 0.5:
            fps = fps_frame_count / elapsed
            fps_frame_count = 0
            fps_timer = time.time()
        if show_fps:
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, frame.shape[0] - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)

        cv2.imshow("QR Scanner - press 'q' to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()


def scan_from_input():
    """CLI wrapper: let the user choose image or webcam scanning."""
    print("\n--- QR Code Scanner ---")
    print("1. Scan from image file (single QR code)")
    print("2. Scan from image file (multiple QR codes)")
    print("3. Scan from webcam (optimized, live)")
    choice = input("Choose an option (1/2/3): ").strip()

    if choice == "1":
        path = input("Enter path to image file: ").strip()
        img = cv2.imread(path) if os.path.exists(path) else None
        raw = None
        if img is not None:
            raw, _, _ = cv2.QRCodeDetector().detectAndDecode(img)

        if raw and is_encrypted(raw):
            pw = getpass("This QR code is encrypted. Enter passphrase (hidden): ").strip()
            result = scan_from_image(path, passphrase=pw)
        else:
            result = scan_from_image(path)

        if result:
            print(f"Decoded data: {result}")
        else:
            print("No QR code detected in the image.")
    elif choice == "2":
        path = input("Enter path to image file: ").strip()
        results = scan_multi_from_image(path)
        if results:
            print(f"Decoded {len(results)} QR code(s):")
            for i, r in enumerate(results, start=1):
                print(f"  {i}. {r}")
        else:
            print("No QR codes detected in the image.")
    elif choice == "3":
        scan_from_webcam()
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    scan_from_input()
