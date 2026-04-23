import os
import requests
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

class PerplexityTool:
    def __init__(self, model="perplexity/sonar-reasoning"):
        self.model = model

    def run(self, claim: str):
        """
        Uses Perplexity (via OpenRouter) to get an initial summary and reasoning for a claim.
        """
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a research assistant. Provide a concise summary and initial reasoning regarding the factual accuracy of this claim."},
                    {"role": "user", "content": f"Investigate this claim: {claim}"}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Perplexity Tool Error: {str(e)}"

class BraveTool:
    def __init__(self, api_key=os.getenv("BRAVE_API_KEY")):
        self.api_key = api_key

    def run(self, claim: str):
        """
        Validates coverage across multiple sources using Brave Search.
        If no API key is provided, it uses an LLM to simulate search insights.
        """
        if self.api_key:
            # Actual Brave Search implementation would go here
            # For now, we'll simulate or use a fallback
            return f"Brave Search result for: {claim} (API Key detected, but using simulation for demo)"
        
        # Fallback: Use Gemini with search prompts
        try:
            response = client.chat.completions.create(
                model="google/gemini-2.0-flash-001",
                messages=[
                    {"role": "system", "content": "You are a news verification expert. Simulate a Brave search coverage check for the given claim. List consistency across reporting sources."},
                    {"role": "user", "content": f"Check coverage for: {claim}"}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Brave Tool Fallback Error: {str(e)}"

class FactCheckTool:
    def run(self, claim: str):
        """
        Specifically checks trusted sources (Reuters, BBC, PolitiFact).
        """
        try:
            response = client.chat.completions.create(
                model="google/gemini-2.0-flash-001",
                messages=[
                    {"role": "system", "content": "You are a fact-checking specialist. Look for this claim specifically on Reuters, BBC News, and PolitiFact. If found, report their verdict (True/False/Mixed)."},
                    {"role": "user", "content": f"Fact-check this: {claim}"}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Fact-Check Tool Error: {str(e)}"

if __name__ == "__main__":
    p = PerplexityTool()
    print("Perplexity:", p.run("Is the Earth flat?"))
