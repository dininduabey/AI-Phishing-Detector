import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

try:
    from src.data_processing.dataset_loader import DatasetLoader
    from src.ml_models.url_classifier import URLPhishingClassifier
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please check that your src directory structure is correct")
    sys.exit(1)

def main():
    print("🎯 Starting model training...")
    
    # Load datasets
    loader = DatasetLoader(base_path='data/raw')
    
    # Train URL classifier
    print("\n📥 Loading UCI Phishing dataset...")
    try:
        url_df = loader.load_uci_phishing_dataset()
    except Exception as e:
        print(f"❌ Error loading UCI dataset: {e}")
        return
    
    if url_df.empty:
        print("❌ Dataset is empty!")
        return
    
    X = url_df.drop('Result', axis=1)
    y = url_df['Result']
    
    print(f"📊 Dataset shape: {X.shape}")
    print(f"🏷️  Class distribution: {y.value_counts().to_dict()}")
    
    # Train model
    classifier = URLPhishingClassifier(model_path='models/url_phishing_model.pkl')
    try:
        model, X_test, y_test = classifier.train_model(X, y)
        classifier.save_model()
        print("\n🎉 URL phishing classifier training completed!")
    except Exception as e:
        print(f"❌ Error during training: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()