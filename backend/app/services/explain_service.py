class ExplanationEngine:
    def get_explanation(self, threat_type: str, confidence: float, indicators: list):
        # AI Explanation logic (structured remediation)
        remediation = []
        explanation = f"Detected {threat_type} threat with {int(confidence*100)}% confidence based on analysis of content patterns."
        
        mitre_mapping = {
            "phishing": {"id": "T1566", "phase": "Initial Access", "steps": ["Delete email", "Report to security team", "Enable MFA"]},
            "malware": {"id": "T1105", "phase": "Ingress Tool Transfer", "steps": ["Isolation workstation", "Run AV scan", "Investigate file hash"]},
            "brute_force": {"id": "T1110", "phase": "Credential Access", "steps": ["Rotate passwords", "Block source IP", "Verify login history"]},
            "benign": {"id": None, "phase": "Safe", "steps": ["No action required"]}
        }
        
        mapping = mitre_mapping.get(threat_type.lower(), mitre_mapping["benign"])
        remediation = mapping["steps"]
        
        if indicators:
            explanation += f" Suspicious indicators found: {', '.join([i['term'] for i in indicators[:3]])}."
            
        return {
            "explanation": explanation,
            "remediation_steps": remediation,
            "mitre_id": mapping["id"],
            "mitre_phase": mapping["phase"]
        }

explanation_engine = ExplanationEngine()
