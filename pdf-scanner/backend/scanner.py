
import cv2
from PIL import Image
import os


def enhance_document(image_path):

    # 1. Read the uploaded image
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Unable to read document image.")

    # 2. Convert image to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # 3. Remove image noise
    denoised = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    # 4. Improve document contrast
    enhanced = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        21,
        10
    )

    return enhanced


def create_pdf(image_path, output_path):

    # Process the image
    processed_image = enhance_document(image_path)

    # Convert OpenCV image into PIL format
    pdf_image = Image.fromarray(processed_image)

    # Convert image into PDF
    pdf_image.save(
        output_path,
        "PDF",
        resolution=150
    )

    return output_path
