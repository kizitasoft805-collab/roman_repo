import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def send_sms(phone_number, message):
    """Send SMS using Beem Africa API without a Sender ID"""
    url = "https://api.beem.africa/v1/send"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Basic {os.getenv('BEEM_API_KEY')}:{os.getenv('BEEM_SECRET_KEY')}",
    }

    payload = {
        "message": message,
        "recipients": [{"recipient_id": 1, "dest_addr": phone_number}],
    }

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:
        print("SMS sent successfully!")
        print(response.json())
    else:
        print("Error sending SMS:", response.text)

# Test function
if __name__ == "__main__":
    phone_number = "+255741943155"
    message = "Hello, this is a test message from our Django system!"
    send_sms(phone_number, message)
