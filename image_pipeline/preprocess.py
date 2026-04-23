import cv2
import numpy as np
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def preprocess_image(image_path: str, output_path: str = None):
    """
    Apply preprocessing to improve OCR accuracy.
    1. Grayscale
    2. Noise Reduction
    3. Thresholding
    """
    try:
        if not os.path.exists(image_path):
            logger.error(f"Image not found: {image_path}")
            return None

        # Load image
        img = cv2.imread(image_path)
        if img is None:
            logger.error(f"Failed to load image: {image_path}")
            return None

        # 1. Grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 2. Noise Reduction (Denoising)
        # Using fastNlMeansDenoising instead of simple blur for better edges
        denoised = cv2.fastNlMeansDenoising(gray, h=10)

        # 3. Thresholding (Binarization)
        # Using Otsu's thresholding which is good for text on clean-ish backgrounds
        _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        if output_path:
            cv2.imwrite(output_path, thresh)
            logger.info(f"Preprocessed image saved to: {output_path}")
            return output_path
        
        return thresh

    except Exception as e:
        logger.error(f"Error during preprocessing: {str(e)}")
        return None

if __name__ == "__main__":
    # Test stub
    test_img = "test.jpg"
    if os.path.exists(test_img):
        preprocess_image(test_img, "preprocessed_test.jpg")
