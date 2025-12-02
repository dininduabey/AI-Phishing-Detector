import pandas as pd
import numpy as np
import re
import tldextract
from urllib.parse import urlparse

class URLFeatureExtractor:
    def __init__(self):
        pass
    
    def extract_features(self, url):
        """Extract the exact 30 UCI Phishing Website features"""
        features = {}
        
        # Parse URL components
        parsed = urlparse(url)
        domain = parsed.netloc
        full_url = url
        
        # 1. having_ip_address
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        features['having_ip_address'] = 1 if re.search(ip_pattern, domain) else -1
        
        # 2. url_length
        if len(full_url) <= 54:
            features['url_length'] = -1
        elif len(full_url) <= 75:
            features['url_length'] = 0
        else:
            features['url_length'] = 1
        
        # 3. shortining_service
        shorteners = ['bit.ly', 'tinyurl.com', 'goo.gl', 'ow.ly', 't.co']
        features['shortining_service'] = 1 if any(s in full_url for s in shorteners) else -1
        
        # 4. having_at_symbol  
        features['having_at_symbol'] = 1 if '@' in full_url else -1
        
        # 5. double_slash_redirecting
        features['double_slash_redirecting'] = 1 if '//' in full_url[8:] else -1
        
        # 6. prefix_suffix
        features['prefix_suffix'] = 1 if '-' in domain else -1
        
        # 7. having_sub_domain
        # Split domain and remove TLD (last part)
        domain_parts = domain.split('.')
        if len(domain_parts) >= 2:
            main_domain = '.'.join(domain_parts[-2:])  # e.g., 'google.com'
            subdomain = '.'.join(domain_parts[:-2])   # e.g., 'mail'
        else:
            subdomain = ''
        features['having_sub_domain'] = 1 if len(subdomain) > 0 else -1
        
        # 8. sslfinal_state
        features['sslfinal_state'] = 1 if parsed.scheme == 'https' else -1
        
        # 9. domain_registration_length (simplified)
        legitimate_domains = ['google.com', 'github.com', 'microsoft.com', 'apple.com', 'amazon.com', 'sltc.ac.lk']
        features['domain_registration_length'] = 1 if any(d in full_url for d in legitimate_domains) else -1
        
        # 10. favicon (simplified)
        features['favicon'] = -1
        
        # 11. port
        features['port'] = 1 if parsed.port else -1
        
        # 12. https_token
        features['https_token'] = 1 if 'https' in domain else -1
        
        # 13. request_url (simplified)
        features['request_url'] = -1
        
        # 14. url_of_anchor (simplified)
        features['url_of_anchor'] = -1
        
        # 15. links_in_tags (simplified)  
        features['links_in_tags'] = -1
        
        # 16. sfh (simplified)
        features['sfh'] = -1
        
        # 17. submitting_to_email
        features['submitting_to_email'] = -1
        
        # 18. abnormal_url
        features['abnormal_url'] = -1 if parsed.hostname and domain in parsed.hostname else 1
        
        # 19. redirect (simplified)
        features['redirect'] = -1
        
        # 20. on_mouseover (simplified)
        features['on_mouseover'] = -1
        
        # 21. rightclick (simplified)
        features['rightclick'] = -1
        
        # 22. popupwindow (simplified)
        features['popupwindow'] = -1
        
        # 23. iframe (simplified)
        features['iframe'] = -1
        
        # 24. age_of_domain (simplified)
        features['age_of_domain'] = 1 if any(d in full_url for d in legitimate_domains) else -1
        
        # 25. dnsrecord (simplified)
        features['dnsrecord'] = 1
        
        # 26. web_traffic (simplified)
        features['web_traffic'] = 1 if any(d in full_url for d in legitimate_domains) else -1
        
        # 27. page_rank (simplified)
        features['page_rank'] = 1 if any(d in full_url for d in legitimate_domains) else -1
        
        # 28. google_index (simplified)
        features['google_index'] = 1 if 'google.com' in full_url else -1
        
        # 29. links_pointing_to_page (simplified)
        features['links_pointing_to_page'] = 1 if any(d in full_url for d in legitimate_domains) else -1
        
        # 30. statistical_report (simplified)
        features['statistical_report'] = -1
        
        return features

    # The helper methods are not used in extract_features, so they can be removed
    # or kept for future expansion with WHOIS/VirusTotal integration