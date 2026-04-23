import os
import logging
import time
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import shutil
from app.agent import NewsVerificationAgent
from dotenv import load_dotenv

load_dotenv()

# Logging Configuration
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("NewsValidator")

app = FastAPI(title="Agentic News Validator API")

# CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class VerificationResult(BaseModel):
    verdict: str
    confidence: int
    claims: List[str]
    evidence: List[Dict[str, Any]]
    image_evidence: Optional[Dict[str, Any]] = None
    explanation: str
    synthesized_evidence: str
    key_insights: List[str]
    sources: List[str]

# Initialize Agent Lazily
_agent = None

def get_agent():
    global _agent
    if _agent is None:
        logger.info("Initializing NewsVerificationAgent (this may take a moment for first-run model downloads)...")
        _agent = NewsVerificationAgent()
    return _agent

# Create temp directory for uploads
TEMP_DIR = "temp_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)

@app.post("/verify-news", response_model=VerificationResult)
async def verify_news(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    start_time = time.time()
    temp_file_path = None

    try:
        if not text and not image:
            raise HTTPException(status_code=400, detail="Either text or image must be provided.")

        if image:
            logger.info(f"Received image: {image.filename}")
            temp_file_path = os.path.join(TEMP_DIR, image.filename)
            with open(temp_file_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
        
        logger.info(f"Processing verification request. Text: {text[:50] if text else 'None'}, Image: {image.filename if image else 'None'}")
        
        # Process verification with lazy agent
        result = get_agent().verify(text=text, image_path=temp_file_path)
        
        duration = time.time() - start_time
        logger.info(f"Verification completed in {duration:.2f}s")
        
        return result

    except Exception as e:
        logger.error(f"Error during verification: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup temp file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                # Give a small delay to ensure file handle is released
                os.remove(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file {temp_file_path}: {e}")


# Serve Frontend
# Make sure the 'frontend' directory exists
frontend_path = os.path.join(os.getcwd(), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
else:
    logger.warning("Frontend directory not found. Static files will not be served.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
