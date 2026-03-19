import os
import joblib
import numpy as np
import re
import glob
from typing import Dict, Any, List

BASE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_PATH, "models", "model.pkl")
VECTORIZER_PATH = os.path.join(BASE_PATH, "models", "vectorizer.pkl")

class MLService:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self._load_model()

    def _load_model(self):
        try:
             # Find latest versioned model: model_*.pkl
             versions = sorted(glob.glob(os.path.join(os.path.dirname(MODEL_PATH), "model_*.pkl")), reverse=True)
             
             if versions:
                 latest_model_path = versions[0]
                 self.model = joblib.load(latest_model_path)
                 self.vectorizer = joblib.load(VECTORIZER_PATH)
                 print(f"--- [ML ENGINE] Loaded Latest Version: {os.path.basename(latest_model_path)} (Global+India) ---")
             elif os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
                 self.model = joblib.load(MODEL_PATH)
                 self.vectorizer = joblib.load(VECTORIZER_PATH)
                 print(f"--- [ML ENGINE] Loaded Baseline model from {MODEL_PATH} ---")
             else:
                 print("--- [ML ENGINE] Model artifacts missing. Using heuristic mode. ---")
        except Exception as e:
            print(f"--- [ML ENGINE] Error loading model: {e} ---")

    def predict(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        
        # 1. Heuristic Overrides (Safety first for obvious threats)
        if "kyc" in text_lower and ("update" in text_lower or "sbi" in text_lower):
             return self._format_result("phishing", 0.98, "CRITICAL", "india", "T1566.002", "Initial Access")

        # 2. Neural Prediction (Using our trained model)
        if self.model and self.vectorizer:
            try:
                X = self.vectorizer.transform([text_lower])
                probs = self.model.predict_proba(X)[0]
                idx = np.argmax(probs)
                label = self.model.classes_[idx]
                confidence = float(probs[idx])
                
                # Dynamic Risk Mapping
                risk_level = "LOW"
                if confidence > 0.8: risk_level = "CRITICAL" if label != "benign" else "LOW"
                elif confidence > 0.6: risk_level = "HIGH"
                elif confidence > 0.4: risk_level = "MEDIUM"
                
                # Region detection (Regex-based enrichment)
                region = "india" if any(x in text_lower for x in ["upi", "aadhaar", "kyc", "paytm", "gpay", "phonepe", "icici", "sbi"]) else "global"
                
                # MITRE Mapping
                mitre_map = {
                    "phishing": ("T1566", "Phishing / Initial Access"),
                    "brute_force": ("T1110", "Brute Force / Credential Access"),
                    "malware": ("T1587", "Develop Capabilities / Resource Development"),
                    "ddos": ("T1498", "Network Denial of Service / Impact"),
                    "intrusion": ("T1071", "Application Layer Protocol / Command & Control"),
                    "benign": ("-", "System Normal")
                }
                mitre_id, phase = mitre_map.get(label, ("T0000", "Unknown"))

                return self._format_result(label, confidence, risk_level, region, mitre_id, phase)
            except Exception as e:
                print(f"Prediction Error: {e}")
        
        # 3. Fallback (If all else fails)
        return self._format_result("unknown", 0.0, "LOW", "global", "N/A", "Awaiting Data")

    def _format_result(self, label, conf, risk, region, mitre_id, phase):
        return {
            "threat_type": label,
            "confidence": conf,
            "risk_level": risk,
            "risk_score": int(conf * 100),
            "region": region,
            "mitre_attack_id": mitre_id,
            "mitre_attack_phase": phase
        }

ml_service = MLService()
