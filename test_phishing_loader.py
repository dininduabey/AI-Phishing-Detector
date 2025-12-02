import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from src.data_processing.dataset_loader import DatasetLoader

def main():
    loader = DatasetLoader()
    emails = loader.load_phishing_corpus_mbox(
        'data/raw/email_datasets/phishing_corpus/phishing-2024.txt'
    )

    print(f"Loaded {len(emails)} phishing emails")
    if emails:
        print("\nFirst email preview:")
        print(emails[0][:500] + "...")
        print(f"\nLast email preview:")
        print(emails[-1][:500] + "...")

if __name__ == "__main__":
    main()