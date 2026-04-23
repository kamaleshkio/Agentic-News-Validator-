import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

class ClaimExtractor:
    def __init__(self, model="google/gemini-2.0-flash-001"):
        self.model = model

    def extract_claims(self, text: str):
        """
        Extracts verifiable claims from the given text.
        """
        prompt = f"""
        Extract the primary verifiable claims from the following news text. 
        Focus on factual statements that can be cross-verified. 
        Return the result as a JSON list of strings.

        Text:
        {text}

        Output Format:
        ["claim 1", "claim 2", ...]
        """

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a factual claim extractor."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            # Handle potential markdown wrapping or direct JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            
            data = json.loads(content)
            if isinstance(data, dict) and "claims" in data:
                return data["claims"]
            elif isinstance(data, list):
                return data
            return [data] if isinstance(data, str) else []
        except Exception as e:
            print(f"Error extracting claims: {e}")
            return [text[:200]] # Fallback to a snippet of the text

if __name__ == "__main__":
    extractor = ClaimExtractor()
    test_text = "Scientists have discovered a new planet made entirely of diamond orbiting a nearby star."
    print(extractor.extract_claims(test_text))
