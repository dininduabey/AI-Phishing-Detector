from src.ml_models.url_classifier import URLPhishingClassifier

classifier = URLPhishingClassifier()

# Legitimate website pattern (most features = -1 = safe)
legitimate_features = {
    'having_ip_address': -1,
    'url_length': -1,  # Short URL
    'shortining_service': -1,  # No URL shortener
    'having_at_symbol': -1,  # No @ symbol
    'double_slash_redirecting': -1,  # No // redirect
    'prefix_suffix': -1,  # No suspicious prefix/suffix
    'having_sub_domain': -1,  # No subdomains
    'sslfinal_state': 1,  # Valid SSL
    'domain_registration_length': 1,  # Registered > 1 year
    'favicon': -1,  # From same domain
    'port': -1,  # Standard port
    'https_token': -1,  # HTTPS in correct place
    'request_url': -1,  # Resources from same domain
    'url_of_anchor': -1,  # No suspicious anchors
    'links_in_tags': -1,  # No suspicious link tags
    'sfh': -1,  # SFH points to same domain
    'submitting_to_email': -1,  # Doesn't submit to email
    'abnormal_url': -1,  # URL matches domain
    'redirect': -1,  # No redirects
    'on_mouseover': -1,  # No mouseover tricks
    'rightclick': -1,  # Right click enabled
    'popupwindow': -1,  # No popups
    'iframe': -1,  # No iframes
    'age_of_domain': 1,  # Domain > 6 months old
    'dnsrecord': 1,  # Valid DNS record
    'web_traffic': 1,  # High traffic
    'page_rank': 1,  # Good page rank
    'google_index': 1,  # Indexed by Google
    'links_pointing_to_page': 1,  # Many backlinks
    'statistical_report': 1  # Not in phishing reports
}

# Phishing website pattern (many features = 1 = suspicious)
phishing_features = {
    'having_ip_address': 1,  # IP address in URL
    'url_length': 1,  # Very long URL
    'shortining_service': 1,  # Uses URL shortener
    'having_at_symbol': 1,  # Contains @ symbol
    'double_slash_redirecting': 1,  # Redirects with //
    'prefix_suffix': 1,  # Has prefix/suffix
    'having_sub_domain': 1,  # Multiple subdomains
    'sslfinal_state': -1,  # Invalid SSL
    'domain_registration_length': -1,  # Registered < 1 year
    'favicon': 1,  # Favicon from different domain
    'port': 1,  # Non-standard port
    'https_token': 1,  # HTTPS in domain name
    'request_url': 1,  # Resources from different domains
    'url_of_anchor': 1,  # Suspicious anchors
    'links_in_tags': 1,  # Suspicious link tags
    'sfh': 1,  # SFH points to different domain
    'submitting_to_email': 1,  # Submits to email
    'abnormal_url': 1,  # URL doesn't match domain
    'redirect': 1,  # Multiple redirects
    'on_mouseover': 1,  # Mouseover changes status
    'rightclick': 1,  # Right click disabled
    'popupwindow': 1,  # Popups present
    'iframe': 1,  # Uses iframes
    'age_of_domain': -1,  # Domain < 6 months old
    'dnsrecord': -1,  # No DNS record
    'web_traffic': -1,  # Low traffic
    'page_rank': -1,  # Poor page rank
    'google_index': -1,  # Not indexed by Google
    'links_pointing_to_page': -1,  # Few backlinks
    'statistical_report': -1  # Found in phishing reports
}

result1 = classifier.predict(legitimate_features)
print("Legitimate website result:", result1)

result2 = classifier.predict(phishing_features)
print("Phishing website result:", result2)