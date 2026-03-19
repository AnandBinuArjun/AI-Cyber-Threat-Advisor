import json
import os
import time
from typing import List, Dict, Any

class AdaptiveService:
    def __init__(self, feedback_path="backend/data/user_feedback.json"):
        self.feedback_path = feedback_path
        self._ensure_storage()
        self.feedback_cache: List[Dict] = self._load_feedback()

    def _ensure_storage(self):
        os.makedirs(os.path.dirname(self.feedback_path), exist_ok=True)
        if not os.path.exists(self.feedback_path):
            with open(self.feedback_path, 'w') as f:
                json.dump([], f)

    def _load_feedback(self) -> List[Dict]:
        try:
            with open(self.feedback_path, 'r') as f:
                return json.load(f)
        except Exception:
            return []

    def _save_feedback(self):
        try:
            with open(self.feedback_path, 'w') as f:
                json.dump(self.feedback_cache, f, indent=2)
        except Exception as e:
            print(f"Error saving feedback: {e}")

    def add_feedback(self, text: str, predicted: str, correct: str, confidence: float):
        entry = {
            "id": int(time.time() * 1000),
            "timestamp": time.time(),
            "text": text,
            "predicted": predicted,
            "correct": correct,
            "confidence": confidence,
            "status": "pending" # pending, approved, rejected
        }
        self.feedback_cache.append(entry)
        self._save_feedback()
        print(f"--- [ADAPTIVE] Feedback captured: {predicted} -> {correct} (Pending Review) ---")

    def approve_feedback(self, feedback_id: int):
        for entry in self.feedback_cache:
            if entry["id"] == feedback_id:
                entry["status"] = "approved"
                self._save_feedback()
                return True
        return False

    def reject_feedback(self, feedback_id: int):
        for entry in self.feedback_cache:
            if entry["id"] == feedback_id:
                entry["status"] = "rejected"
                self._save_feedback()
                return True
        return False

    def get_feedback_for_admin(self) -> List[Dict]:
        return self.feedback_cache

    def get_training_samples(self) -> List[Dict]:
        # Only return approved samples for retraining
        return [f for f in self.feedback_cache if f["status"] == "approved"]

adaptive_service = AdaptiveService()
