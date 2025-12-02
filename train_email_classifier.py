import sys
import os
import pandas as pd
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from src.data_processing.dataset_loader import DatasetLoader
from src.ml_models.email_classifier import EmailPhishingClassifier
from src.data_processing.email_preprocessor import EmailPreprocessor

def main():
    print("🎯 Starting email classifier training with combined datasets...")
    
    # Load datasets
    loader = DatasetLoader(base_path='data/raw')
    
    # Load REAL emails from SpamAssassin (not synthetic!)
    print("\n📥 Loading SpamAssassin corpus (real emails)...")
    try:
        spamassassin_df = loader.load_spamassassin_corpus()
    except Exception as e:
        print(f"❌ Error loading SpamAssassin emails: {e}")
        return
    
    # Load synthetic phishing emails
    print("\n📥 Loading Synthetic Phishing Emails dataset...")
    try:
        synthetic_df = loader.load_synthetic_phishing_emails()
    except Exception as e:
        print(f"❌ Error loading synthetic emails: {e}")
        return
    
    # Combine both datasets
    print("\n🔄 Combining SpamAssassin and Synthetic datasets...")
    email_df = pd.concat([spamassassin_df, synthetic_df], ignore_index=True)
    
    # Remove duplicates (optional but recommended)
    initial_count = len(email_df)
    email_df = email_df.drop_duplicates(subset=['email_content'])
    final_count = len(email_df)
    duplicates_removed = initial_count - final_count
    print(f"✅ Combined dataset: {initial_count} → {final_count} emails ({duplicates_removed} duplicates removed)")
    
    if email_df.empty:
        print("❌ Combined dataset is empty!")
        return
    
    # Preprocess emails
    print("\n🧹 Preprocessing email content...")
    preprocessor = EmailPreprocessor()
    processed_emails, headers_list = preprocessor.preprocess_batch_emails(email_df['email_content'].tolist())
    
    X = processed_emails
    y = email_df['label'].values
    
    print(f"📊 Final dataset shape: {len(X)} emails")
    print(f"🏷️  Class distribution: {dict(zip(*pd.Series(y).value_counts().sort_index().items()))}")
    
    # Train model
    classifier = EmailPhishingClassifier(model_path='models/email_phishing_model.pkl')
    try:
        model, X_test, y_test = classifier.train_model(X, y)
        classifier.save_model()
        print("\n🎉 Email phishing classifier trained on COMBINED datasets!")
    except Exception as e:
        print(f"❌ Error during training: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()