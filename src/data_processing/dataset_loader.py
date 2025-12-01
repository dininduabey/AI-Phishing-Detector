import pandas as pd
import numpy as np
from pathlib import Path
import tarfile

class DatasetLoader:
    def __init__(self, base_path='../data/raw'):
        self.base_path = Path(base_path)
    
    def load_uci_phishing_dataset(self):
        """Load UCI Phishing Websites dataset using ucimlrepo (recommended)"""
        from ucimlrepo import fetch_ucirepo
        
        phishing_websites = fetch_ucirepo(id=327)
        
        X = phishing_websites.data.features
        y = phishing_websites.data.targets
        
        df = X.copy()
        df['Result'] = y.values.flatten()
        
        # Ensure labels are 0/1 integers (UCI returns -1/1, so convert -1→0, +1→1)
        df['Result'] = df['Result'].replace({-1: 0, 1: 1}).astype(int)
        
        print(f"✅ Loaded UCI Phishing dataset: {df.shape}")
        print(f"🏷️  Class distribution: {df['Result'].value_counts().to_dict()}")
        
        return df

    def load_synthetic_phishing_emails(self):
        """Load the synthetic phishing and legitimate emails dataset"""
        file_path = self.base_path / 'email_datasets' / 'phishing_legitimate_emails.csv'
        
        if not file_path.exists():
            raise FileNotFoundError(f"Synthetic dataset not found at {file_path}")
        
        df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
        print(f"Available columns: {df.columns.tolist()}")
        
        email_col = None
        label_col = None
        
        possible_email_cols = ['Email Text', 'email', 'content', 'text', 'message', 'body']
        possible_label_cols = ['Email Type', 'label', 'type', 'class', 'is_phishing']
        
        for col in possible_email_cols:
            if col in df.columns:
                email_col = col
                break
        
        for col in possible_label_cols:
            if col in df.columns:
                label_col = col
                break
        
        if email_col is None or label_col is None:
            raise ValueError(f"Could not find email and label columns. Available: {df.columns.tolist()}")
        
        result_df = pd.DataFrame({
            'email_content': df[email_col],
            'label': df[label_col]
        })
        
        # Convert labels to binary
        if result_df['label'].dtype == 'object':
            label_mapping = {
                'Phishing Email': 1,
                'Safe Email': 0,
                'phishing': 1,
                'legitimate': 0,
                'spam': 1,
                'ham': 0
            }
            result_df['label'] = result_df['label'].replace(label_mapping)
            result_df['label'] = pd.to_numeric(result_df['label'], errors='coerce')
        
        result_df = result_df.dropna()
        result_df['label'] = result_df['label'].astype(int)
        print(f"✅ Loaded Synthetic Phishing Emails: {result_df.shape}")
        print(f"Class distribution: {result_df['label'].value_counts().to_dict()}")
        
        return result_df

    def load_spamassassin_corpus(self):
        """Load SpamAssassin corpus emails"""
        spamassassin_dir = self.base_path / 'email_datasets' / 'spamassassin'
        
        if not spamassassin_dir.exists():
            print(f"⚠️  SpamAssassin directory not found at {spamassassin_dir}")
            return pd.DataFrame({'email_content': [], 'label': []})
        
        emails = []
        labels = []
        
        easy_ham_files = [
            '20021010_easy_ham.tar.bz2',
            '20030228_easy_ham.tar.bz2'
        ]
        
        for filename in easy_ham_files:
            filepath = spamassassin_dir / filename
            if filepath.exists():
                try:
                    with tarfile.open(filepath, 'r:bz2') as tar:
                        for member in tar.getmembers():
                            if member.isfile() and member.name.endswith('.txt'):
                                f = tar.extractfile(member)
                                if f:
                                    content = f.read().decode('utf-8', errors='ignore')
                                    emails.append(content)
                                    labels.append(0)
                except Exception as e:
                    print(f"⚠️  Error reading {filename}: {e}")
        
        spam_files = [
            '20030228_spam.tar.bz2',
            '20050311_spam_2.tar.bz2'
        ]
        
        for filename in spam_files:
            filepath = spamassassin_dir / filename
            if filepath.exists():
                try:
                    with tarfile.open(filepath, 'r:bz2') as tar:
                        for member in tar.getmembers():
                            if member.isfile() and member.name.endswith('.txt'):
                                f = tar.extractfile(member)
                                if f:
                                    content = f.read().decode('utf-8', errors='ignore')
                                    emails.append(content)
                                    labels.append(1)
                except Exception as e:
                    print(f"⚠️  Error reading {filename}: {e}")
        
        if not emails:
            print("⚠️  No emails loaded from SpamAssassin corpus")
            return pd.DataFrame({'email_content': [], 'label': []})
        
        df = pd.DataFrame({
            'email_content': emails,
            'label': labels
        })
        
        print(f"✅ Loaded SpamAssassin corpus: {df.shape}")
        return df