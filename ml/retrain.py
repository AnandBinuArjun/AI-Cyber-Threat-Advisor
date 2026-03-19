import os
import joblib
import datetime
import pandas as pd
from typing import List, Dict
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_DIR = "backend/models"

def retrain_model(approved_samples: List[Dict], current_vectorizer):
    if not approved_samples:
        print("No approved samples for retraining.")
        return None, None

    print(f"--- [RETRAIN] Processing {len(approved_samples)} approved samples ---")
    
    # 1. Prepare data
    texts = [s["text"] for s in approved_samples]
    labels = [s["correct"] for s in approved_samples]
    
    # 2. Vectorize
    X = current_vectorizer.transform(texts)
    
    # 3. Fit (Incremental-style or refit on small batch)
    # Note: For real systems, we'd mix these with the original training set.
    # Here we refit a new model on the unique approved feedback.
    model = LogisticRegression(class_weight='balanced', max_iter=1000)
    model.fit(X, labels)
    
    # 4. Versioning
    version = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    model_name = f"model_{version}.pkl"
    model_path = os.path.join(MODEL_DIR, model_name)
    
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, model_path)
    print(f"--- [RETRAIN] New model version saved: {model_name} ---")
    
    return model, model_name

if __name__ == "__main__":
    import requests
    
    # 1. Fetch approved samples from Admin API
    try:
        response = requests.get("http://localhost:8000/api/admin/feedback")
        all_feedback = response.json()
        approved = [f for f in all_feedback if f["status"] == "approved"]
        
        if len(approved) >= 5: # Threshold for batch retraining
             # Load current vectorizer to ensure feature consistency
             vec_path = "backend/models/vectorizer.pkl"
             if os.path.exists(vec_path):
                 vectorizer = joblib.load(vec_path)
                 retrain_model(approved, vectorizer)
             else:
                 print("Global vectorizer missing. Retraining aborted.")
        else:
            print(f"Threshold not met ({len(approved)}/5). Skipping retrain cycle.")
            
    except Exception as e:
        print(f"Retraining cycle failed: {e}")
