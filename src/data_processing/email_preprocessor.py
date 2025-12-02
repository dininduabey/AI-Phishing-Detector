import pandas as pd
import numpy as np
import re
from bs4 import BeautifulSoup
import email
from email import policy

class EmailPreprocessor:
    def __init__(self):
        self.html_cleaner = re.compile('<.*?>|&([a-z0-9]+|#[0-9]{1,6}|#x[0-9a-f]{1,6});')
    
    def clean_html(self, text):
        """Remove HTML tags and clean HTML entities"""
        soup = BeautifulSoup(text, 'html.parser')
        text = soup.get_text()
        text = re.sub(self.html_cleaner, '', text)
        return text
    
    def extract_email_headers(self, email_content):
        """Extract email headers and metadata"""
        try:
            msg = email.message_from_string(email_content, policy=policy.default)
            
            headers = {
                'from': msg.get('From', ''),
                'to': msg.get('To', ''),
                'subject': msg.get('Subject', ''),
                'has_attachments': 0
            }
            
            # Check for attachments
            for part in msg.walk():
                if part.get_content_maintype() != 'multipart' and part.get('Content-Disposition') is not None:
                    headers['has_attachments'] = 1
            
            return headers
        except Exception as e:
            return {}
    
    def preprocess_single_email(self, email_content):
        """Preprocess a single email"""
        # Extract headers
        headers = self.extract_email_headers(email_content)
        
        # Get email body
        msg = email.message_from_string(email_content, policy=policy.default)
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    break
                elif content_type == "text/html" and "attachment" not in content_disposition:
                    html_body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    body = self.clean_html(html_body)
        else:
            body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
            if msg.get_content_type() == "text/html":
                body = self.clean_html(body)
        
        # Clean the text
        body = re.sub(r'\s+', ' ', body).strip()
        body = re.sub(r'[^\w\s.,!?@#$%&*()\-+=\[\]{}:;"\'<>]', '', body)
        body = body.lower()
        
        return {
            'cleaned_body': body,
            'headers': headers
        }
    
    def preprocess_batch_emails(self, emails):
        """Preprocess a batch of emails"""
        processed_emails = []
        headers_list = []
        
        for i, email_content in enumerate(emails):
            if i % 100 == 0:
                print(f"Processing email {i}/{len(emails)}")
            
            result = self.preprocess_single_email(email_content)
            processed_emails.append(result['cleaned_body'])
            headers_list.append(result['headers'])
        
        return processed_emails, headers_list
    
    def vectorize_emails(self, email_texts, max_features=5000):
        """Convert emails to TF-IDF vectors"""
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2
        )
        
        X_tfidf = vectorizer.fit_transform(email_texts)
        print(f"✅ TF-IDF shape: {X_tfidf.shape}")
        return X_tfidf, vectorizer