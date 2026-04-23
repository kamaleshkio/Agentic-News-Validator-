import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/ai/v1", # Error in previous path, should be v1
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Fix: OpenRouter base URL is https://openrouter.ai/api/v1
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

class ReasoningEngine:
    def __init__(self, model="google/gemini-2.0-flash-001"):
        self.model = model

    def reason(self, aggregated_data: dict):
        """
        Performs detailed reasoning based on aggregated tool evidence and image context.
        """
        claim = aggregated_data.get("claim")
        evidence = aggregated_data.get("evidence", {})
        image_context = aggregated_data.get("image_context", {})
        
        ocr_text = image_context.get("ocr", {}).get("ocr_text", "N/A")
        lens_results = image_context.get("lens", {})
        lens_titles = ", ".join(lens_results.get("titles", [])) if "titles" in lens_results else "N/A"

        prompt = f"""
        Analyze the following claim and associated MULTIMODAL evidence to provide a verdict.
        
        STRICT RULES:
        1. YOU ARE NOT ALLOWED TO SEE THE IMAGE. All visual information is provided as OCR and Reverse Search metadata.
        2. DO NOT mention tool names like "Brave", "Perplexity", "Google Lens", or "Reverse Search" in your explanation or synthesized evidence.
        3. DO NOT use phrases like "According to the search results" or "Based on the tool outputs". 
        4. Focus exclusively on the facts, sources, and logical contradictions found in the evidence.

        CLAIM: 
        {claim}

        --- MULTIMODAL IMAGE CONTEXT ---
        1. OCR TEXT (Text found within the image):
        {ocr_text}

        2. REVERSE SEARCH METADATA:
        Titles found: {lens_titles}
        Links/Sources: {", ".join(lens_results.get("links", [])) if "links" in lens_results else "N/A"}

        --- TEXTUAL EVIDENCE ---
        1. Summary & Initial Reasoning:
        {evidence.get('perplexity')}

        2. Coverage Analysis:
        {evidence.get('brave_coverage')}

        3. Fact-Check Source Verification:
        {evidence.get('fact_check_sources')}

        --- TASKS ---
        1. Compare IMAGE CONTEXT vs the CLAIM/TEXT.
        2. Identify if the image is being MISUSED (e.g., an old image used for a new claim, or context mismatch).
        3. Determine the final verdict (Real | Fake | Uncertain).
        4. Provide a detailed explanation focusing on WHY the image + text combination is valid or invalid.
        5. Extraction 3-5 Key Insights.

        OUTPUT FORMAT (JSON):
        {{
            "verdict": "Real | Fake | Uncertain",
            "confidence": 0-100,
            "synthesized_evidence": "Conclusion summary highlighting multimodal contradictions or support.",
            "explanation": "2-3 paragraphs explaining the decision logic.",
            "key_insights": ["Insight 1", "Insight 2", "Insight 3"],
            "sources": ["list of sources found"]
        }}
        """


        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional news analyst and fact-checker. You MUST provide structured reasoning based ON THE PROVIDED EVIDENCE ONLY."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
             # Handle potential markdown wrapping
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            
            return json.loads(content)
        except Exception as e:
            return {
                "verdict": "Uncertain",
                "confidence": 0,
                "explanation": f"Reasoning Engine Error: {str(e)}",
                "sources": []
            }

if __name__ == "__main__":
    re = ReasoningEngine()
    test_data = {
        "claim": "The moon is made of blue cheese.",
        "evidence": {
            "perplexity": "Scientific data shows the moon is made of rock.",
            "brave_coverage": "No reliable news sources support this claim.",
            "fact_check_sources": "PolitiFact: False. BBC: This is a myth."
        }
    }
    print(re.reason(test_data))
