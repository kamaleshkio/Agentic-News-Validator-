from typing import List, Dict

class EvidenceAggregator:
    def aggregate(self, claim: str, perplexity_res: str, brave_res: str, factcheck_res: str) -> Dict:
        """
        Aggregates evidence into a structured format for the reasoning engine.
        """
        return {
            "claim": claim,
            "evidence": {
                "perplexity": perplexity_res,
                "brave_coverage": brave_res,
                "fact_check_sources": factcheck_res
            }
        }

    def aggregate_multi(self, data_list: List[Dict]) -> List[Dict]:
        """
        Optional: handle multiple claims if needed.
        """
        return data_list
