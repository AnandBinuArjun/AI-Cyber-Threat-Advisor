class RiskService:
    def calculate_risk(self, threat_type: str, confidence: float, content_features: dict):
        # Hybrid risk engine
        score = confidence * 100
        
        # Rule-based heuristics
        bonus = 0
        if "benign" in threat_type:
            score = 100 - score
        else:
            if "phishing" in threat_type:
                bonus += 15
            elif "malware" in threat_type:
                bonus += 25
            elif "brute_force" in threat_type:
                bonus += 20
        
        final_score = min(max(int(score + bonus), 0), 100)
        
        if final_score > 80:
            return "CRITICAL", final_score
        elif final_score > 60:
            return "HIGH", final_score
        elif final_score > 40:
            return "MEDIUM", final_score
        else:
            return "LOW", final_score

risk_service = RiskService()
