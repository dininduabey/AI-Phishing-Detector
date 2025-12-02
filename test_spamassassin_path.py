from pathlib import Path

# Test the path that DatasetLoader uses
base_path = Path('data/raw')
spamassassin_dir = base_path / 'email_datasets' / 'spamassassin'

print(f"Base path: {base_path.resolve()}")
print(f"SpamAssassin dir: {spamassassin_dir}")
print(f"SpamAssassin dir exists: {spamassassin_dir.exists()}")

if spamassassin_dir.exists():
    # Count email files in subdirectories
    email_files = list(spamassassin_dir.rglob('*'))
    email_files = [f for f in email_files if f.is_file() and not f.name.endswith(('.tar', '.bz2', '.gz'))]
    print(f"Found {len(email_files)} email files in SpamAssassin directory")
else:
    print("SpamAssassin directory does not exist!")