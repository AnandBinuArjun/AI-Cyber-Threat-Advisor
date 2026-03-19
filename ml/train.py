import pandas as pd
import json
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import numpy as np

# Configuration
DATASET_FILE = "ml/synthetic_dataset.json"
MODEL_PATH = "backend/models/model.pkl"
VECTORIZER_PATH = "backend/models/vectorizer.pkl"

def load_data():
    try:
        with open(DATASET_FILE, "r") as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        
        # Flatten features if needed
        if "features" in df.columns:
            features_df = pd.json_normalize(df["features"])
            df = pd.concat([df.drop("features", axis=1), features_df], axis=1)
            
        print(f"Loaded {len(df)} samples from {DATASET_FILE}")
        return df
    except Exception as e:
        print(f"Error loading data: {e}. Check if you ran data_generator.py first.")
        return None

def train_model():
    df = load_data()
    if df is None or df.empty: return

    # 1. Text Vectorization (The Core Sentiment)
    df["processed_text"] = df["text"].str.lower()
    
    # 2. Split Data
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        df["processed_text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
    )

    # 3. Fit Vectorizer
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=2500)
    X_train_vec = vectorizer.fit_transform(X_train_text)
    X_test_vec = vectorizer.transform(X_test_text)

    # 4. Train Model
    model = LogisticRegression(class_weight="balanced", max_iter=1000)
    model.fit(X_train_vec, y_train)

    # 5. Evaluate
    y_pred = model.predict(X_test_vec)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # 6. SHAP-Style Feature Importance (Extracting Top Words per class)
    print("\nTop Contributing Keywords (Model Interpretability):")
    feature_names = vectorizer.get_feature_names_out()
    for i, class_label in enumerate(model.classes_):
        top10 = np.argsort(model.coef_[i])[-10:]
        print(f"  [{class_label.upper()}]: {', '.join(feature_names[j] for j in top10)}")

    # 7. Save Artifacts
    import os
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"\nModel and Vectorizer exported to {os.path.dirname(MODEL_PATH)}")

if __name__ == "__main__":
    train_model()
