import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from src.data_processing.url_feature_extractor import URLFeatureExtractor

# Test with your university URL
extractor = URLFeatureExtractor()
features = extractor.extract_features("https://www.sltc.ac.lk")

print("sslfinal_state:", features['sslfinal_state'])  # Should be 1 (HTTPS)
print("domain_registration_length:", features['domain_registration_length'])  # Should be 1 (legitimate domain)

# Print all features for inspection
print("\nAll features:")
for key, value in features.items():
    print(f"{key}: {value}")