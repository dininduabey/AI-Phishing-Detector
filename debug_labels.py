from pathlib import Path

# Load the ARFF file and inspect the @data section
file_path = Path('data/raw/url_datasets/uci_phishing_dataset.arff')

with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

# Find @data section
data_start = -1
for i, line in enumerate(lines):
    if line.strip().lower() == '@data':
        data_start = i
        break

if data_start == -1:
    print("❌ @data section not found")
else:
    # Show first 5 data lines
    print("First 5 data lines:")
    for i in range(data_start + 1, min(data_start + 6, len(lines))):
        if lines[i].strip() and not lines[i].startswith('%'):
            print(f"Line {i}: {repr(lines[i].strip())}")
    
    # Count unique values in last column
    labels = []
    for line in lines[data_start + 1:]:
        if line.strip() and not line.startswith('%'):
            parts = line.strip().split(',')
            if parts:
                label = parts[-1].strip()
                labels.append(label)
    
    unique_labels = set(labels)
    print(f"\nUnique label values found: {unique_labels}")
    print(f"Total labels: {len(labels)}")