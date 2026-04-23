from typing import Dict

class DecisionEngine:
    def evaluate(self, reasoned_output: Dict, aggregated_evidence: Dict) -> Dict:
        """
        Applies hard logic rules and overrides to the reasoned output.
        """
        # Rule 1: Fact-check override
        # If the reasoning engine or evidence aggregator detected a definitive 'False' from fact-checkers
        fact_check_data = str(aggregated_evidence.get('evidence', {}).get('fact_check_sources', '')).lower()
        
        # Look for definitive markers of fake news in trusted sources
        fake_markers = ["false", "debunked", "misleading", "incorrect", "hoax"]
        is_fact_check_fail = any(marker in fact_check_data for marker in fake_markers)
        
        if is_fact_check_fail and reasoned_output.get("verdict") != "Fake":
            reasoned_output["verdict"] = "Fake"
            reasoned_output["explanation"] = "[System Alert: Verified records explicitly contradict this claim] " + reasoned_output.get("explanation", "")
            reasoned_output["confidence"] = 100 # High confidence if fact-checkers debunked it
            
        return reasoned_output
