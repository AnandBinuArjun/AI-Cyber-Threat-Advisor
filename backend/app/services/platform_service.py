from ..models.schemas import CodeVulnerability, QuizItem
import re

class PlatformEngine:
    def get_tutor_response(self, topic: str):
        # Basic tutor module
        content = f"### Cybersecurity Tutorial: {topic.title()}\n\n"
        if "sql injection" in topic.lower():
            return {
                "explanation": content + "SQL Injection is a vulnerability where an attacker manipulates database queries. This occurs when user input is concatenated directly into strings without sanitization.",
                "remediation": ["Use Parameterized Queries", "Sanitize all Inputs", "Implement Least Privilege"],
                "quiz": [QuizItem(
                    question="Which of these is the most effective defense against SQLi?",
                    options=["Blacklisting words", "Parameterized Queries", "HTTPS only", "Strong Passwords"],
                    correct_idx=1,
                    explanation="Parameterized queries (Prepared Statements) separate the query structure from the data, making injection impossible."
                )]
            }
        elif "phishing" in topic.lower():
            return {
                "explanation": content + "Phishing is a social engineering attack used to steal user data or login credentials via deceptive messages.",
                "remediation": ["Check sender headers", "Hover over links", "Verify via official channels"],
                "quiz": [QuizItem(
                    question="A company calls you asking to 'verify your PIN' over the phone. Is this phishing?",
                    options=["Yes, banks NEVER ask for PINs", "No, if they sound professional", "Only if they sound angry"],
                    correct_idx=0,
                    explanation="Legitimate institutions will never ask for sensitive credentials like PINs or passwords over phone or email."
                )]
            }
        return {"explanation": "I can teach you about Phishing, SQL Injection, DDoS, and MFA. Which would you like to start with?"}

    def get_simulation_mode(self, attack_type: str):
        # Simulation scenario engine
        scenarios = {
            "phishing": {
                "steps": [
                    "Step 1: Reconnaissance (Finding target email)",
                    "Step 2: Weaponization (Creating deceptive 'Secure Login' page)",
                    "Step 3: Delivery (Sending email with bit.ly link)",
                    "Step 4: Exploitation (User clicks and enters credentials)"
                ],
                "explanation": "Simulating a spear phishing campaign. Watch how the indicators (URL mismatch, urgency) are used to manipulate the target."
            },
            "malware": {
                "steps": ["Step 1: Phishing lure with .zip attachment", "Step 2: Dropper execution", "Step 3: Command & Control (C2) beaconing", "Step 4: Exfiltration"],
                "explanation": "Malware lifecycle simulation according to the Cyber Kill Chain."
            }
        }
        return scenarios.get(attack_type.lower(), {"steps": ["Enter 'Simulate Phishing' or 'Simulate Malware' to start."], "explanation": "Cyber Attack Simulator Ready."})

    def analyze_code(self, code: str):
        # Pseudo-static analysis engine
        vulns = []
        if "SELECT" in code and "+" in code and "WHERE" in code:
            vulns.append(CodeVulnerability(
                title="SQL Injection Detected",
                description="Found unparameterized SQL query with string concatenation. An attacker could bypass authentication or dump database rows.",
                vulnerable_code=code,
                secure_code="cursor.execute('SELECT * FROM users WHERE id = %s', (user_input,))",
                risk_level="CRITICAL"
            ))
        
        if "eval(" in code:
            vulns.append(CodeVulnerability(
                title="Remote Code Execution (RCE)",
                description="Use of dangerous function 'eval()' detected. This can allow execution of arbitrary system commands.",
                vulnerable_code=code,
                secure_code="Use json.loads() or safer alternatives.",
                risk_level="CRITICAL"
            ))
            
        return vulns

platform_engine = PlatformEngine()
