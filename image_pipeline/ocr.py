import easyocr
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCRProcessor:
    def __init__(self, languages=['en']):
        """
        Initialize EasyOCR reader. 
        Note: Downloads models on first run (~100MB).
        """
        try:
            # On Windows, tqdm (used by easyocr) can cause charmap encoding errors 
            # when printing progress bars. We try to mitigate this.
            import sys
            import io
            
            # Temporary redirect of stdout to avoid charmap errors during model download
            original_stdout = sys.stdout
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
            
            try:
                self.reader = easyocr.Reader(languages, gpu=False) # Default to CPU
                logger.info("EasyOCR initialized successfully.")
            finally:
                sys.stdout = original_stdout
                
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {str(e)}")
            self.reader = None

    def extract_text(self, image_path: str):
        """
        Extract text from image.
        Returns:
            dict: { "ocr_text": "...", "quality": "high | low" }
        """
        if not self.reader:
            return {"ocr_text": "", "quality": "low", "error": "OCR Not Initialized"}

        try:
            if not os.path.exists(image_path):
                return {"ocr_text": "", "quality": "low", "error": "File Not Found"}

            # readtext returns a list of tuples: (bbox, text, confidence)
            results = self.reader.readtext(image_path)
            
            full_text = " ".join([res[1] for res in results])
            
            # Simple quality heuristic based on confidence
            avg_conf = sum([res[2] for res in results]) / len(results) if results else 0
            quality = "high" if avg_conf > 0.6 else "low"

            logger.info(f"OCR extracted {len(full_text)} characters. Quality: {quality}")
            
            return {
                "ocr_text": full_text.strip(),
                "quality": quality,
                "confidence": round(avg_conf, 2)
            }

        except Exception as e:
            logger.error(f"OCR Error: {str(e)}")
            return {"ocr_text": "", "quality": "low", "error": str(e)}

if __name__ == "__main__":
    # Test stub
    processor = OCRProcessor()
    test_img = "test.jpg"
    if os.path.exists(test_img):
        print(processor.extract_text(test_img))
