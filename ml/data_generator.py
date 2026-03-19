import os
import json
import time
import random
from typing import List, Dict
try:
    from openai import OpenAI
except ImportError:
    print("OpenAI not found. Using Mock Generator mode.")
    OpenAI = None

# Configuration
OUTPUT_FILE = "ml/synthetic_dataset.json"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

class CyberDataGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OpenAI and OPENAI_API_KEY else None
        self.categories = ["phishing", "malware", "brute_force", "ddos", "benign"]
        self.regions = ["global", "india"]

    def _get_prompt(self, category: str, region: str) -> str:
        return f"""
        You are a cybersecurity data generator. 
        Generate 10 realistic cybersecurity-related text samples for machine learning training.
        
        Category: {category}
        Region: {region} (If India, use local banking/UPI/Aadhaar/KYC context)
        
        Requirements:
        - Vary tone (SMS, Email, Log, Threat Report)
        - Be realistic and diverse
        - No repetition
        
        Return a valid JSON list of objects:
        [
          {{"text": "...", "label": "{category}", "region": "{region}", "source": "..."}}
        ]
        """

    def generate_batch(self, category: str, region: str) -> List[Dict]:
        if not self.client:
            return self._mock_batch(category, region)
            
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": self._get_prompt(category, region)}],
                response_format={"type": "json_object"} if category == "benign" else None # Using json mode if supported
            )
            content = response.choices[0].message.content
            # Basic parsing (LLMs sometimes wrap in ```json)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            data = json.loads(content)
            return data if isinstance(data, list) else data.get("samples", [])
        except Exception as e:
            print(f"Error generating {category}: {e}")
            return []

    def _mock_batch(self, category: str, region: str) -> List[Dict]:
        # Fallback for local testing without API
        mock_data = {
            "phishing": [
                {"text": "SBI Alert: Your account is blocked. Update KYC: http://sbi-verify.in", "label": "phishing", "region": "india", "source": "sms"},
                {"text": "UPI payment of Rs. 5000 is pending. Verify to receive: http://upi-link.com", "label": "phishing", "region": "india", "source": "sms"},
                {"text": "Login to your account immediately to prevent suspension: http://bank-secure.com", "label": "phishing", "region": "global", "source": "email"}
            ],
            "brute_force": [
                {"text": "Failed password for root from 192.168.1.100 port 22 ssh2", "label": "brute_force", "region": "global", "source": "logs"},
                {"text": "Multiple failed login attempts for admin detected in auth.log", "label": "brute_force", "region": "global", "source": "logs"}
            ],
            "malware": [
                {"text": "Detected suspicious encrypted payload in outbound traffic", "label": "malware", "region": "global", "source": "threat_report"},
                {"text": "Ransomware encryption activity identified in system logs", "label": "malware", "region": "global", "source": "logs"}
            ],
             "benign": [
                {"text": "User 'anand' logged in successfully from trusted IP", "label": "benign", "region": "global", "source": "logs"},
                {"text": "System update completed successfully. Restarting services...", "label": "benign", "region": "global", "source": "logs"}
            ]
        }
        return mock_data.get(category, [])

    def process_and_clean(self, raw_data: List[Dict]) -> List[Dict]:
        unique_texts = set()
        clean_data = []

        for item in raw_data:
            text = item.get("text", "").strip()
            if text and text not in unique_texts:
                # Feature Extraction
                lower_text = text.lower()
                item["features"] = {
                    "has_url": "http" in lower_text or "www." in lower_text,
                    "has_urgency": any(x in lower_text for x in ["urgent", "immediately", "verify", "blocked", "suspended"]),
                    "financial": any(x in lower_text for x in ["bank", "upi", "card", "account", "payment", "sbi", "hdfc"])
                }
                clean_data.append(item)
                unique_texts.add(text)
        
        return clean_data

def main():
    generator = CyberDataGenerator()
    full_dataset = []

    print("--- STARTING SYNTHETIC DATA PIPELINE ---")
    for category in generator.categories:
        for region in generator.regions:
            print(f"Generating: {category} | Region: {region}...")
            batch = generator.generate_batch(category, region)
            full_dataset.extend(batch)
            time.sleep(1) # Rate limit safety

    clean_dataset = generator.process_and_clean(full_dataset)
    
    # Save output
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(clean_dataset, f, indent=2)

    print(f"--- PIPELINE COMPLETE ---")
    print(f"Total samples generated & cleaned: {len(clean_dataset)}")
    print(f"Dataset saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
