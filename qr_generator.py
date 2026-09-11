"""
QR Code Generator Module

Provides functionality to generate QR codes with customizable parameters
using the `qrcode` library and PIL/OpenCV image processing.
"""

from typing import Optional, Union
import numpy as np
import qrcode
from qrcode.constants import (
    ERROR_CORRECT_L,
    ERROR_CORRECT_M,
    ERROR_CORRECT_Q,
    ERROR_CORRECT_H,
)
from PIL import Image

ERROR_CORRECTION_MAP = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}


class QRCodeGenerator:
    """Class to handle QR code generation."""

    def __init__(
        self,
        error_correction: str = "H",
        box_size: int = 10,
        border: int = 4,
    ):
        """
        Initialize generator with configuration parameters.

        :param error_correction: Error correction level ('L', 'M', 'Q', 'H')
        :param box_size: Size of each box in pixels
        :param border: Thickness of border in boxes
        """
        ec_level = ERROR_CORRECTION_MAP.get(error_correction.upper(), ERROR_CORRECT_H)
        self.qr = qrcode.QRCode(
            version=1,
            error_correction=ec_level,
            box_size=box_size,
            border=border,
        )

    def generate(
        self,
        data: str,
        output_path: Optional[str] = None,
        fill_color: str = "black",
        back_color: str = "white",
    ) -> Image.Image:
        """
        Generate a QR code image for given data.

        :param data: The string/URL data to encode.
        :param output_path: Optional file path to save image (e.g. 'output.png').
        :param fill_color: Foreground color of QR code blocks.
        :param back_color: Background color.
        :return: PIL Image object.
        """
        self.qr.clear()
        self.qr.add_data(data)
        self.qr.make(fit=True)

        img = self.qr.make_image(fill_color=fill_color, back_color=back_color)
        pil_img = img.convert("RGB")

        if output_path:
            pil_img.save(output_path)

        return pil_img

    @staticmethod
    def pil_to_cv2(pil_img: Image.Image) -> np.ndarray:
        """
        Convert a PIL Image to OpenCV format (BGR numpy array).

        :param pil_img: PIL Image object.
        :return: Numpy array in BGR format.
        """
        open_cv_image = np.array(pil_img)
        # Convert RGB to BGR
        return open_cv_image[:, :, ::-1].copy()


def generate_qr_code(
    data: str,
    output_path: Optional[str] = None,
    error_correction: str = "H",
    box_size: int = 10,
    border: int = 4,
    fill_color: str = "black",
    back_color: str = "white",
) -> Image.Image:
    """
    Convenience function to generate a QR code.

    :param data: String data to encode.
    :param output_path: Optional file path to save the generated image.
    :param error_correction: Error correction level ('L', 'M', 'Q', 'H').
    :param box_size: Pixel size of each QR box.
    :param border: Border box thickness.
    :param fill_color: QR code foreground color.
    :param back_color: Background color.
    :return: PIL Image object.
    """
    generator = QRCodeGenerator(
        error_correction=error_correction,
        box_size=box_size,
        border=border,
    )
    return generator.generate(
        data=data,
        output_path=output_path,
        fill_color=fill_color,
        back_color=back_color,
    )
