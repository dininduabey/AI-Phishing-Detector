import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib
from pathlib import Path

class URLPhishingClassifier:
    def __init__(self, model_path='models/url_phishing_model.pkl'):
        self.model_path = Path(model_path)
        self.model = None
        self.feature_names = None
    
    def train_model(self, X, y):
        """Train the URL phishing classifier"""
        print("🚀 Training URL phishing classifier...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        self.feature_names = X.columns.tolist()
        
        # Create pipeline
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                class_weight='balanced',
                random_state=42,
                n_jobs=-1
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
        return pipeline, X_test, y_test
    
    def save_model(self):
        """Save trained model"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, self.model_path)
        print(f"💾 Model saved to {self.model_path}")
        
        # Save feature names
        feature_names_path = self.model_path.with_suffix('.features.txt')
        with open(feature_names_path, 'w') as f:
            f.write('\n'.join(self.feature_names))
    
    def load_model(self):
        """Load trained model"""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found at {self.model_path}")
        
        self.model = joblib.load(self.model_path)
        
        # Load feature names
        feature_names_path = self.model_path.with_suffix('.features.txt')
        if feature_names_path.exists():
            with open(feature_names_path, 'r') as f:
                self.feature_names = [line.strip() for line in f.readlines()]
        
        print(f"📂 Model loaded from {self.model_path}")
    
    def predict(self, url_features):
        """Predict if URL is phishing"""
        if self.model is None:
            self.load_model()
        
        if isinstance(url_features, dict):
            feature_df = pd.DataFrame([url_features])
            feature_df = feature_df[self.feature_names]
            X = feature_df.values
        else:
            X = url_features
        
        prediction = self.model.predict(X)[0]
        probability = self.model.predict_proba(X)[0][1]
        
        return {
            'prediction': 'phishing' if prediction == 1 else 'legitimate',
            'probability': probability,
            'raw_prediction': prediction
        }