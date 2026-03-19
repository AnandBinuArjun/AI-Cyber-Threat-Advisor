import requests
import json

def test():
    cases = [
        "Urgent: Your account at Bank of America has been suspended. Please login at http://bit.ly/secure-login to verify.",
        "Failed login attempt for user admin from IP 192.168.1.1.",
        "Please find the attached document invoice_99.exe for your review.",
        "System backup completed successfully."
    ]
    
    for case in cases:
        print(f"\n--- Testing: {case[:50]}... ---")
        try:
            r = requests.post('http://localhost:8000/api/analyze', json={'content': case})
            if r.status_code == 200:
                print(json.dumps(r.json(), indent=2))
            else:
                print(f"Error: {r.status_code} - {r.text}")
        except Exception as e:
            print(f"Request failed: {e}")

if __name__ == "__main__":
    test()
