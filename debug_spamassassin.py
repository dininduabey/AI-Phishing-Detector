from src.data_processing.dataset_loader import DatasetLoader

# Test the dataset loader directly
loader = DatasetLoader(base_path='data/raw')
df = loader.load_spamassassin_corpus()

print(f"Loaded DataFrame shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")
if 'label' in df.columns:
    print(f"Label distribution: {df['label'].value_counts().to_dict()}")
    
# Show first few rows
if not df.empty:
    print("\nFirst few email paths/labels:")
    for idx, row in df.head(10).iterrows():
        print(f"Label: {row.get('label', 'N/A')}, Content preview: {row.get('email_content', '')[:100]}...")