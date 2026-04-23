import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent import NewsVerificationAgent

def test_truth():
    print("Testing Real News Claim...")
    agent = NewsVerificationAgent()
    claim = "NASA's James Webb Space Telescope has captured stunning images of the Pillars of Creation."
    result = agent.verify(claim)
    print(f"Verdict: {result['verdict']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Explanation: {result['explanation'][:200]}...")

def test_fake():
    print("\nTesting Fake News Claim...")
    agent = NewsVerificationAgent()
    claim = "Scientists have confirmed that the Moon is actually made of Swiss cheese."
    result = agent.verify(claim)
    print(f"Verdict: {result['verdict']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Explanation: {result['explanation'][:200]}...")

if __name__ == "__main__":
    try:
        test_truth()
        test_fake()
    except Exception as e:
        print(f"Test Failed: {e}")
