import re
import email

class Preprocessor:
    @staticmethod
    def clean_text(text: str) -> str:
        # Basic text cleaning
        text = text.lower()
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    @staticmethod
    def parse_email(raw_content: str) -> str:
        # Extract body from raw email
        try:
            msg = email.message_from_string(raw_content)
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == 'text/plain':
                        return part.get_payload(decode=True).decode()
            else:
                return msg.get_payload(decode=True).decode()
        except Exception:
            # Fallback to returning the raw content if not a valid email format
            return raw_content

    @staticmethod
    def extract_indicators(text: str) -> list:
        # Basic regex-based indicator extraction
        indicators = []
        # Find URLs
        urls = re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', text)
        for url in urls:
            indicators.append({"type": "URL", "value": url})
        
        # Find IPs
        ips = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text)
        for ip in ips:
            indicators.append({"type": "IP", "value": ip})
            
        return indicators
