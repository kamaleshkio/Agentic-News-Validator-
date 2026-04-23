from .claim_extractor import ClaimExtractor
from .mcp_tools import PerplexityTool, BraveTool, FactCheckTool
from .evidence_aggregator import EvidenceAggregator
from .reasoning_engine import ReasoningEngine
from .decision_engine import DecisionEngine
import os
import logging

# New Image Pipeline imports
from image_pipeline import preprocess_image, OCRProcessor, GoogleLensSearch

logger = logging.getLogger(__name__)

class NewsVerificationAgent:
    def __init__(self):
        self.extractor = ClaimExtractor()
        self.perplexity = PerplexityTool()
        self.brave = BraveTool()
        self.factcheck = FactCheckTool()
        self.aggregator = EvidenceAggregator()
        self.reasoner = ReasoningEngine()
        self.decider = DecisionEngine()
        
        # Image Pipeline Components
        self.ocr_processor = OCRProcessor()
        self.lens_searcher = GoogleLensSearch(headless=True)

    def verify(self, text: str = None, image_path: str = None):
        """
        Full orchestration of the multimodal news verification process.
        """
        image_context = {}
        ocr_results = None
        lens_results = None
        
        # 1. Process Image if present
        if image_path and os.path.exists(image_path):
            logger.info(f"Processing image: {image_path}")
            
            # Preprocess
            preprocessed_path = f"preprocessed_{os.path.basename(image_path)}"
            preprocess_image(image_path, preprocessed_path)
            
            # OCR
            ocr_results = self.ocr_processor.extract_text(preprocessed_path)
            
            # Lens Reverse Search
            lens_results = self.lens_searcher.reverse_search(image_path)
            
            image_context = {
                "ocr": ocr_results,
                "lens": lens_results
            }
            
            # Cleanup preprocessed image
            if os.path.exists(preprocessed_path):
                os.remove(preprocessed_path)

        # 2. Extract Claims (from user text or OCR text)
        search_query = text if text else ""
        if not search_query and ocr_results:
            search_query = ocr_results.get("ocr_text", "")
            
        if not search_query:
            return {"error": "No text or image content provided for verification."}

        claims = self.extractor.extract_claims(search_query)
        primary_claim = claims[0] if claims else search_query[:200]

        # 3. Sequential Tool Calls (Existing MCP-like flow)
        p_res = self.perplexity.run(primary_claim)
        b_res = self.brave.run(primary_claim)
        f_res = self.factcheck.run(primary_claim)

        # 4. Aggregate Evidence (Include image context)
        aggregated = self.aggregator.aggregate(primary_claim, p_res, b_res, f_res)
        aggregated["image_context"] = image_context

        # 5. Perform Reasoning (Updated to handle image context)
        reasoned = self.reasoner.reason(aggregated)

        # 6. Apply Override Logic
        final_verdict = self.decider.evaluate(reasoned, aggregated)

        # 7. Construct Result
        result = {
            "verdict": final_verdict.get("verdict", "Uncertain"),
            "confidence": final_verdict.get("confidence", 0),
            "claims": claims if claims else [primary_claim],
            "evidence": [
                {"tool": "Synthesized Context", "content": p_res},
                {"tool": "Web Search Analysis", "content": b_res},
                {"tool": "Verified News Sources", "content": f_res}
            ],
            "image_evidence": image_context,
            "explanation": final_verdict.get("explanation", "No explanation generated."),
            "synthesized_evidence": final_verdict.get("synthesized_evidence", "No evidence summary available."),
            "key_insights": final_verdict.get("key_insights", []),
            "sources": final_verdict.get("sources", [])
        }
        
        return result

if __name__ == "__main__":
    agent = NewsVerificationAgent()
    # Test with text
    # result = agent.verify(text="Breaking: A new study claims that drinking coffee makes you immortal.")
    # print(result)

