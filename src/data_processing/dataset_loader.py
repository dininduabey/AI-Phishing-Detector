import pandas as pd
import numpy as np
from pathlib import Path
import os  # ← ADD THIS LINE
import tarfile
import mailbox
from email import policy
from email.parser import Parser
from bs4 import BeautifulSoup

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
        """Load SpamAssassin corpus emails from nested directories (DEBUGGED)"""
        spamassassin_dir = self.base_path / 'email_datasets' / 'spamassassin'
        
        if not spamassassin_dir.exists():
            print(f"⚠️  SpamAssassin directory not found at {spamassassin_dir}")
            return pd.DataFrame({'email_content': [], 'label': []})
        
        emails = []
        labels = []
        
        # Walk through ALL subdirectories to find email files
        for root, dirs, files in os.walk(spamassassin_dir):
            print(f"🔍 Checking directory: {root}")  # DEBUG: Show directories
            for file in files:
                # Look for email files (any file without .tar/.bz2 extension)
                if not file.endswith(('.tar', '.bz2', '.gz')):
                    file_path = os.path.join(root, file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            
                            # Skip empty or very short content
                            if len(content.strip()) < 10:
                                continue
                            
                            # Determine label from directory name
                            dir_name = os.path.basename(root).lower()
                            print(f"📁 File: {file}, Directory: {dir_name}")  # DEBUG: Show file and dir
                            
                            if 'spam' in dir_name:
                                label = 1  # Phishing/spam
                                print(f"   🚨 Label: {label} (from 'spam' in {dir_name})")
                            elif 'ham' in dir_name:
                                label = 0  # Legitimate
                                print(f"   ✅ Label: {label} (from 'ham' in {dir_name})")
                            else:
                                print(f"   ❓ Skipping (unknown type in {dir_name})")
                                continue  # Skip unknown type
                            
                            emails.append(content)
                            labels.append(label)
                            
                    except Exception as e:
                        print(f"❌ Error reading {file_path}: {e}")  # DEBUG: Show errors
                        continue  # Skip unreadable files
        
        if not emails:
            print("⚠️  No SpamAssassin emails loaded")
            return pd.DataFrame({'email_content': [], 'label': []})
        
        df = pd.DataFrame({
            'email_content': emails,
            'label': labels
        })
        
        print(f"✅ Loaded {len(df)} SpamAssassin emails")
        print(f"   Class distribution: {dict(df['label'].value_counts().items())}")
        
        return df

    def load_phishing_corpus_mbox(self, filepath):
        """Load phishing emails from .mbox format file"""
        emails = []
        
        try:
            # Try parsing as mbox first
            mbox = mailbox.mbox(filepath, factory=mailbox.MaildirMessage)
            for message in mbox:
                body = self._extract_email_body(message)
                if body:
                    emails.append(body)
            print(f"✅ Loaded {len(emails)} emails from mbox: {filepath}")
            return emails
        except Exception as e1:
            print(f"⚠️ Not a valid mbox file ({e1}), trying raw text parse...")
        
        # Fallback: parse as raw text with 'From ' separator
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Split by mbox-style "From " separator
            email_blocks = content.split('\nFrom ')
            for block in email_blocks:
                if 'Subject:' in block or 'From:' in block:
                    try:
                        parser = Parser()
                        msg = parser.parsestr('From ' + block if not block.startswith('From ') else block)
                        body = self._extract_email_body(msg)
                        if body:
                            emails.append(body)
                    except:
                        continue
            print(f"✅ Loaded {len(emails)} emails from raw text: {filepath}")
            return emails
        except Exception as e2:
            print(f"❌ Failed to parse phishing corpus: {e2}")
            return []

    def _extract_email_body(self, msg):
        """Extract clean text body from email message"""
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    break
                elif content_type == "text/html" and "attachment" not in content_disposition:
                    html = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    soup = BeautifulSoup(html, 'html.parser')
                    body = soup.get_text()
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode('utf-8', errors='ignore')
        
        return body.strip() if body else None