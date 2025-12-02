import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
from pathlib import Path

class EmailPhishingClassifier:
    def __init__(self, model_path='models/email_phishing_model.pkl'):
        self.model_path = Path(model_path)
        self.model = None
        self.vectorizer = None
    
    def train_model(self, email_texts, labels):
        """Train the email phishing classifier"""
        print("📧 Training Email phishing classifier...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            email_texts, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Create pipeline with TF-IDF and Logistic Regression
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=5
            )),
            ('classifier', LogisticRegression(
                class_weight='balanced',
                random_state=42,
                max_iter=1000
            ))
        ])
        
        # Train model
        pipeline.fit(X_train, y_train)
        
        # Evaluate
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        
        print(f"✅ Accuracy: {np.mean(y_pred == y_test):.4f}")
        print(f"✅ ROC AUC: {roc_auc_score(y_test, y_prob):.4f}")
        print("\n📊 Classification Report:")
        print(classification_report(y_test, y_pred))
        
        self.model = pipeline
        self.vectorizer = pipeline.named_steps['tfidf']
        return pipeline, X_test, y_test
    
    def save_model(self):
        """Save trained model"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({
            'model': self.model,
            'vectorizer': self.vectorizer
        }, self.model_path)
        print(f"💾 Model saved to {self.model_path}")
    
    def load_model(self):
        """Load trained model"""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found at {self.model_path}")
        
        loaded = joblib.load(self.model_path)
        self.model = loaded['model']
        self.vectorizer = loaded['vectorizer']
        print(f"📂 Model loaded from {self.model_path}")
    
    def predict(self, email_text):
        """Predict if email is phishing"""
        if self.model is None:
            self.load_model()
        
        prediction = self.model.predict([email_text])[0]
        probability = self.model.predict_proba([email_text])[0][1]
        
        return {
            'prediction': 'phishing' if prediction == 1 else 'legitimate',
            'probability': probability,
            'raw_prediction': prediction
        }