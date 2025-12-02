# import streamlit as st
# import sys
# from pathlib import Path
# import email
# from email import policy
# from bs4 import BeautifulSoup

# # Get the directory of the current script (app/)
# current_dir = Path(__file__).parent
# # Go up to project root (D:\Projects\PhishingDetector)
# project_root = current_dir.parent

# # Add project root to Python path
# if str(project_root) not in sys.path:
#     sys.path.insert(0, str(project_root))

# # Now imports should work
# from src.ml_models.url_classifier import URLPhishingClassifier
# from src.ml_models.email_classifier import EmailPhishingClassifier  
# from src.data_processing.url_feature_extractor import URLFeatureExtractor

# # Set page config
# st.set_page_config(
#     page_title="AI Phishing Detector",
#     page_icon="🛡️",
#     layout="wide"
# )

# # Title and description
# st.title("🛡️ AI-Powered Phishing Detection System")
# st.markdown("""
# Detect phishing attempts in **URLs** and **Emails** using machine learning models.
# """)

# # Create tabs for URL and Email analysis
# tab1, tab2 = st.tabs(["🔗 URL Analysis", "📧 Email Analysis"])

# # === URL ANALYSIS TAB ===
# with tab1:
#     st.header("🔗 URL Phishing Detection")
#     st.write("Enter a URL to analyze for phishing indicators")
    
#     url_input = st.text_input("URL to analyze:", "https://example.com")
    
#     if st.button("Analyze URL"):
#         if url_input:
#             with st.spinner("Analyzing URL..."):
#                 try:
#                     # Extract URL features
#                     extractor = URLFeatureExtractor()
#                     url_features = extractor.extract_features(url_input)
                    
#                     # Load and predict with URL classifier
#                     url_classifier = URLPhishingClassifier()
#                     result = url_classifier.predict(url_features)
                    
#                     # Display results
#                     col1, col2 = st.columns(2)
#                     with col1:
#                         if result['prediction'] == 'phishing':
#                             st.error(f"🚨 **PHISHING DETECTED!**")
#                             st.metric("Confidence", f"{result['probability']:.1%}")
#                         else:
#                             st.success(f"✅ **LEGITIMATE URL**")
#                             st.metric("Confidence", f"{1-result['probability']:.1%}")
                    
#                     with col2:
#                         st.subheader("🔍 Key Indicators")
#                         indicators = []
#                         if url_features.get('has_ip', 0):
#                             indicators.append("IP address in URL")
#                         if url_features.get('at_symbol', 0):
#                             indicators.append("Contains '@' symbol")
#                         if url_features.get('url_length', 0) > 100:
#                             indicators.append("Very long URL")
#                         if url_features.get('domain_age_days', 0) < 30:
#                             indicators.append("New domain (< 30 days)")
                        
#                         if indicators:
#                             for indicator in indicators:
#                                 st.warning(f"• {indicator}")
#                         else:
#                             st.info("No suspicious indicators detected")
                            
#                 except Exception as e:
#                     st.error(f"Error analyzing URL: {str(e)}")
#         else:
#             st.warning("Please enter a URL")

# # === EMAIL ANALYSIS TAB ===
# with tab2:
#     st.header("📧 Email Phishing Detection")
#     st.write("You can either **paste email text** or **upload a full email file** (.eml).")

#     # File upload option
#     uploaded_email = st.file_uploader(
#         "Upload email file (.eml)", 
#         type=["eml"], 
#         help="Export your email as .eml (File > Save As > .eml in most email clients)"
#     )
    
#     # Text input as fallback
#     email_text_input = st.text_area(
#         "Or paste email content:", 
#         """Dear User,

# We noticed unusual activity in your account. 
# Please verify your identity by clicking the link below:

# http://verify-account.scam/login

# Thank you,
# Security Team""",
#         height=200
#     )

#     analyze_button = st.button("Analyze Email")

#     if analyze_button:
#         email_content = ""
        
#         # Priority: Use uploaded file if available
#         if uploaded_email is not None:
#             try:
#                 # Read and parse the .eml file
#                 email_bytes = uploaded_email.getvalue()
#                 msg = email.message_from_bytes(email_bytes, policy=policy.default)
                
#                 # Extract body (text/plain or text/html)
#                 body = ""
#                 if msg.is_multipart():
#                     for part in msg.walk():
#                         content_type = part.get_content_type()
#                         content_disposition = str(part.get("Content-Disposition"))
                        
#                         if content_type == "text/plain" and "attachment" not in content_disposition:
#                             body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
#                             break
#                         elif content_type == "text/html" and "attachment" not in content_disposition:
#                             html_body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
#                             soup = BeautifulSoup(html_body, 'html.parser')
#                             body = soup.get_text()
#                 else:
#                     body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                
#                 email_content = body
                
#                 # Show metadata
#                 st.subheader("📧 Email Metadata")
#                 col1, col2 = st.columns(2)
#                 with col1:
#                     st.write(f"**From:** {msg.get('From', 'Unknown')}")
#                     st.write(f"**To:** {msg.get('To', 'Unknown')}")
#                     st.write(f"**Subject:** {msg.get('Subject', 'No subject')}")
#                 with col2:
#                     attachments = sum(1 for part in msg.walk() 
#                                     if part.get_content_disposition() == "attachment")
#                     st.write(f"**Attachments:** {attachments}")
#                     st.write(f"**Date:** {msg.get('Date', 'Unknown')}")

#             except Exception as e:
#                 st.error(f"Error parsing email file: {str(e)}")
#                 st.stop()
                
#         elif email_text_input.strip():
#             email_content = email_text_input
#         else:
#             st.warning("Please upload an email file or paste email content.")
#             st.stop()

#         # Analyze the email content
#         if email_content:
#             with st.spinner("Analyzing email..."):
#                 try:
#                     email_classifier = EmailPhishingClassifier()
#                     result = email_classifier.predict(email_content)
                    
#                     col1, col2 = st.columns(2)
#                     with col1:
#                         if result['prediction'] == 'phishing':
#                             st.error(f"🚨 **PHISHING EMAIL!**")
#                             st.metric("Confidence", f"{result['probability']:.1%}")
#                         else:
#                             st.success(f"✅ **LEGITIMATE EMAIL**")
#                             st.metric("Confidence", f"{1-result['probability']:.1%}")
                    
#                     with col2:
#                         st.subheader("🔍 Suspicious Elements")
#                         suspicious_keywords = [
#                             'urgent', 'verify', 'confirm', 'account suspended', 
#                             'click here', 'login now', 'security alert', 'password'
#                         ]
                        
#                         found_keywords = []
#                         email_lower = email_content.lower()
#                         for keyword in suspicious_keywords:
#                             if keyword in email_lower:
#                                 found_keywords.append(keyword)
                        
#                         if found_keywords:
#                             for keyword in found_keywords[:5]:
#                                 st.warning(f"• '{keyword}'")
#                         else:
#                             st.info("No urgent/suspicious keywords detected")
                            
#                 except Exception as e:
#                     st.error(f"Error analyzing email: {str(e)}")


import streamlit as st
import sys
from pathlib import Path
import email
from email import policy

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from src.ml_models.url_classifier import URLPhishingClassifier
from src.ml_models.email_classifier import EmailPhishingClassifier
from src.data_processing.url_feature_extractor import URLFeatureExtractor
from src.data_processing.email_preprocessor import EmailPreprocessor

# Define trusted domains
TRUSTED_DOMAINS = [
    "google.com", "gmail.com", "github.com", "microsoft.com",
    "apple.com", "amazon.com", "facebook.com", "twitter.com",
    "linkedin.com", "sltc.ac.lk", "accounts.google.com"
]

def is_trusted_sender(email_headers):
    """Check if the email is from a trusted sender."""
    from_address = email_headers.get('from', '').lower()
    return any(domain in from_address for domain in TRUSTED_DOMAINS)

# Set page config
st.set_page_config(
    page_title="🛡️ AI Phishing Detector",
    page_icon="🛡️",
    layout="wide"
)

# Title and description
st.title("🛡️ AI-Powered Phishing Detection System")
st.markdown("""
Detect phishing attempts in **URLs** and **Emails** using machine learning models.
""")

# Create tabs for URL and Email analysis
tab1, tab2 = st.tabs(["🔗 URL Analysis", "📧 Email Analysis"])

# === URL ANALYSIS TAB ===
with tab1:
    st.header("🔗 URL Phishing Detection")
    st.write("Enter a URL to analyze for phishing indicators")
    
    url_input = st.text_input("URL to analyze:", "https://example.com")
    
    if st.button("Analyze URL"):
        if url_input:
            with st.spinner("Analyzing URL..."):
                try:
                    # Extract URL features
                    extractor = URLFeatureExtractor()
                    url_features = extractor.extract_features(url_input)
                    
                    # Load and predict with URL classifier
                    url_classifier = URLPhishingClassifier()
                    result = url_classifier.predict(url_features)
                    
                    # Display results
                    col1, col2 = st.columns(2)
                    with col1:
                        if result['prediction'] == 'phishing':
                            st.error(f"🚨 **PHISHING DETECTED!**")
                            st.metric("Confidence", f"{result['probability']:.1%}")
                        else:
                            st.success(f"✅ **LEGITIMATE URL**")
                            st.metric("Confidence", f"{1-result['probability']:.1%}")
                    
                    with col2:
                        st.subheader("🔍 Key Indicators")
                        indicators = []
                        if url_features.get('has_ip', 0):
                            indicators.append("IP address in URL")
                        if url_features.get('at_symbol', 0):
                            indicators.append("Contains '@' symbol")
                        if url_features.get('url_length', 0) > 100:
                            indicators.append("Very long URL")
                        if url_features.get('domain_age_days', 0) < 30:
                            indicators.append("New domain (< 30 days)")
                        
                        if indicators:
                            for indicator in indicators:
                                st.warning(f"• {indicator}")
                        else:
                            st.info("No suspicious indicators detected")
                            
                except Exception as e:
                    st.error(f"Error analyzing URL: {str(e)}")
        else:
            st.warning("Please enter a URL")

# === EMAIL ANALYSIS TAB ===
with tab2:
    st.header("📧 Email Phishing Detection")
    st.write("You can either **paste email text** or **upload a full email file** (.eml).")

    # File upload option
    uploaded_email = st.file_uploader(
        "Upload email file (.eml)", 
        type=["eml"], 
        help="Export your email as .eml (File > Save As > .eml in most email clients)"
    )
    
    # Text input as fallback
    email_text_input = st.text_area(
        "Or paste email content:", 
        """Dear User,

We noticed unusual activity in your account. 
Please verify your identity by clicking the link below:

http://verify-account.scam/login

Thank you,
Security Team""",
        height=200
    )

    analyze_button = st.button("Analyze Email")

    if analyze_button:
        email_content = ""
        email_headers = {}
        
        # Priority: Use uploaded file if available
        if uploaded_email is not None:
            try:
                # Read and parse the .eml file
                email_bytes = uploaded_email.getvalue()
                msg = email.message_from_bytes(email_bytes, policy=policy.default)
                
                # Extract body (text/plain or text/html)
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
                            from bs4 import BeautifulSoup
                            soup = BeautifulSoup(html_body, 'html.parser')
                            body = soup.get_text()
                else:
                    body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                
                email_content = body
                
                # Extract headers for trusted sender check
                email_headers = {
                    'from': msg.get('From', ''),
                    'to': msg.get('To', ''),
                    'subject': msg.get('Subject', ''),
                    'has_attachments': 0
                }
                # Check for attachments
                for part in msg.walk():
                    if part.get_content_maintype() != 'multipart' and part.get('Content-Disposition') is not None:
                        email_headers['has_attachments'] = 1

                # Show metadata
                st.subheader("📧 Email Metadata")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**From:** {email_headers['from']}")
                    st.write(f"**To:** {email_headers['to']}")
                    st.write(f"**Subject:** {email_headers['subject']}")
                with col2:
                    st.write(f"**Attachments:** {email_headers['has_attachments']}")
                    st.write(f"**Date:** {msg.get('Date', 'Unknown')}")

            except Exception as e:
                st.error(f"Error parsing email file: {str(e)}")
                st.stop()
                
        elif email_text_input.strip():
            email_content = email_text_input
            
            # Extract headers from pasted text (very basic, might not work for all formats)
            # This is a limitation of pasting raw text instead of .eml
            # For better header analysis, always use .eml files
            lines = email_text_input.split('\n')
            email_headers = {'from': '', 'to': '', 'subject': ''}
            for line in lines:
                if line.lower().startswith('from:'):
                    email_headers['from'] = line[5:].strip()
                elif line.lower().startswith('to:'):
                    email_headers['to'] = line[3:].strip()
                elif line.lower().startswith('subject:'):
                    email_headers['subject'] = line[8:].strip()
                
        else:
            st.warning("Please upload an email file or paste email content.")
            st.stop()

        # Analyze the email content
        if email_content:
            with st.spinner("Analyzing email..."):
                try:
                    # --- TRUSTED SENDER CHECK ADDED HERE ---
                    if is_trusted_sender(email_headers):
                        # Override model prediction for trusted senders
                        st.success(f"✅ **LEGITIMATE EMAIL (Trusted Sender)**")
                        st.metric("Confidence", "99% (Based on sender reputation)")
                        # Optional: Show content analysis separately
                        # email_classifier = EmailPhishingClassifier()
                        # result = email_classifier.predict(email_content)
                        # st.info(f"Content-based analysis: {result['prediction']} (Confidence: {result['probability']:.1%})")
                    else:
                        # Run the standard classifier if not from a trusted sender
                        email_classifier = EmailPhishingClassifier()
                        result = email_classifier.predict(email_content)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if result['prediction'] == 'phishing':
                                st.error(f"🚨 **PHISHING EMAIL!**")
                                st.metric("Confidence", f"{result['probability']:.1%}")
                            else:
                                st.success(f"✅ **LEGITIMATE EMAIL**")
                                st.metric("Confidence", f"{1-result['probability']:.1%}")
                        
                        with col2:
                            st.subheader("🔍 Suspicious Elements")
                            suspicious_keywords = [
                                'urgent', 'verify', 'confirm', 'account suspended', 
                                'click here', 'login now', 'security alert', 'password'
                            ]
                            
                            found_keywords = []
                            email_lower = email_content.lower()
                            for keyword in suspicious_keywords:
                                if keyword in email_lower:
                                    found_keywords.append(keyword)
                            
                            if found_keywords:
                                for keyword in found_keywords[:5]:  # Show top 5
                                    st.warning(f"• '{keyword}'")
                            else:
                                st.info("No urgent/suspicious keywords detected")
                            
                except Exception as e:
                    st.error(f"Error analyzing email: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
**Model Performance:**
- URL Classifier: 97.24% accuracy on UCI dataset (11,055 samples)
- Email Classifier: 99.12% accuracy on SpamAssassin + Phishing-2024 dataset (7,353 samples)

*Note: Real-world performance may vary. Always verify suspicious content manually.*
""")