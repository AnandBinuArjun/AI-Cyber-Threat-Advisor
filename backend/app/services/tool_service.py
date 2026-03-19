import re
from typing import List, Dict, Any

class SecurityToolService:
    def analyze_url(self, text: str) -> List[Dict[str, Any]]:
        # Regex to find all URLs
        urls = re.findall(r'(https?://[^\s<>"]+|www\.[^\s<>"]+)', text)
        results = []
        
        for url in urls:
            score = 0
            indicators = []
            
            # Heuristic signals
            if "@" in url:
                score += 35
                indicators.append("User-info @ symbol (often used for spoofing)")
            if len(url) > 80:
                score += 20
                indicators.append("Extremely long URL (Potential redirection obfuscation)")
            if any(x in url.lower() for x in ["login", "verify", "secure", "signin", "account", "update"]):
                score += 25
                indicators.append("High-intent keywords detected (Impersonation risk)")
            if url.count(".") > 4:
                score += 15
                indicators.append("Excessive subdomains")
            if "-" in url and "com" not in url.split("-")[-1]:
                score += 10
                indicators.append("Dashed domain pattern")

            risk = "LOW"
            if score > 60: risk = "CRITICAL"
            elif score > 40: risk = "HIGH"
            elif score > 20: risk = "MEDIUM"

            results.append({
                "url": url,
                "risk": risk,
                "score": score,
                "indicators": indicators
            })
        return results

    def analyze_logs(self, text: str) -> List[str]:
        findings = []
        text_lower = text.lower()
        
        # Pattern matching for common log anomalies
        patterns = {
            r"failed login": "Multiple failed authentication attempts detected (Brute force signal)",
            r"unauthorized": "Unauthorized access attempt flagged in logs",
            r"sql syntax error": "SQL Syntax Error (potential SQL Injection attempt)",
            r"admin": "Suspicious activity on administrative account",
            r"root": "Attempted privilege escalation detected",
            r"error 500": "Critical server-side fault (potential Dos/Crash)",
            r"refused": "Connection refused by target firewall"
        }
        
        for p, msg in patterns.items():
            if re.search(p, text_lower):
                findings.append(msg)
                
        return findings

tool_service = SecurityToolService()
