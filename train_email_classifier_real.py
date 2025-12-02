import sys
import os
from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from src.data_processing.dataset_loader import DatasetLoader
from src.data_processing.email_preprocessor import EmailPreprocessor
from src.ml_models.email_classifier import EmailPhishingClassifier

def main():
    print("🎯 Training email classifier with REAL data (SpamAssassin + Phishing-2024)...")
    loader = DatasetLoader(base_path='data/raw')  # Fixed relative path base
    
    # 1. Load SpamAssassin emails (if available)
    print("\n📥 Loading SpamAssassin emails (real data)...")
    try:
        spamassassin_df = loader.load_spamassassin_corpus()
        print(f"✅ Loaded {len(spamassassin_df)} SpamAssassin emails")
    except Exception as e:
        print(f"⚠️  SpamAssassin not available: {e}")
        spamassassin_df = pd.DataFrame({'email_content': [], 'label': []})
    
    # 2. Load phishing-2024 emails (REAL 2024 phishing)
    print("\n📥 Loading phishing-2024 emails (real 2024 phishing)...")
    phishing_emails = loader.load_phishing_corpus_mbox(
        'data/raw/email_datasets/phishing_corpus/phishing-2024.txt'
    )
    
    # Convert phishing emails to DataFrame
    phishing_df = pd.DataFrame([
        {'email_content': email, 'label': 1} for email in phishing_emails[:2000]
    ])
    print(f"✅ Loaded {len(phishing_df)} phishing emails")
    
    # 3. Combine datasets (use pd.concat instead of .append)
    all_emails_df = pd.concat([spamassassin_df, phishing_df], ignore_index=True)
    all_emails = all_emails_df['email_content'].tolist()
    labels = all_emails_df['label'].tolist()
    
    print(f"\n📊 Training on {len(all_emails)} real emails...")
    print(f"🏷️ Class distribution: {dict(pd.Series(labels).value_counts().sort_index().items())}")
    
    # Check if we have both classes
    unique_labels = set(labels)
    if len(unique_labels) < 2:
        print(f"❌ ERROR: Only one class found in data: {unique_labels}")
        print("Cannot train binary classifier with only one class!")
        return
    
    # 4. Preprocess and train
    preprocessor = EmailPreprocessor()
    processed_emails, _ = preprocessor.preprocess_batch_emails(all_emails)
    
    classifier = EmailPhishingClassifier(model_path='models/email_phishing_model_real.pkl')
    model, X_test, y_test = classifier.train_model(processed_emails, labels)
    classifier.save_model()
    
    print("\n🎉 REAL email phishing classifier trained successfully!")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()